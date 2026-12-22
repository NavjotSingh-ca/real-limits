"""A raw HTTP/1.1 client and origin server with no limits of their own."""

import json
import select
import socket
import threading
import time

HOST = "127.0.0.1"
CHUNK = bytes(1 << 20)


PIECE = 0  # when set, requests are sent in pieces of this many bytes (used by crosscheck.py)


def exchange(port, head, body=0, timeout=20, sock=None, keep=False):
    """Sends a request and reads the answer, even if the server answers before it has read everything.

    Returns {"status", "headers", "body"}; status is None if the connection closed with no answer.
    """
    own = sock is None
    if own:
        sock = socket.create_connection((HOST, port), timeout=timeout)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    sock.setblocking(False)
    out, sent_body, got = memoryview(head), 0, b""
    end = time.time() + timeout
    end_reason = ""
    try:
        while True:
            sending = len(out) or sent_body < body
            readable, writable, _ = select.select([sock], [sock] if sending else [], [], 1)
            if readable:
                try:
                    data = sock.recv(1 << 20)
                except (ConnectionResetError, BrokenPipeError):
                    end_reason = "connection reset"
                    break
                if not data:
                    end_reason = "connection closed"
                    break
                got += data
                done = parse(got)
                if done:
                    return {**done, "sent_all": not sending}
            if writable and sending:
                try:
                    if len(out) and PIECE:
                        out = out[sock.send(out[:PIECE]):]
                        time.sleep(0.0002)
                    elif len(out):
                        out = out[sock.send(out):]
                    else:
                        sent_body += sock.send(memoryview(CHUNK)[: min(len(CHUNK), body - sent_body)])
                except BlockingIOError:
                    pass
                except (ConnectionResetError, BrokenPipeError):
                    end_reason = "connection reset"
                    # The server may have answered before it hung up.
                    try:
                        sock.setblocking(True)
                        sock.settimeout(1)
                        while True:
                            more = sock.recv(1 << 16)
                            if not more:
                                break
                            got += more
                    except OSError:
                        pass
                    break
            if time.time() > end:
                end_reason = "no answer"
                break
        done = parse(got, closed=True)
        return done or {"status": None, "headers": {}, "body": b"", "why": end_reason}
    finally:
        if own and not keep:
            sock.close()


def parse(data, closed=False):
    end = data.find(b"\r\n\r\n")
    if end < 0:
        return None
    lines = data[:end].decode("latin1").split("\r\n")
    status = int(lines[0].split(" ")[1])
    if status == 100:
        return parse(data[end + 4:], closed)
    headers = {}
    for line in lines[1:]:
        k, _, v = line.partition(":")
        headers[k.strip().lower()] = v.strip()
    body = data[end + 4:]
    if "content-length" in headers:
        if len(body) < int(headers["content-length"]) and not closed:
            return None
    elif headers.get("transfer-encoding", "").lower() == "chunked":
        if not body.endswith(b"0\r\n\r\n") and not closed:
            return None
        plain, rest = b"", body
        while rest:
            size, _, rest = rest.partition(b"\r\n")
            try:
                n = int(size.split(b";")[0], 16)
            except ValueError:
                break
            if not n:
                break
            plain, rest = plain + rest[:n], rest[n + 2:]
        body = plain
    elif status not in (204, 304) and not closed:
        return None
    return {"status": status, "headers": headers, "body": body}


def head(target="/", headers=(), method="GET"):
    lines = [f"{method} {target} HTTP/1.1", "Host: localhost", *headers]
    return ("\r\n".join(lines) + "\r\n\r\n").encode("latin1")


class Origin:
    """An app server that accepts anything and reports what reached it."""

    def __init__(self, port=0):
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((HOST, port))
        self.sock.listen(512)
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            conn, _ = self.sock.accept()
            threading.Thread(target=self._serve, args=(conn,), daemon=True).start()

    def _serve(self, conn):
        data = b""
        try:
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            while True:
                while b"\r\n\r\n" not in data:
                    more = conn.recv(1 << 20)
                    if not more:
                        return
                    data += more
                raw, _, data = data.partition(b"\r\n\r\n")
                lines = raw.decode("latin1").split("\r\n")
                method, target, _ = lines[0].split(" ", 2)
                headers = [l.split(":", 1) for l in lines[1:]]
                low = {k.lower(): v.strip() for k, v in headers}
                if low.get("expect", "").lower() == "100-continue":
                    conn.sendall(b"HTTP/1.1 100 Continue\r\n\r\n")
                got = 0
                if "content-length" in low:
                    want = int(low["content-length"])
                    got = min(len(data), want)
                    data = data[got:]
                    while got < want:
                        more = conn.recv(min(1 << 20, want - got))
                        if not more:
                            return
                        got += len(more)
                elif low.get("transfer-encoding", "").lower() == "chunked":
                    got, data = self._chunked(conn, data)
                self._answer(conn, target, low, headers, got)
                if low.get("connection", "").lower() == "close":
                    return
        except OSError:
            pass
        finally:
            conn.close()

    @staticmethod
    def _chunked(conn, data):
        total = 0
        while True:
            while b"\r\n" not in data:
                data += conn.recv(1 << 20)
            size, _, data = data.partition(b"\r\n")
            n = int(size.split(b";")[0], 16)
            need = n + 2
            while need:
                if not data:
                    data = conn.recv(1 << 20)
                    if not data:
                        raise OSError("closed")
                take = min(need, len(data))
                data, need = data[take:], need - take
            total += n
            if n == 0:
                return total, data

    @staticmethod
    def _answer(conn, target, low, headers, body):
        extra = ""
        parts = target.split("/")
        if parts[1:2] == ["resp-header"]:
            extra = "X-Big: " + "a" * int(parts[2]) + "\r\n"
        elif parts[1:2] == ["resp-count"]:
            extra = "".join(f"X-N{i}: 1\r\n" for i in range(int(parts[2]) - 2))  # two more are always sent
        elif parts[1:2] == ["slow"]:
            time.sleep(float(parts[2]))
        out = json.dumps(seen(target, low, headers, body)).encode()
        conn.sendall(f"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n{extra}Content-Length: {len(out)}\r\n\r\n".encode() + out)


def seen(target, low, headers, body):
    return {
        "url": len(target),
        "x": len(low.get("x-test", "")),
        "pad": sum(len(v.strip()) for k, v in headers if k.lower().startswith("x-pad")),
        "n": sum(1 for k, _ in headers if k.lower().startswith("x-n")),
        "body": body,
    }
