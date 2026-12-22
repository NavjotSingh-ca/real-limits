"""Web servers used as a reverse proxy in front of an app, with default limits."""

import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from core import MM, WORK, Fail, Recorder, conda, forge, run, ubuntu, wait_until, write
from wire import HOST, Origin, exchange, head

ORIGIN = Origin()
GIB = 1 << 30


def free_port():
    s = socket.socket()
    s.bind((HOST, 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Server:
    """One running copy of a server. `conf(port, origin, raised)` returns the command to run."""

    def __init__(self, key, version, source, command, raised=False, env=None, ready="/x"):
        self.key, self.version, self.source = key, version, source
        self.command, self.raised, self.env, self.ready = command, raised, env, ready
        self.proc = None
        self.start()

    def start(self):
        self.port = free_port()
        cmd = self.command(self.port, self.raised)
        self.log = os.path.join(WORK, f"{self.key}-{self.port}.log")
        self.proc = subprocess.Popen(
            cmd, stdout=open(self.log, "ab"), stderr=subprocess.STDOUT, start_new_session=True,
            env={**os.environ, **(self.env or {})}, cwd=WORK)
        ok = wait_until(lambda: exchange(self.port, head(self.ready), timeout=3)["status"] == 200, 60)
        if not ok:
            tail = open(self.log, errors="replace").read()[-1500:]
            self.stop()
            raise RuntimeError(f"{self.key} {self.version} did not start: {tail}")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)
                self.proc.wait(8)
            except Exception:
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def alive(self):
        if self.proc.poll() is not None:
            self.stop()
            self.start()
            raise Fail("the server process died", "crash")

    def ask(self, request, body=0, timeout=20):
        r = exchange(self.port, request, body, timeout)
        if r["status"] is None:
            self.alive()
        return r


def judge(r, check):
    """Turns an answer into a verdict: did the app get everything that was sent?"""
    if r["status"] is None:
        kind = "timeout" if r.get("why") == "no answer" else "disconnect"
        raise Fail(r.get("why", "no answer") + " with no HTTP answer", kind)
    if r["status"] != 200:
        text = re.sub(r"<(style|script).*?</\1>|<[^>]+>", " ", r["body"][:20000].decode("utf-8", "replace"), flags=re.S)
        title = re.search(rb"<title>(.*?)</title>", r["body"], re.S)
        words = title.group(1).decode("utf-8", "replace") if title else text
        if words in ("Error", ""):
            words = re.sub(r"\bat .*", "", text.replace("Error ", "", 1).replace("&nbsp;", " ").replace("<br>", " "))
        raise Fail(f"HTTP {r['status']} {' '.join(words.split())[:120]}".strip())
    try:
        got = json.loads(r["body"])
    except ValueError:
        raise Fail(f"HTTP 200, but the page arrived empty or damaged ({len(r['body'])} bytes)", "silent")
    return check(got)


def lines_totalling(n, piece=4000):
    """Header lines (with Host) that add up to exactly n bytes, line endings included."""
    left, lines, padding, i = n - len("Host: localhost\r\n"), [], 0, 0
    while left > 0:
        size = min(piece, left)
        if 0 < left - size < 20:
            size -= 20
        name = f"X-Pad{i}: "
        value = size - len(name) - 2
        if value < 1:
            raise ValueError("too small")
        lines.append(name + "a" * value)
        padding += value
        left -= size
        i += 1
    return lines, padding


def url_probe(s):
    def probe(n):
        return judge(s.ask(head("/" + "a" * (n - 1))), lambda g: (g["url"] == n, f"app saw only {g['url']}", "silent"))
    return probe


def header_probe(s):
    def probe(n):
        return judge(s.ask(head("/", ["X-Test: " + "a" * n])), lambda g: (g["x"] == n, f"HTTP 200, but the app saw {g['x']} of {n} characters", "silent"))
    return probe


def total_probe(s, piece=4000):
    def probe(n):
        lines, padding = lines_totalling(n, piece)
        return judge(s.ask(head("/", lines)), lambda g: (g["pad"] == padding, f"HTTP 200, but the app saw {g['pad']} of {padding} characters", "silent"))
    return probe


def count_probe(s):
    def probe(n):  # n header lines, Host included
        return judge(s.ask(head("/", [f"X-N{i}: 1" for i in range(n - 1)])), lambda g: (g["n"] == n - 1, f"HTTP 200, but the app saw {g['n']} of {n - 1}", "silent"))
    return probe


def body_probe(s, content_type="application/octet-stream"):
    def probe(n):
        r = s.ask(head("/", [f"Content-Length: {n}", f"Content-Type: {content_type}"], "POST"), n, 300)
        return judge(r, lambda g: (g["body"] == n, f"HTTP 200, but the app saw {g['body']} of {n} bytes", "silent"))
    return probe


def response_header_probe(s):
    def probe(n):
        r = s.ask(head(f"/resp-header/{n}"))
        return judge(r, lambda g: (len(r["headers"].get("x-big", "")) == n, "HTTP 200, but the header was cut or dropped", "silent"))
    return probe


def response_count_probe(s):
    def probe(n):
        r = s.ask(head(f"/resp-count/{n}"))
        return judge(r, lambda g: (sum(1 for k in r["headers"] if k.startswith("x-n")) == n - 2, "HTTP 200, but headers were dropped", "silent"))
    return probe


def requests_per_connection(s, ceiling=5000):
    """How many requests one connection gets before the server closes it."""
    sock = socket.create_connection((HOST, s.port), timeout=20)
    try:
        for i in range(1, ceiling + 1):
            r = exchange(s.port, head("/x"), 0, 20, sock=sock)
            if r["status"] is None:
                return {"max": i - 1, "over": {"kind": "disconnect", "detail": "the server closed the connection"}}
            if r["headers"].get("connection", "").lower() == "close":
                return {"max": i, "over": {"kind": "disconnect", "detail": "answers with Connection: close, then closes"}}
        return {"max": None, "tested_to": ceiling}
    finally:
        sock.close()


def seconds_until_closed(port, first=b"", ceiling=130, expect_answer=False):
    """Opens a connection, sends `first`, then waits. How long until the server gives up?"""
    sock = socket.create_connection((HOST, port), timeout=ceiling + 5)
    try:
        if expect_answer:
            exchange(port, first, 0, 20, sock=sock)
            sock.setblocking(True)
        elif first:
            sock.sendall(first)
        start = time.time()
        sock.settimeout(ceiling)
        try:
            data = sock.recv(4096)
        except (TimeoutError, socket.timeout):
            return None, ""
        except OSError:
            data = b""
        took = time.time() - start
        return took, data.split(b"\r\n")[0].decode("latin1") if data else "connection closed with no answer"
    finally:
        sock.close()


def time_result(took, detail, ceiling, kind="timeout"):
    if took is None:
        return {"max": None, "tested_to": ceiling}
    return {"max": round(took, 1), "over": {"kind": kind, "detail": detail}}


# ---- how each server is started ----------------------------------------------------------------

def nginx(binary):
    def command(port, raised):
        more = """large_client_header_buffers 8 256k; client_max_body_size 0;
            proxy_buffer_size 256k; proxy_buffers 8 256k; proxy_busy_buffers_size 512k;
            proxy_read_timeout 300s; keepalive_requests 100000;""" if raised else ""
        d = os.path.join(WORK, f"nginx{port}")
        os.makedirs(d + "/logs", exist_ok=True)
        conf = write(f"nginx{port}/nginx.conf", f"""
            user www-data www-data; daemon off; worker_processes 1; pid {d}/pid; error_log {d}/err; events {{}}
            http {{ access_log off;
              client_body_temp_path {d}/b; proxy_temp_path {d}/p; fastcgi_temp_path {d}/f; uwsgi_temp_path {d}/u; scgi_temp_path {d}/s;
              {more} server {{ listen {HOST}:{port}; location / {{ proxy_pass http://{HOST}:{ORIGIN.port}; }} }} }}""")
        os.chmod(d, 0o777)
        return [binary, "-e", d + "/err", "-p", d, "-c", conf]
    return command


def apache(port, raised):
    mods = "/usr/lib/apache2/modules"
    more = """LimitRequestLine 262144
        LimitRequestFieldSize 262144
        LimitRequestFields 10000
        LimitRequestBody 0
        MaxKeepAliveRequests 0
        ProxyTimeout 300
        ResponseFieldSize 262144""" if raised else ""
    pp = f"ProxyPass / http://{HOST}:{ORIGIN.port}/" + (" responsefieldsize=262144" if raised else "")
    if raised:
        more = more.replace("ResponseFieldSize 262144", "")
    conf = write(f"apache{port}/httpd.conf", f"""
        ServerRoot {WORK}/apache{port}
        ServerName localhost
        PidFile {WORK}/apache{port}/pid
        ErrorLog {WORK}/apache{port}/err
        Listen {HOST}:{port}
        LoadModule mpm_event_module {mods}/mod_mpm_event.so
        LoadModule authz_core_module {mods}/mod_authz_core.so
        LoadModule proxy_module {mods}/mod_proxy.so
        LoadModule proxy_http_module {mods}/mod_proxy_http.so
        User www-data
        Group www-data
        {more}
        {pp}
        """)
    return ["apache2", "-DFOREGROUND", "-f", conf]


def haproxy(port, raised):
    more = "global\n  tune.bufsize 262144\n  tune.http.maxhdr 5000\n" if raised else ""
    conf = write(f"haproxy{port}.cfg", f"""{more}
defaults
  mode http
  timeout connect 5s
  timeout client 60s
  timeout server 60s
frontend f
  bind {HOST}:{port}
  default_backend b
backend b
  server s {HOST}:{ORIGIN.port}
""")
    return ["haproxy", "-db", "-f", conf]


def caddy(binary):
    def command(port, raised):
        glob = "servers { \n max_header_size 1MB \n }" if raised else ""
        conf = write(f"caddy{port}/Caddyfile", f"""{{
            admin off
            auto_https off
            {glob}
        }}
        http://{HOST}:{port}, http://localhost:{port} {{
            reverse_proxy {HOST}:{ORIGIN.port}
        }}
        """)
        text = open(conf).read().replace(f"http://{HOST}:{port}, http://localhost:{port}", f"http://:{port}")
        open(conf, "w").write(text)
        return [binary, "run", "--config", conf, "--adapter", "caddyfile"]
    return command


def traefik(port, raised):
    dyn = write(f"traefik{port}/dyn.yml", f"""
http:
  routers:
    r: {{ rule: "PathPrefix(`/`)", service: s, entryPoints: [web] }}
  services:
    s: {{ loadBalancer: {{ servers: [ {{ url: "http://{HOST}:{ORIGIN.port}" }} ] }} }}
""")
    more = "    http: { maxHeaderBytes: 4194304 }\n" if raised else ""
    conf = write(f"traefik{port}/traefik.yml", f"""
entryPoints:
  web:
    address: "{HOST}:{port}"
{more}
providers: {{ file: {{ filename: {dyn} }} }}
global: {{ checkNewVersion: false, sendAnonymousUsage: false }}
""")
    return [conda("traefik", "traefik"), f"--configFile={conf}"]


def lighttpd(binary, moddir=None):
    def command(port, raised):
        more = "server.max-request-field-size = 65535\n" if raised else ""
        os.makedirs(f"{WORK}/lighttpd{port}", exist_ok=True)
        conf = write(f"lighttpd{port}/l.conf", f"""
server.document-root = "{WORK}/lighttpd{port}"
server.bind = "{HOST}"
server.port = {port}
server.modules = ("mod_proxy")
server.upload-dirs = ("{WORK}/lighttpd{port}")
{more}
proxy.server = ("" => (("host" => "{HOST}", "port" => {ORIGIN.port})))
""")
        cmd = [binary, "-D", "-f", conf]
        return cmd + (["-m", moddir] if moddir else [])
    return command


def varnish(port, raised):
    vcl = write(f"varnish{port}/v.vcl", f"""vcl 4.1;
backend default {{ .host = "{HOST}"; .port = "{ORIGIN.port}"; }}
sub vcl_recv {{ return (pass); }}
""")
    more = ["-p", "http_req_hdr_len=256k", "-p", "http_req_size=512k", "-p", "http_resp_hdr_len=256k", "-p", "http_resp_size=512k",
            "-p", "workspace_client=2m", "-p", "workspace_backend=2m", "-p", "http_max_hdr=1024"] if raised else []
    os.chmod(os.path.dirname(vcl), 0o755)
    return ["varnishd", "-F", "-n", f"{WORK}/varnish{port}/n", "-a", f"{HOST}:{port}", "-f", vcl, "-s", "malloc,64m", "-j", "none", *more]


def squid(port, raised):
    more = "request_header_max_size 256 KB\nreply_header_max_size 256 KB\n" if raised else ""
    d = f"{WORK}/squid{port}"
    os.makedirs(d, exist_ok=True)
    conf = write(f"squid{port}/s.conf", f"""
http_port {HOST}:{port} accel defaultsite=localhost no-vhost
cache_peer {HOST} parent {ORIGIN.port} 0 no-query originserver name=o
http_access allow all
cache_peer_access o allow all
cache deny all
access_log none
cache_log {d}/c.log
pid_filename {d}/pid
coredump_dir {d}
shutdown_lifetime 1 seconds
logfile_rotate 0
{more}
""")
    os.chmod(d, 0o777)
    return ["squid", "-N", "-f", conf]


def h2o(port, raised):
    more = "limit-request-body: 107374182400\n" if raised else ""
    conf = write(f"h2o{port}.conf", f"""{more}user: www-data
hosts:
  default:
    listen: {{ host: {HOST}, port: {port} }}
    paths:
      /: {{ proxy.reverse.url: "http://{HOST}:{ORIGIN.port}/" }}
""")
    return ["h2o", "-m", "worker", "-c", conf]


def ats(port, raised):
    """Apache Traffic Server needs a full directory layout of its own."""
    d = f"{WORK}/ats{port}"
    for sub in ("etc", "log", "run", "cache", "lib"):
        os.makedirs(f"{d}/{sub}", exist_ok=True)
    for f in os.listdir("/etc/trafficserver"):
        if os.path.isfile(f"/etc/trafficserver/{f}"):
            shutil.copy(f"/etc/trafficserver/{f}", f"{d}/etc/{f}")
    write(f"ats{port}/runroot.yaml", f"""prefix: /usr
exec_prefix: /usr
bindir: /usr/bin
sbindir: /usr/sbin
sysconfdir: {d}/etc
datadir: {d}/cache
includedir: /usr/include
libdir: /usr/lib
libexecdir: /usr/lib/trafficserver/modules
localstatedir: {d}
runtimedir: {d}/run
logdir: {d}/log
mandir: /usr/share/man
infodir: /usr/share/info
cachedir: {d}/cache
""")
    write(f"ats{port}/etc/remap.config", f"map / http://{HOST}:{ORIGIN.port}/\n")
    write(f"ats{port}/etc/storage.config", "")
    more = "CONFIG proxy.config.http.request_header_max_size INT 1048576\nCONFIG proxy.config.http.request_line_max_size INT 1048576\nCONFIG proxy.config.http.header_field_max_size INT 1048576\n" if raised else ""
    write(f"ats{port}/etc/records.config", f"CONFIG proxy.config.http.server_ports STRING {port}\nCONFIG proxy.config.admin.user_id STRING trafficserver\nCONFIG proxy.config.http.cache.http INT 0\nCONFIG proxy.config.url_remap.remap_required INT 1\n{more}")
    subprocess.run(["chown", "-R", "trafficserver:trafficserver", d])
    return ["traffic_server", f"--run-root={d}/runroot.yaml"]


UB, CF = "ubuntu-24.04", "conda-forge"


def catalogue():
    return [
        ("nginx", ubuntu("nginx"), UB, nginx("/usr/sbin/nginx")),
        ("nginx", forge("nginx", "nginx"), CF, nginx(conda("nginx", "nginx"))),
        ("apache", ubuntu("apache2"), UB, apache),
        ("haproxy", ubuntu("haproxy"), UB, haproxy),
        ("caddy", ubuntu("caddy"), UB, caddy("/usr/bin/caddy")),
        ("caddy", forge("caddy", "caddy"), CF, caddy(conda("caddy", "caddy"))),
        ("traefik", forge("traefik", "traefik"), CF, traefik),
        ("lighttpd", ubuntu("lighttpd"), UB, lighttpd("/usr/sbin/lighttpd")),
        ("lighttpd", forge("lighttpd", "lighttpd"), CF, lighttpd(conda("lighttpd", "lighttpd"), f"{MM}/lighttpd/lib")),
        ("varnish", ubuntu("varnish"), UB, varnish),
        ("squid", ubuntu("squid"), UB, squid),
        ("h2o", ubuntu("h2o"), UB, h2o),
        ("trafficserver", ubuntu("trafficserver"), UB, ats),
    ]


def measure_server(rec, s, proxy=True, body=True):
    k, v, src = s.key, s.version, s.source
    m = lambda name, probe, **how: rec.measure(f"{k}.{name}", v, src, probe, **how)
    m("url-length", url_probe(s), ceiling=1 << 22)
    m("header-size", header_probe(s), ceiling=1 << 22)
    m("headers-total", total_probe(s), start=100, ceiling=1 << 22)
    m("header-count", count_probe(s), start=2, ceiling=20000)
    if body:
        m("body-size", body_probe(s), start=1, ceiling=2 * GIB, repeat=1, wrap_check=False)
    if proxy:
        m("response-header-size", response_header_probe(s), ceiling=1 << 22)
        m("response-header-count", response_count_probe(s), start=3, ceiling=20000)


CEILING = 400


def measure_times(rec, servers, proxy=True):
    """Waits are measured on every server at once, on fresh connections."""
    jobs = []
    for s in servers:
        base = (s.version, s.source)
        jobs.append((f"{s.key}.keepalive-idle", base, lambda s=s: time_result(*seconds_until_closed(s.port, head("/x"), CEILING, True), CEILING, "disconnect")))
        jobs.append((f"{s.key}.slow-request-headers", base, lambda s=s: time_result(*seconds_until_closed(s.port, b"GET / HTTP/1.1\r\nHost: localhost\r\n", CEILING), CEILING)))
        jobs.append((f"{s.key}.requests-per-connection", base, lambda s=s: requests_per_connection(s)))
        if proxy:
            jobs.append((f"{s.key}.app-response-wait", base, lambda s=s: slow_app(s)))
    jobs = [j for j in jobs if rec.wanted(j[0]) and not rec.done(j[0], *j[1])]
    with ThreadPoolExecutor(int(os.environ.get("AT_ONCE", 64))) as pool:
        futures = [(j, pool.submit(j[2])) for j in jobs]
        for (name, (version, source), _), f in futures:
            try:
                rec.add(name, version, source, f.result())
            except Exception as error:
                rec.errors.append({"id": name, "error": str(error)})
                print(name, version, "ERROR", error)


def slow_app(s):
    """The app behind the proxy takes CEILING seconds to answer. When does the proxy give up?"""
    start = time.time()
    r = exchange(s.port, head(f"/slow/{CEILING}"), 0, CEILING + 10)
    took = time.time() - start
    if r["status"] == 200:
        return {"max": None, "tested_to": CEILING}
    return time_result(took, f"HTTP {r['status']}" if r["status"] else r.get("why", "closed"), CEILING)


if __name__ == "__main__":
    rec = Recorder("http_proxies")
    only = sys.argv[1:]
    servers = []
    for key, version, source, command in catalogue():
        if only and key not in only:
            continue
        try:
            s = Server(key, version, source, command)
        except Exception as error:
            print("START FAILED", str(error)[-700:])
            rec.errors.append({"id": key, "error": str(error)})
            continue
        servers.append(s)
        measure_server(rec, s)
    measure_times(rec, servers)
    for s in servers:
        s.stop()
    rec.save()
