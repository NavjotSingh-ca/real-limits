"""Postfix, a mail server, with default limits. Every message is thrown away after it is accepted."""

import os
import smtplib
import socket
import subprocess
import sys
import time

from core import WORK, Fail, Recorder, run, wait_until, write
from databases import UB, popen, port, stop_all


def start(more=""):
    d, p = f"{WORK}/postfix{len(more)}", port()
    subprocess.run(["cp", "-r", "/etc/postfix", d], check=True)
    os.makedirs(f"{d}/spool"), os.makedirs(f"{d}/data")
    write(f"{os.path.basename(d)}/main.cf", f"""compatibility_level = 3.6
queue_directory = {d}/spool
data_directory = {d}/data
command_directory = /usr/sbin
daemon_directory = /usr/lib/postfix/sbin
mail_owner = postfix
setgid_group = postdrop
myhostname = localhost.example
mynetworks = 127.0.0.0/8
inet_protocols = ipv4
alias_maps =
maillog_file = {d}/log
maillog_file_prefixes = /tmp, /var
default_transport = discard:
local_transport = discard:
relay_transport = discard:
{more}
""")
    master = open("/usr/share/postfix/master.cf.dist").read()
    lines = [l.replace("smtp      inet", f"127.0.0.1:{p} inet", 1) if l.startswith("smtp      inet") else l for l in master.split("\n")]
    # Without a chroot of its own, so nothing has to be copied into it.
    lines = [l if l.startswith((" ", "#", "\t")) or len(l.split()) < 8 else " ".join([*l.split()[:4], "n", *l.split()[5:]]) for l in lines]
    write(f"{os.path.basename(d)}/master.cf", "\n".join(lines) + "\n")
    subprocess.run(["chown", "-R", "postfix", f"{d}/data"], check=True)
    os.chmod(os.path.dirname(d), 0o755)
    popen(["postfix", "-c", d, "start-fg"], os.path.basename(d) + "-out")

    def answers():
        with smtplib.SMTP("127.0.0.1", p, timeout=5) as c:
            return c.ehlo()[0] == 250
    if not wait_until(answers, 40, 0.5):
        raise RuntimeError((open(f"{d}/log").read() if os.path.exists(f"{d}/log") else "") + open(f"{WORK}/{os.path.basename(d)}-out.log").read()[-800:])
    return p


def message(p):
    """n bytes after DATA, line endings included."""
    def probe(n):
        with smtplib.SMTP("127.0.0.1", p, timeout=120) as c:
            c.ehlo()
            c.docmd("MAIL FROM:<a@localhost.example>")
            c.docmd("RCPT TO:<b@example.net>")
            text = b"Subject: x\r\n\r\n"
            left = n - len(text)
            text += (b"a" * 98 + b"\r\n") * (left // 100)
            rest = n - len(text)
            text = text + b"a" * (rest - 2) + b"\r\n" if rest >= 2 else text[: -100] + b"a" * (98 + rest) + b"\r\n"
            assert len(text) == n
            code, said = c.docmd("DATA")
            c.send(text + b".\r\n")
            code, said = c.getreply()
            if code != 250:
                raise Fail(f"{code} {said.decode()}")
            return True
    return probe


def main():
    rec = Recorder("mail")
    version = run(["postconf", "-h", "mail_version"]).stdout.strip()
    m = lambda name, probe, **how: rec.measure(f"postfix.{name}", version, UB, probe, **how)
    try:
        p = start()
        m("message-size", message(p), start=300, ceiling=1 << 28, repeat=1)

        def recipients(n):
            with smtplib.SMTP("127.0.0.1", p, timeout=60) as c:
                c.ehlo()
                c.docmd("MAIL FROM:<a@localhost.example>")
                for i in range(n):
                    code, said = c.docmd(f"RCPT TO:<b{i}@example.net>")
                    if code != 250:
                        raise Fail(f"{code} {said.decode()}")
            return True
        m("recipients-per-message", recipients, ceiling=20000)

        def connections(n):
            open_ = []
            try:
                for _ in range(n):
                    c = socket.create_connection(("127.0.0.1", p), timeout=5)
                    open_.append(c)
                    try:
                        said = c.recv(500).decode()
                    except TimeoutError:
                        raise Fail("no greeting comes until another connection is closed", "timeout")
                    if not said.startswith("220"):
                        raise Fail(said.strip())
                return True
            finally:
                for c in open_:
                    c.close()
                time.sleep(1.5)
        m("connections", connections, ceiling=400)
        if rec.wanted("postfix.idle-seconds"):
            c = socket.create_connection(("127.0.0.1", p), timeout=400)
            c.recv(500)
            began = time.time()
            said = c.recv(500).decode().strip()
            rec.add("postfix.idle-seconds", version, UB, {"max": round(time.time() - began, 1), "over": {"kind": "timeout", "detail": said or "the server closes the connection"}})
    finally:
        stop_all()
        rec.save()


if __name__ == "__main__":
    main()
