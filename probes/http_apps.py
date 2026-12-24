"""App servers and language runtimes serving HTTP directly, with default limits."""

import os
import subprocess
import sys

from core import MM, WORK, Recorder, conda, forge, optional, run, said_version, ubuntu
from http_proxies import CF, UB, HOST, Server, measure_server, measure_times, write

APPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apps")
PY = "/opt/py/bin/python"


def simple(*cmd, **env):
    def command(port, raised):
        os.environ["PORT"] = str(port)
        return [str(c).replace("{port}", str(port)) for c in cmd]
    return command


@optional()
def pip_version(name):
    return run([PY, "-c", f"import importlib.metadata as m; print(m.version('{name}'))"]).stdout.strip()


@optional("/missing")
def go_binary():
    out = f"{WORK}/goecho"
    r = run([conda("go", "go"), "build", "-o", out, f"{APPS}/main.go"], env={**os.environ, "HOME": WORK, "GOFLAGS": "-mod=mod", "GO111MODULE": "off", "CGO_ENABLED": "0"}, timeout=300)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return out


@optional()
def rust_version(crate):
    lock = open("/opt/rust-app/Cargo.lock").read()
    return lock.split(f'name = "{crate}"\nversion = "')[1].split('"')[0]


RUST = "/opt/rust-app/target/release/limits"  # built from apps/rust


@optional(["/missing"])
def java_echo():
    r = run([conda("jdk", "javac"), "-d", WORK, f"{APPS}/Echo.java"])
    if r.returncode:
        raise RuntimeError(r.stderr)
    return [conda("jdk", "java"), "-cp", WORK, "Echo"]


def servlet(pkg, api, where):
    src = open(f"{APPS}/servlet/EchoServlet.java.in").read().replace("@PKG@", pkg)
    write(f"{where}/src/EchoServlet.java", src)
    os.makedirs(f"{WORK}/{where}/webapps/ROOT/WEB-INF/classes", exist_ok=True)
    r = run([conda("jdk", "javac"), "--release", "17", "-cp", api, "-d", f"{WORK}/{where}/webapps/ROOT/WEB-INF/classes", f"{WORK}/{where}/src/EchoServlet.java"])
    if r.returncode:
        raise RuntimeError(r.stderr)
    ns = "https://jakarta.ee/xml/ns/jakartaee" if pkg == "jakarta" else "http://xmlns.jcp.org/xml/ns/javaee"
    ver = "6.0" if pkg == "jakarta" else "4.0"
    write(f"{where}/webapps/ROOT/WEB-INF/web.xml", f'<web-app xmlns="{ns}" version="{ver}"><servlet><servlet-name>e</servlet-name><servlet-class>EchoServlet</servlet-class></servlet><servlet-mapping><servlet-name>e</servlet-name><url-pattern>/*</url-pattern></servlet-mapping></web-app>')


def tomcat(port, raised):
    where = f"tomcat{port}"
    servlet("jakarta", "/usr/share/tomcat10/lib/servlet-api.jar", where)
    os.makedirs(f"{WORK}/{where}/conf", exist_ok=True)
    for sub in ("logs", "temp", "work"):
        os.makedirs(f"{WORK}/{where}/{sub}", exist_ok=True)
    write(f"{where}/conf/server.xml", f'<Server port="-1"><Service name="Catalina"><Connector port="{port}" address="{HOST}" protocol="HTTP/1.1"/><Engine name="Catalina" defaultHost="localhost"><Host name="localhost" appBase="webapps"/></Engine></Service></Server>')
    write(f"{where}/conf/web.xml", open("/etc/tomcat10/web.xml").read())
    return ["env", f"CATALINA_BASE={WORK}/{where}", "CATALINA_HOME=/usr/share/tomcat10", "JAVA_HOME=/usr/lib/jvm/default-java", "/usr/share/tomcat10/bin/catalina.sh", "run"]


def jetty(port, raised):
    where = f"jetty{port}"
    servlet("javax", "/usr/share/java/servlet-api-4.0.1.jar", where)
    return ["java", f"-Djetty.home=/usr/share/jetty9", f"-Djetty.base={WORK}/{where}", "-jar", "/usr/share/jetty9/start.jar", "--module=http,deploy,webapp,ext,resources", f"jetty.http.port={port}", f"jetty.http.host={HOST}"]


def uwsgi(port, raised):
    return ["uwsgi", "--plugin", "/usr/lib/uwsgi/plugins/python3_plugin.so", "--http-socket", f"{HOST}:{port}", "--wsgi-file", f"{APPS}/pyapp.py", "--callable", "wsgi", "--threads", "4", "--master"]


def catalogue():
    node = f"{APPS}/echo.mjs"
    v = said_version
    out = [("node", v(conda(e, "node"), "--version"), CF, simple(conda(e, "node"), node)) for e in ("node18", "node20", "node24", "node26")]
    out += [
        ("bun", v(conda("bun", "bun"), "--version"), CF, simple(conda("bun", "bun"), "run", f"{APPS}/bun_serve.js")),
        ("deno", forge("deno", "deno"), CF, simple(conda("deno", "deno"), "run", "-A", f"{APPS}/deno_serve.js")),
        ("go", forge("go", "go"), CF, simple(go_binary())),
        ("java-httpserver", forge("jdk", "openjdk"), CF, simple(*java_echo())),
        ("tomcat", ubuntu("tomcat10"), UB, tomcat),
        ("jetty", ubuntu("jetty9"), UB, jetty),
        ("kestrel", forge("dn", "dotnet-aspnetcore"), CF, simple("env", f"DOTNET_ROOT={MM}/dn/lib/dotnet", "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1", "/tmp/kestrel/out/kestrel")),
        ("puma", ubuntu("puma"), UB, simple("puma", "-b", "tcp://127.0.0.1:{port}", f"{APPS}/config.ru")),
        ("php-builtin", forge("php", "php"), CF, simple(conda("php", "php"), "-n", "-S", "127.0.0.1:{port}", f"{APPS}/echo.php")),
        ("python-http.server", forge("py315", "python"), CF, simple(conda("py315", "python"), f"{APPS}/pyapp.py", "http.server")),
        ("uwsgi", ubuntu("uwsgi-core"), UB, uwsgi),
        ("gunicorn", pip_version("gunicorn"), "pypi", simple("/opt/py/bin/gunicorn", "--chdir", APPS, "-w", "2", "-b", "127.0.0.1:{port}", "pyapp:wsgi")),
        ("gunicorn-gthread", pip_version("gunicorn"), "pypi", simple("/opt/py/bin/gunicorn", "--chdir", APPS, "-k", "gthread", "--threads", "8", "-b", "127.0.0.1:{port}", "pyapp:wsgi")),
        ("uvicorn", pip_version("uvicorn"), "pypi", simple("/opt/py/bin/uvicorn", "--app-dir", APPS, "--port", "{port}", "--log-level", "warning", "pyapp:asgi")),
        ("uvicorn-h11", pip_version("uvicorn"), "pypi", simple("/opt/py/bin/uvicorn", "--app-dir", APPS, "--http", "h11", "--port", "{port}", "--log-level", "warning", "pyapp:asgi")),
        ("hypercorn", pip_version("hypercorn"), "pypi", simple("env", f"PYTHONPATH={APPS}", "/opt/py/bin/hypercorn", "-b", "127.0.0.1:{port}", "pyapp:asgi")),
        ("daphne", pip_version("daphne"), "pypi", simple("env", f"PYTHONPATH={APPS}", "/opt/py/bin/daphne", "-v", "0", "-p", "{port}", "pyapp:asgi")),
        ("granian", pip_version("granian"), "pypi", simple("env", f"PYTHONPATH={APPS}", "/opt/py/bin/granian", "--interface", "asgi", "--port", "{port}", "pyapp:asgi")),
    ]
    out += [(kind, rust_version(crate), "crates.io", simple(RUST, kind)) for kind, crate in (("axum", "axum"), ("actix", "actix-web"), ("rocket", "rocket"))]
    for kind in ("waitress", "cheroot", "werkzeug", "aiohttp", "tornado"):
        out.append((kind, pip_version(kind), "pypi", simple(PY, f"{APPS}/pyapp.py", kind)))
    return out


if __name__ == "__main__":
    rec = Recorder("http_apps")
    only = sys.argv[1:]
    servers = []
    for key, version, source, command in catalogue():
        if only and key not in only:
            continue
        try:
            s = Server(key, version, source, command)
        except Exception as error:
            print("START FAILED", key, str(error)[-900:])
            rec.errors.append({"id": key, "error": str(error)})
            continue
        servers.append(s)
        if not os.environ.get("NOSIZE"):
            measure_server(rec, s, proxy=False)
    if not os.environ.get("NOTIME"):
        measure_times(rec, servers, proxy=False)
    for s in servers:
        s.stop()
    rec.save()
