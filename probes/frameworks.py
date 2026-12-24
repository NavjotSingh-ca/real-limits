"""What each web framework's own body and form parsing accepts by default."""

import json
import os
import sys

from core import MM, WORK, Fail, Recorder, conda, forge, optional, run, ubuntu, write
from http_apps import APPS, CF, PY, RUST, UB, go_binary, java_echo, jetty, pip_version, rust_version, simple, tomcat
from http_proxies import Server, judge
from runtimes import program
from wire import exchange, head

B = "limitboundary"


@optional()
def npm_version(p):
    return json.load(open(f"/opt/js/node_modules/{p}/package.json"))["version"]


def post(s, path, ctype, body, timeout=60):
    return s.ask(head(path, [f"Content-Type: {ctype}", f"Content-Length: {len(body)}"], "POST") + body, 0, timeout)


def reached(s, path, ctype, make, key="size", want=lambda n: n, lost="no error: the app saw {got} of {want}"):
    """`make(n)` builds a body; the app must report `want(n)` under `key`."""
    def probe(n):
        r = post(s, path, ctype, make(n))
        return judge(r, lambda g: (g.get(key) == want(n), lost.format(got=g.get(key), want=want(n)), "silent"))
    return probe


JSON = "application/json"
FORM = "application/x-www-form-urlencoded"
MULTI = f"multipart/form-data; boundary={B}"
json_body = lambda n: b'{"a":"' + b"a" * (n - 8) + b'"}'          # n bytes in total
form_body = lambda n: b"a=" + b"a" * (n - 2)                       # n bytes in total
fields = lambda n: b"&".join(b"k%d=1" % i for i in range(n))       # n fields
part = lambda name, value, file=False: b"--" + B.encode() + b'\r\nContent-Disposition: form-data; name="' + name + b'"' + (b'; filename="f.txt"\r\nContent-Type: text/plain' if file else b"") + b"\r\n\r\n" + value + b"\r\n"
end = b"--" + B.encode() + b"--\r\n"
multi_value = lambda n: part(b"a", b"a" * n) + end
multi_file = lambda n: part(b"f", b"a" * n, True) + end
multi_fields = lambda n: b"".join(part(b"k%d" % i, b"1") for i in range(n)) + end
multi_files = lambda n: b"".join(part(b"f%d" % i, b"1", True) for i in range(n)) + end
multi_name = lambda n: part(b"k" * n, b"1") + end
json_size = dict(start=9, ceiling=1 << 27, repeat=1)
size = dict(start=3, ceiling=1 << 27, repeat=1)


def node_app(kind):
    return simple(conda("node24", "node"), f"{APPS}/frameworks.mjs", kind)


def main():
    rec = Recorder("frameworks")
    only = sys.argv[1:]
    serve = optional(None)(Server)

    def app(key, version, source, command, tests, **kw):
        if only and key not in only:
            return
        ids = [f"{key}.{t[0]}" for t in tests]
        if not any(rec.wanted(i) for i in ids):
            return
        try:
            s = Server(key, version, source, command, **kw)
        except Exception as e:
            print("START FAILED", key, str(e)[-700:], flush=True)
            rec.errors.append({"id": key, "error": str(e)})
            return
        try:
            for name, args, how in tests:
                rec.measure(f"{key}.{name}", version, source, reached(s, *args[:3], **(args[3] if len(args) > 3 else {})), **how)
        finally:
            s.stop()

    minus8 = {"want": lambda n: n - 8}
    minus2 = {"want": lambda n: n - 2}
    keys = {"key": "keys"}

    app("express", npm_version("express"), "npm", node_app("express"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("urlencoded-body-size", ("/form", FORM, form_body, minus2), size),
        ("text-body-size", ("/text", "text/plain", lambda n: b"a" * n), size),
        ("raw-body-size", ("/raw", "application/octet-stream", lambda n: b"a" * n), size),
        ("urlencoded-fields", ("/form", FORM, fields, keys), dict(ceiling=20000)),
    ])
    app("fastify", npm_version("fastify"), "npm", node_app("fastify"), [("json-body-size", ("/json", JSON, json_body, minus8), json_size)])
    if (not only or "fastify" in only) and rec.wanted("fastify.route-parameter-length") and (s := serve("fastify", npm_version("fastify"), "npm", node_app("fastify"))):
        rec.measure("fastify.route-parameter-length", s.version, "npm", lambda n: judge(s.ask(head("/item/" + "a" * n)), lambda g: g["size"] == n), ceiling=10000)
        s.stop()
    app("koa-bodyparser", npm_version("koa-bodyparser"), "npm", node_app("koa"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("urlencoded-body-size", ("/form", FORM, form_body, minus2), size),
    ])
    app("hapi", npm_version("@hapi/hapi"), "npm", node_app("hapi"), [("json-body-size", ("/json", JSON, json_body, minus8), json_size)])
    app("multer", npm_version("multer"), "npm", node_app("multer"), [
        ("field-value-size", ("/upload", MULTI, multi_value), size),
        ("field-name-length", ("/upload", MULTI, multi_name, {"key": "name"}), dict(ceiling=100000)),
        ("file-size", ("/upload", MULTI, multi_file, {"key": "file"}), size),
    ])
    app("busboy", npm_version("busboy"), "npm", node_app("busboy"), [
        ("field-value-size", ("/upload", MULTI, multi_value), size),
        ("field-name-length", ("/upload", MULTI, multi_name, {"key": "name"}), dict(ceiling=100000)),
    ])
    app("formidable", npm_version("formidable"), "npm", node_app("formidable"), [
        ("field-total-size", ("/upload", MULTI, multi_value), size),
        ("fields", ("/upload", MULTI, multi_fields, keys), dict(ceiling=20000)),
        ("file-size", ("/upload", MULTI, multi_file, {"key": "file"}), dict(start=3, ceiling=1 << 28, repeat=1, wrap_check=False)),
    ])

    app("nestjs", npm_version("@nestjs/core"), "npm", node_app("nestjs"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("urlencoded-body-size", ("/form", FORM, form_body, minus2), size),
        ("urlencoded-fields", ("/form", FORM, fields, keys), dict(ceiling=20000)),
    ])
    app("hono", npm_version("hono"), "npm", node_app("hono"), [("json-body-size", ("/json", JSON, json_body, minus8), json_size), ("form-text-field-size", ("/form", MULTI, multi_value), size)])

    # Rust
    forms = [("json-body-size", ("/json", JSON, json_body, minus8), json_size), ("text-body-size", ("/text", "text/plain", lambda n: b"a" * n), size), ("urlencoded-body-size", ("/form", FORM, form_body, minus2), size)]
    app("axum", rust_version("axum"), "crates.io", simple(RUST, "axum"), [*forms, ("file-size", ("/upload", MULTI, multi_file, {"key": "file"}), size)])
    app("actix", rust_version("actix-web"), "crates.io", simple(RUST, "actix"), forms)
    app("rocket", rust_version("rocket"), "crates.io", simple(RUST, "rocket"), forms)

    # Next.js, production build
    def nextjs(port, raised):
        return ["env", "NEXT_TELEMETRY_DISABLED=1", conda("node24", "node"), "/opt/next/node_modules/next/dist/bin/next", "start", "/opt/next", "-H", "127.0.0.1", "-p", str(port)]
    nv = npm_version("../../next/node_modules/next")
    app("nextjs", nv, "npm", nextjs, [
        ("pages-api-body-size", ("/api/json", JSON, json_body, minus8), json_size),
        ("route-handler-body-size", ("/api/route", JSON, json_body, minus8), json_size),
    ], ready="/")
    if (not only or "nextjs" in only) and rec.wanted("nextjs.server-action-body-size") and (s := serve("nextjs", nv, "npm", nextjs, ready="/act")):
        import re
        action = re.search(rb'name="(\$ACTION_ID_[0-9a-f]+)"', s.ask(head("/act"))["body"]).group(1)
        base = len(part(action, b"") + part(b"a", b"") + end)

        def act(n):  # n bytes of request body
            r = post(s, "/act", MULTI, part(action, b"") + part(b"a", b"a" * (n - base)) + end)
            if f"len={n - base}" in r["headers"].get("set-cookie", ""):
                return True
            raise Fail(f"HTTP {r['status']}" if r["status"] else r.get("why"), "error" if r["status"] else "disconnect")
        rec.measure("nextjs.server-action-body-size", nv, "npm", act, start=base + 1, ceiling=1 << 26)
        s.stop()

    py = lambda kind: simple(PY, f"{APPS}/pyframeworks.py", kind)
    app("flask", pip_version("flask"), "pypi", py("flask"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("form-text-field-size", ("/form", MULTI, multi_value), size),
        ("urlencoded-body-size", ("/form", FORM, form_body, minus2), size),
        ("form-parts", ("/form", MULTI, multi_fields, keys), dict(ceiling=20000)),
    ])
    app("django", pip_version("django"), "pypi", py("django"), [
        ("body-size", ("/json", JSON, json_body, minus8), json_size),
        ("form-fields", ("/form", FORM, fields, keys), dict(ceiling=20000)),
        ("form-files", ("/form", MULTI, multi_files, {"key": "files"}), dict(ceiling=20000)),
    ])
    app("fastapi", pip_version("fastapi"), "pypi", py("fastapi"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("form-text-field-size", ("/form", MULTI, multi_value), size),
        ("form-fields", ("/form", MULTI, multi_fields, keys), dict(ceiling=20000)),
        ("form-files", ("/form", MULTI, multi_files, {"key": "files"}), dict(ceiling=20000)),
    ])
    app("aiohttp", pip_version("aiohttp"), "pypi", py("aiohttp"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("form-text-field-size", ("/form", MULTI, multi_value), size),
    ])
    app("bottle", pip_version("bottle"), "pypi", py("bottle"), [
        ("json-body-size", ("/json", JSON, json_body, minus8), json_size),
        ("urlencoded-body-size", ("/form", FORM, form_body, minus2), size),
    ])
    app("quart", pip_version("quart"), "pypi", py("quart"), [("json-body-size", ("/json", JSON, json_body, minus8), json_size)])

    app("kestrel", forge("dn", "dotnet-aspnetcore"), CF, simple("env", f"DOTNET_ROOT={MM}/dn/lib/dotnet", "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1", "/tmp/kestrel/out/kestrel"), [
        ("form-fields", ("/form", FORM, fields, keys), dict(ceiling=20000)),
        ("form-value-size", ("/form", FORM, lambda n: b"a=" + b"a" * n), size),
        ("form-field-name-length", ("/form", FORM, lambda n: b"k" * n + b"=1", {"key": "name"}), dict(ceiling=1 << 20)),
        ("json-nesting", ("/json", JSON, lambda n: b"[" * n + b"1" + b"]" * n, {"want": lambda n: 1}), dict(ceiling=5000)),
    ])
    lost = {"lost": "no error: getParameter() returns nothing"}
    app("tomcat", ubuntu("tomcat10"), UB, tomcat, [
        ("form-body-size", ("/form", FORM, form_body, {**minus2, **lost}), size),
        ("form-fields", ("/form", FORM, fields, keys), dict(ceiling=50000)),
    ])
    app("jetty", ubuntu("jetty9"), UB, jetty, [
        ("form-body-size", ("/form", FORM, form_body, minus2), size),
        ("form-fields", ("/form", FORM, fields, keys), dict(ceiling=50000)),
    ])
    app("go", forge("go", "go"), CF, simple(go_binary()), [("form-body-size", ("/form", FORM, form_body, {**minus2, "lost": "no error: r.FormValue() returns an empty string"}), size)])

    for ver, src, binary in ((ubuntu("php8.3-cli"), UB, "/usr/bin/php8.3"), (forge("php", "php"), CF, conda("php", "php"))):
        nested = lambda n: b"d" + b"[a]" * n + b"=1"
        app("php", ver, src, simple(binary, "-n", "-d", "display_errors=0", "-S", "127.0.0.1:{port}", f"{APPS}/forms.php"), [
            ("upload-file-size", ("/", MULTI, multi_file, {"key": "file", "lost": "no error page: $_FILES has size {got} and error code 1"}), size),
            ("post-body-size", ("/", FORM, form_body, {**minus2, "lost": "no error page: $_POST arrives empty"}), size),
            ("form-fields", ("/", FORM, fields, {**keys, "lost": "no error page: only {got} of {want} fields arrive"}), dict(ceiling=20000)),
            ("files-per-request", ("/", MULTI, multi_files, {"key": "files", "lost": "no error page: only {got} of {want} files arrive"}), dict(ceiling=2000)),
            ("form-array-nesting", ("/", FORM, nested, {"key": "depth", "lost": "no error: the field is dropped"}), dict(ceiling=2000)),
        ])

    # Libraries, tested in one process
    node = [conda("node24", "node")]
    lib = lambda name, body: program(node, "import { createRequire } from 'node:module'; const need = createRequire('/opt/js/'); const n = +process.argv[2]; const ok = () => console.log('OK'), silent = (m) => console.log('SILENT ' + m), fail = (m) => console.log('FAIL ' + String(m).split('\\n')[0]);\ntry { " + body + " } catch (e) { fail(e.message ?? e); }", ".mjs", name)
    if not only or "libs" in only:
        q = npm_version("qs")
        rec.measure("qs.array-items", q, "npm", lib("qs1", "const r = need('qs').parse(Array.from({ length: n }, (_, i) => `a[]=${i}`).join('&')).a; Array.isArray(r) ? (r.length === n ? ok() : silent(`only ${r.length} items`)) : silent('the array becomes an object with numbered keys')"), ceiling=20000)
        rec.measure("qs.array-index", q, "npm", lib("qs2", "const r = need('qs').parse(`a[${n}]=x`).a; Array.isArray(r) ? ok() : silent('the array becomes an object')"), ceiling=20000)
        rec.measure("qs.parameters", q, "npm", lib("qs3", "const r = Object.keys(need('qs').parse(Array.from({ length: n }, (_, i) => `k${i}=1`).join('&'))).length; r === n ? ok() : silent(`only ${r} of ${n} were read`)"), ceiling=20000)
        rec.measure("qs.object-depth", q, "npm", lib("qs4", "let r = need('qs').parse('a' + '[b]'.repeat(n) + '=1').a, d = 0; while (r && typeof r === 'object' && 'b' in r) { d++; r = r.b; } d === n ? ok() : silent(`only ${d} levels were read, the rest is kept as one odd key`)"), ceiling=1000)
        rec.measure("semver.version-length", npm_version("semver"), "npm", lib("semver", "need('semver').valid('1.0.0-' + 'a'.repeat(n - 6)) ? ok() : fail('valid() returns null')"), start=7, ceiling=5000)
        rec.measure("ws.message-size", npm_version("ws"), "npm", lib("ws", "const W = need('ws'); const s = new W.WebSocketServer({ port: 0, host: '127.0.0.1' }); s.on('connection', (c) => { c.on('message', (d) => c.send(String(d.length))); c.on('error', () => {}); }); s.on('listening', () => { const c = new W('ws://127.0.0.1:' + s.address().port); c.on('open', () => c.send(Buffer.alloc(n))); c.on('message', (m) => { +String(m) === n ? ok() : silent(m); process.exit(); }); c.on('close', (k) => { fail('connection closed with code ' + k); process.exit(); }); });"), ceiling=1 << 28, repeat=1, wrap_check=False)
        rec.measure("socket.io.message-size", npm_version("socket.io"), "npm", lib("sio", "const { Server } = need('socket.io'), { io } = need('socket.io-client'), h = need('node:http').createServer(); const s = new Server(h); s.on('connection', (c) => c.on('m', (d) => c.emit('r', d.length))); h.listen(0, '127.0.0.1', () => { const c = io('http://127.0.0.1:' + h.address().port, { transports: ['websocket'], reconnection: false }); c.on('connect', () => c.emit('m', 'a'.repeat(n))); c.on('r', (k) => { k === n ? ok() : silent(k); process.exit(); }); c.on('disconnect', (w) => { fail('disconnected: ' + w); process.exit(); }); });"), ceiling=1 << 25)
    rec.save()


if __name__ == "__main__":
    main()
