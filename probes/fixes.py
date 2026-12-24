"""Raises each limit with its real setting, then checks that something bigger than the default now works.

Only fixes that pass here are published.
"""

import json
import os
import subprocess
import sys

import http_clients as hc
import http_proxies as hp
from core import MM, RUNS, WORK, Fail, _call, conda, run, write
from frameworks import (FORM, JSON, MULTI, fields, form_body, json_body, multi_fields, multi_file, multi_files, multi_value, post)
from http_apps import APPS, PY, go_binary, jetty, simple, tomcat
from http_proxies import Server, body_probe, count_probe, header_probe, response_header_probe, total_probe, url_probe
from wire import head

DONE = {}
ONLY = sys.argv[1:]


def check(limit_id, how, n, probe, lang="", start=None):
    """Publishes the fix only if size n (over the default limit) works with it."""
    ok, detail, _ = _call(probe, n)
    print(f"{'ok  ' if ok else 'FAIL'} {limit_id:44} n={n} {'' if ok else detail[:120]}", flush=True)
    if ok:
        DONE[limit_id] = {"how": how, "lang": lang, "tested_with": n}


def wanted(*keys):
    return not ONLY or any(k in ONLY for k in keys)


def server(key, command, checks, env=None, **kw):
    if not wanted(key):
        return
    os.environ["RAISED"] = "1"
    try:
        s = Server(key, "raised", "", command, raised=True, env=env, **kw)
    except Exception as e:
        print("START FAILED", key, str(e)[-400:])
        return
    finally:
        os.environ.pop("RAISED", None)
    try:
        for name, how, lang, n, make in checks:
            check(f"{key}.{name}", how, n, make(s), lang)
    finally:
        s.stop()


def web_servers():
    big = "large_client_header_buffers 8 256k;"
    server("nginx", hp.nginx(conda("nginx", "nginx")), [
        ("url-length", big, "nginx", 60000, url_probe),
        ("header-size", big, "nginx", 60000, header_probe),
        ("headers-total", big, "nginx", 200000, total_probe),
        ("body-size", "client_max_body_size 100m;  # 0 means no limit", "nginx", 50 << 20, body_probe),
        ("response-header-size", "proxy_buffer_size 256k;\nproxy_buffers 8 256k;\nproxy_busy_buffers_size 512k;", "nginx", 60000, response_header_probe),
        ("requests-per-connection", "keepalive_requests 100000;", "nginx", 3000, lambda s: lambda n: (hp.requests_per_connection(s, n)["max"] is None, "closed early")),
    ])
    server("apache", hp.apache, [
        ("url-length", "LimitRequestLine 262144", "apache", 60000, url_probe),
        ("header-size", "LimitRequestFieldSize 262144", "apache", 60000, header_probe),
        ("header-count", "LimitRequestFields 10000", "apache", 2000, count_probe),
        ("response-header-size", 'ProxyPass "/" "http://127.0.0.1:3000/" responsefieldsize=262144', "apache", 60000, response_header_probe),
        ("requests-per-connection", "MaxKeepAliveRequests 0  # 0 means no limit", "apache", 3000, lambda s: lambda n: (hp.requests_per_connection(s, n)["max"] is None, "closed early")),
    ])
    hb = "global\n  tune.bufsize 262144\n  tune.http.maxhdr 5000"
    server("haproxy", hp.haproxy, [
        ("url-length", "global\n  tune.bufsize 262144", "haproxy", 60000, url_probe), ("header-size", "global\n  tune.bufsize 262144", "haproxy", 60000, header_probe),
        ("headers-total", "global\n  tune.bufsize 262144", "haproxy", 100000, total_probe), ("header-count", hb, "haproxy", 1000, count_probe),
        ("response-header-size", "global\n  tune.bufsize 262144", "haproxy", 60000, response_header_probe),
    ])
    cd = "{\n\tservers {\n\t\tmax_header_size 1MB\n\t}\n}"
    server("caddy", hp.caddy(conda("caddy", "caddy")), [(k, cd, "caddyfile", 100000, p) for k, p in (("url-length", url_probe), ("header-size", header_probe), ("headers-total", total_probe))])
    tr = 'entryPoints:\n  web:\n    address: ":80"\n    http:\n      maxHeaderBytes: 4194304'
    server("traefik", hp.traefik, [(k, tr, "yaml", 1500000, p) for k, p in (("url-length", url_probe), ("header-size", header_probe), ("headers-total", total_probe))])
    li = "server.max-request-field-size = 65535"
    server("lighttpd", hp.lighttpd(conda("lighttpd", "lighttpd"), f"{MM}/lighttpd/lib"), [(k, li, "lighttpd", 40000, p) for k, p in (("url-length", url_probe), ("header-size", header_probe), ("headers-total", total_probe))])
    va = "varnishd -p http_req_hdr_len=256k -p http_req_size=512k \\\n  -p http_resp_hdr_len=256k -p http_resp_size=512k \\\n  -p workspace_client=2m -p workspace_backend=2m -p http_max_hdr=1024"
    server("varnish", hp.varnish, [("url-length", va, "sh", 60000, url_probe), ("header-size", va, "sh", 60000, header_probe), ("headers-total", va, "sh", 200000, total_probe), ("header-count", va, "sh", 500, count_probe), ("response-header-size", va, "sh", 60000, response_header_probe)])
    server("squid", hp.squid, [("header-size", "request_header_max_size 256 KB", "squid", 200000, header_probe), ("headers-total", "request_header_max_size 256 KB", "squid", 200000, total_probe), ("response-header-size", "reply_header_max_size 256 KB", "squid", 200000, response_header_probe)])
    server("h2o", hp.h2o, [("body-size", "limit-request-body: 107374182400", "yaml", (1 << 30) + (100 << 20), body_probe)])


def app_servers():
    node = conda("node26", "node")
    flag = "node --max-http-header-size=65536 server.js"
    three = lambda how, lang, n: [(k, how, lang, n, p) for k, p in (("url-length", url_probe), ("header-size", header_probe), ("headers-total", total_probe))]
    server("node", simple(node, "--max-http-header-size=65536", f"{APPS}/echo.mjs"), three(flag, "sh", 50000))
    server("gunicorn", simple("/opt/py/bin/gunicorn", "--chdir", APPS, "-b", "127.0.0.1:{port}", "--limit-request-line", "0", "--limit-request-field_size", "65536", "--limit-request-fields", "1000", "pyapp:wsgi"), [
        ("url-length", "gunicorn --limit-request-line 0 app:app  # 0 means no limit", "sh", 60000, url_probe), ("header-size", "gunicorn --limit-request-field_size 65536 app:app", "sh", 60000, header_probe), ("header-count", "gunicorn --limit-request-fields 1000 app:app", "sh", 500, count_probe)])
    server("uvicorn-h11", simple("/opt/py/bin/uvicorn", "--app-dir", APPS, "--http", "h11", "--h11-max-incomplete-event-size", "1048576", "--port", "{port}", "--log-level", "warning", "pyapp:asgi"), three("uvicorn --h11-max-incomplete-event-size 1048576 app:app", "sh", 500000))
    server("uwsgi", simple("uwsgi", "--plugin", "/usr/lib/uwsgi/plugins/python3_plugin.so", "--http-socket", "127.0.0.1:{port}", "--wsgi-file", f"{APPS}/pyapp.py", "--callable", "wsgi", "--threads", "4", "--master", "--buffer-size", "65535"), [("url-length", "uwsgi --buffer-size 65535", "sh", 20000, url_probe), ("header-size", "uwsgi --buffer-size 65535", "sh", 50000, header_probe)])
    server("waitress", simple(PY, f"{APPS}/pyapp.py", "waitress"), three("waitress.serve(app, max_request_header_size=1 << 20)", "python", 500000))
    server("aiohttp", simple(PY, f"{APPS}/pyapp.py", "aiohttp"), [("url-length", "web.run_app(app, max_line_size=65536)", "python", 50000, url_probe), ("header-size", "web.run_app(app, max_field_size=65536)", "python", 50000, header_probe)])
    server("tornado", simple(PY, f"{APPS}/pyapp.py", "tornado"), three("app.listen(8888, max_header_size=1 << 20)", "python", 500000))
    kk = "builder.WebHost.ConfigureKestrel(o =>\n    o.Limits.%s);"
    kf = "builder.Services.Configure<FormOptions>(o =>\n    o.%s);"
    multi = lambda path, ctype, make, key, want: lambda s: lambda n: hp.judge(post(s, path, ctype, make(n)), lambda g: g.get(key) == want(n))
    kestrel = simple("env", f"DOTNET_ROOT={MM}/dn/lib/dotnet", "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1", "/tmp/kestrel/out/kestrel")
    server("kestrel", kestrel, [
        ("url-length", kk % "MaxRequestLineSize = 65536", "csharp", 50000, url_probe), ("header-size", kk % "MaxRequestHeadersTotalSize = 1 << 20", "csharp", 500000, header_probe), ("headers-total", kk % "MaxRequestHeadersTotalSize = 1 << 20", "csharp", 300000, total_probe),
        ("header-count", kk % "MaxRequestHeaderCount = 1000", "csharp", 500, count_probe), ("body-size", kk % "MaxRequestBodySize = 1L << 30", "csharp", 100 << 20, body_probe),
        ("form-fields", kf % "ValueCountLimit = 10000", "csharp", 5000, multi("/form", FORM, fields, "keys", lambda n: n)),
        ("form-value-size", kf % "ValueLengthLimit = 100 << 20", "csharp", 20 << 20, multi("/form", FORM, lambda n: b"a=" + b"a" * n, "size", lambda n: n)),
        ("form-field-name-length", kf % "KeyLengthLimit = 65536", "csharp", 10000, multi("/form", FORM, lambda n: b"k" * n + b"=1", "name", lambda n: n)),
        ("json-nesting", "builder.Services.ConfigureHttpJsonOptions(o =>\n    o.SerializerOptions.MaxDepth = 500);", "csharp", 200, multi("/json", JSON, lambda n: b"[" * n + b"1" + b"]" * n, "size", lambda n: 1)),
    ])

    def tomcat_raised(port, raised):
        cmd = tomcat(port, raised)
        conf = f"{WORK}/tomcat{port}/conf/server.xml"
        text = open(conf).read().replace('protocol="HTTP/1.1"', 'protocol="HTTP/1.1" maxHttpRequestHeaderSize="65536" maxPostSize="10485760" maxParameterCount="50000"')
        open(conf, "w").write(text)
        return cmd
    con = '<Connector port="8080" protocol="HTTP/1.1"\n           %s />'
    server("tomcat", tomcat_raised, three(con % 'maxHttpRequestHeaderSize="65536"', "xml", 50000) + [
        ("form-body-size", con % 'maxPostSize="10485760"', "xml", 5 << 20, multi("/form", FORM, form_body, "size", lambda n: n - 2)),
        ("form-fields", con % 'maxParameterCount="50000"', "xml", 20000, multi("/form", FORM, fields, "keys", lambda n: n))])


def frameworks():
    m = lambda path, ctype, make, key="size", less=0: lambda s: lambda n: hp.judge(post(s, path, ctype, make(n)), lambda g: (g.get(key) == n - less, f"got {g}"))
    node = lambda kind: simple(conda("node24", "node"), f"{APPS}/frameworks.mjs", kind)
    py = lambda kind: simple(PY, f"{APPS}/pyframeworks.py", kind)
    five = 5 << 20
    server("express", node("express"), [
        ("json-body-size", "app.use(express.json({ limit: '10mb' }));", "js", five, m("/json", JSON, json_body, less=8)),
        ("urlencoded-body-size", "app.use(express.urlencoded({ extended: false, limit: '10mb' }));", "js", five, m("/form", FORM, form_body, less=2)),
        ("text-body-size", "app.use(express.text({ limit: '10mb' }));", "js", five, m("/text", "text/plain", lambda n: b"a" * n)),
        ("raw-body-size", "app.use(express.raw({ limit: '10mb' }));", "js", five, m("/raw", "application/octet-stream", lambda n: b"a" * n)),
        ("urlencoded-fields", "app.use(express.urlencoded({ extended: false, parameterLimit: 10000 }));", "js", 5000, m("/form", FORM, fields, "keys")),
    ])
    server("fastify", node("fastify"), [
        ("json-body-size", "const app = fastify({ bodyLimit: 10 * 1024 * 1024 });", "js", five, m("/json", JSON, json_body, less=8)),
        ("route-parameter-length", "const app = fastify({ routerOptions: { maxParamLength: 500 } });", "js", 400, lambda s: lambda n: hp.judge(s.ask(head("/item/" + "a" * n)), lambda g: g["size"] == n)),
    ])
    server("koa", node("koa"), [("json-body-size", "app.use(bodyParser({ jsonLimit: '10mb' }));", "js", five, m("/json", JSON, json_body, less=8)), ("urlencoded-body-size", "app.use(bodyParser({ formLimit: '10mb' }));", "js", five, m("/form", FORM, form_body, less=2))])
    for k in list(DONE):
        if k.startswith("koa."):
            DONE["koa-bodyparser." + k.split(".")[1]] = DONE.pop(k)
    server("hapi", node("hapi"), [("json-body-size", "options: { payload: { maxBytes: 10485760 } }  // on the route", "js", five, m("/json", JSON, json_body, less=8))])
    server("multer", node("multer"), [("field-value-size", "multer({ limits: { fieldSize: 10 * 1024 * 1024 } })", "js", five, m("/upload", MULTI, multi_value))])
    server("busboy", node("busboy"), [("field-value-size", "busboy({ headers: req.headers, limits: { fieldSize: 10 * 1024 * 1024 } })", "js", five, m("/upload", MULTI, multi_value))])
    server("formidable", node("formidable"), [
        ("field-total-size", "formidable({ maxFieldsSize: 50 * 1024 * 1024 })", "js", 30 << 20, m("/upload", MULTI, multi_value)),
        ("fields", "formidable({ maxFields: 10000 })", "js", 5000, m("/upload", MULTI, multi_fields, "keys")),
        ("file-size", "formidable({ maxFileSize: 500 * 1024 * 1024, maxTotalFileSize: 500 * 1024 * 1024 })", "js", 250 << 20, m("/upload", MULTI, multi_file, "file")),
    ])
    server("flask", py("flask"), [("form-text-field-size", "app.config['MAX_FORM_MEMORY_SIZE'] = 10 * 1024 * 1024", "python", five, m("/form", MULTI, multi_value)), ("form-parts", "app.config['MAX_FORM_PARTS'] = 10000", "python", 5000, m("/form", MULTI, multi_fields, "keys"))])
    server("django", py("django"), [("body-size", "DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # settings.py", "python", five, m("/json", JSON, json_body, less=8)), ("form-fields", "DATA_UPLOAD_MAX_NUMBER_FIELDS = 10000  # settings.py", "python", 5000, m("/form", FORM, fields, "keys")), ("form-files", "DATA_UPLOAD_MAX_NUMBER_FILES = 1000  # settings.py", "python", 500, m("/form", MULTI, multi_files, "files"))])
    ff = "form = await request.form(%s)"
    server("fastapi", py("fastapi"), [("form-text-field-size", ff % "max_part_size=10 * 1024 * 1024", "python", five, m("/form", MULTI, multi_value)), ("form-fields", ff % "max_fields=10000", "python", 5000, m("/form", MULTI, multi_fields, "keys")), ("form-files", ff % "max_files=10000", "python", 3000, m("/form", MULTI, multi_files, "files"))])
    server("aiohttp", py("aiohttp"), [("json-body-size", "app = web.Application(client_max_size=10 * 1024 * 1024)", "python", five, m("/json", JSON, json_body, less=8)), ("form-text-field-size", "app = web.Application(client_max_size=10 * 1024 * 1024)", "python", five, m("/form", MULTI, multi_value))])
    server("bottle", py("bottle"), [("json-body-size", "bottle.BaseRequest.MEMFILE_MAX = 10 * 1024 * 1024", "python", five, m("/json", JSON, json_body, less=8)), ("urlencoded-body-size", "bottle.BaseRequest.MEMFILE_MAX = 10 * 1024 * 1024", "python", five, m("/form", FORM, form_body, less=2))])
    server("quart", py("quart"), [("json-body-size", "app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024", "python", 30 << 20, m("/json", JSON, json_body, less=8))])
    ini = lambda k, v: simple(conda("php", "php"), "-n", "-d", f"{k}={v}", "-d", "post_max_size=64M", "-d", "display_errors=0", "-S", "127.0.0.1:{port}", f"{APPS}/forms.php")
    for k, v, name, n, t in (("upload_max_filesize", "32M", "upload-file-size", 20 << 20, m("/", MULTI, multi_file, "file")), ("post_max_size", "64M", "post-body-size", 20 << 20, m("/", FORM, form_body, less=2)),
                             ("max_input_vars", "10000", "form-fields", 5000, m("/", FORM, fields, "keys")), ("max_file_uploads", "200", "files-per-request", 100, m("/", MULTI, multi_files, "files")),
                             ("max_input_nesting_level", "200", "form-array-nesting", 100, m("/", FORM, lambda n: b"d" + b"[a]" * n + b"=1", "depth"))):
        extra = "\npost_max_size = 64M  ; must be at least as big" if k == "upload_max_filesize" else ""
        server("php", ini(k, v), [(name, f"{k} = {v}  ; php.ini{extra}", "ini", n, t)])


def languages():
    from runtimes import program
    def code(limit_id, how, lang, n, cmd, source, suffix):
        if wanted(limit_id.split(".")[0]):
            check(limit_id, how, n, program(cmd, source, suffix, "fix-" + limit_id.replace(".", "-")), lang)
    py = [conda("py315", "python")]
    code("python.int-text-digits", "sys.set_int_max_str_digits(100000)", "python", 50000, py, "import sys\nn = int(sys.argv[1])\nsys.set_int_max_str_digits(100000)\nint('9' * n)\nprint('OK')", ".py")
    code("python.csv-field-size", "csv.field_size_limit(10 * 1024 * 1024)", "python", 5 << 20, py, "import sys, csv\nn = int(sys.argv[1])\ncsv.field_size_limit(10 * 1024 * 1024)\nnext(csv.reader(['a' * n]))\nprint('OK')", ".py")
    code("python.recursion-depth", "sys.setrecursionlimit(10000)", "python", 5000, py, "import sys\nn = int(sys.argv[1])\nsys.setrecursionlimit(10000)\ndef f(n): return 0 if n == 1 else f(n - 1)\nf(n)\nprint('OK')", ".py")
    node = [conda("node26", "node")]
    nh = "const n = +process.argv[2]; const { createRequire } = await import('node:module'); const need = createRequire('/opt/js/'); const ok = () => console.log('OK'), fail = (m) => console.log('FAIL ' + m);\n"
    code("node.exec-output-bytes", "exec(command, { maxBuffer: 50 * 1024 * 1024 }, callback);", "js", 10 << 20, node, nh + "need('node:child_process').exec(`head -c ${n} /dev/zero | tr '\\\\0' a`, { maxBuffer: 50 * 1024 * 1024 }, (e, o) => e ? fail(e.message) : o.length === n ? ok() : fail(o.length));", ".mjs")
    code("node.json-whole-number", "const id = '9007199254740995000';  // send big IDs as strings, or read them with BigInt", "js", 9007199254740995000, node, nh + "const t = '{\"id\":\"9007199254740995000\"}'; BigInt(JSON.parse(t).id) === 9007199254740995000n ? ok() : fail('wrong');", ".mjs")
    code("node.settimeout-delay-ms", "const wait = (ms) => ms > 2147483647\n  ? new Promise((r) => setTimeout(r, 2147483647)).then(() => wait(ms - 2147483647))\n  : new Promise((r) => setTimeout(r, ms));", "js", 3000000000, node, nh + "const wait = (ms) => ms > 2147483647 ? new Promise((r) => setTimeout(r, 2147483647)).then(() => wait(ms - 2147483647)) : new Promise((r) => setTimeout(r, ms)); let early = false; wait(n).then(() => { early = true; }); setTimeout(() => { early ? fail('fired early') : ok(); process.exit(); }, 100);", ".mjs")
    code("qs.array-items", "qs.parse(text, { arrayLimit: 1000 })", "js", 500, node, nh + "const r = need('qs').parse(Array.from({ length: n }, (_, i) => `a[]=${i}`).join('&'), { arrayLimit: 1000 }).a; Array.isArray(r) && r.length === n ? ok() : fail('not an array');", ".mjs")
    code("qs.array-index", "qs.parse(text, { arrayLimit: 1000 })", "js", 500, node, nh + "const r = need('qs').parse(`a[${n}]=x`, { arrayLimit: 1000 }).a; Array.isArray(r) ? ok() : fail('not an array');", ".mjs")
    code("qs.parameters", "qs.parse(text, { parameterLimit: 10000 })", "js", 5000, node, nh + "Object.keys(need('qs').parse(Array.from({ length: n }, (_, i) => `k${i}=1`).join('&'), { parameterLimit: 10000 })).length === n ? ok() : fail('lost some');", ".mjs")
    code("qs.object-depth", "qs.parse(text, { depth: 20 })", "js", 15, node, nh + "let r = need('qs').parse('a' + '[b]'.repeat(n) + '=1', { depth: 20 }).a, d = 0; while (r && typeof r === 'object' && 'b' in r) { d++; r = r.b; } d === n ? ok() : fail(d);", ".mjs")
    code("ws.message-size", "new WebSocketServer({ port: 8080, maxPayload: 500 * 1024 * 1024 })", "js", 150 << 20, node, nh + "const W = need('ws'); const s = new W.WebSocketServer({ port: 0, host: '127.0.0.1', maxPayload: 500 * 1024 * 1024 }); s.on('connection', (c) => c.on('message', (d) => c.send(String(d.length)))); s.on('listening', () => { const c = new W('ws://127.0.0.1:' + s.address().port); c.on('open', () => c.send(Buffer.alloc(n))); c.on('message', (m) => { +String(m) === n ? ok() : fail(m); process.exit(); }); c.on('close', (k) => { fail(k); process.exit(); }); });", ".mjs")
    code("socket.io.message-size", "const io = new Server(server, { maxHttpBufferSize: 1e8 });", "js", 5000000, node, nh + "const { Server } = need('socket.io'), { io } = need('socket.io-client'), h = need('node:http').createServer(); const s = new Server(h, { maxHttpBufferSize: 1e8 }); s.on('connection', (c) => c.on('m', (d) => c.emit('r', d.length))); h.listen(0, '127.0.0.1', () => { const c = io('http://127.0.0.1:' + h.address().port, { transports: ['websocket'], reconnection: false }); c.on('connect', () => c.emit('m', 'a'.repeat(n))); c.on('r', (k) => { k === n ? ok() : fail(k); process.exit(); }); c.on('disconnect', (w) => { fail(w); process.exit(); }); });", ".mjs")
    pre = "bcrypt.hash(createHash('sha256').update(password).digest('base64'), 12)  // and the same for compare()"
    for lib in ("bcrypt", "bcryptjs"):
        code(f"{lib}-npm.password-bytes", "import { createHash } from 'node:crypto';\n" + pre, "js", 200, node, nh + f"const b = need('{lib}'), {{ createHash }} = need('node:crypto'); const h = (p) => createHash('sha256').update(p).digest('base64'); const p = 'a'.repeat(n - 1); const x = b.hashSync(h(p + 'X'), 4); b.compareSync(h(p + 'X'), x) && !b.compareSync(h(p + 'Y'), x) ? ok() : fail('still ignored');", ".mjs")
    php = [conda("php", "php"), "-n"]
    code("php.json-decode-depth", "json_decode($text, true, 5000);", "php", 2000, php, "<?php $n = (int) $argv[1]; echo json_decode(str_repeat('[', $n) . str_repeat(']', $n), true, 5000) === null ? 'FAIL' : 'OK';", ".php")
    code("php.json-encode-depth", "json_encode($data, 0, 5000);", "php", 2000, php, "<?php $a = 1; for ($i = 0; $i < (int) $argv[1]; $i++) $a = [$a]; echo json_encode($a, 0, 5000) === false ? 'FAIL' : 'OK';", ".php")
    code("php.password-hash-bytes", "password_hash(base64_encode(hash('sha256', $password, true)), PASSWORD_BCRYPT);  // and the same for password_verify()", "php", 200, php, "<?php $h = fn($p) => base64_encode(hash('sha256', $p, true)); $p = str_repeat('a', (int) $argv[1] - 1); $x = password_hash($h($p . 'X'), PASSWORD_BCRYPT, ['cost' => 4]); echo password_verify($h($p . 'X'), $x) && !password_verify($h($p . 'Y'), $x) ? 'OK' : 'FAIL';", ".php")
    code("php.memory-one-string-bytes", "memory_limit = 512M  ; php.ini", "ini", 300 << 20, [*php, "-d", "memory_limit=512M"], "<?php $s = str_repeat('a', (int) $argv[1]); echo 'OK';", ".php")
    code("bcrypt-pypi.password-bytes", "import base64, hashlib\nready = base64.b64encode(hashlib.sha256(password).digest())\nbcrypt.hashpw(ready, bcrypt.gensalt())  # and the same before checkpw()", "python", 200, [PY], "import sys, base64, hashlib, bcrypt\nh = lambda p: base64.b64encode(hashlib.sha256(p).digest())\np = b'a' * (int(sys.argv[1]) - 1)\nx = bcrypt.hashpw(h(p + b'X'), bcrypt.gensalt(4))\nprint('OK' if bcrypt.checkpw(h(p + b'X'), x) and not bcrypt.checkpw(h(p + b'Y'), x) else 'FAIL')", ".py")
    rb = [conda("ruby", "ruby")]
    code("ruby.json-nesting", "JSON.parse(text, max_nesting: 1000)  # false means no limit", "ruby", 500, rb, "require 'json'\nn = ARGV[0].to_i\nJSON.parse('[' * n + '1' + ']' * n, max_nesting: 1000)\nputs 'OK'", ".rb")
    code("ruby.json-generate-nesting", "JSON.generate(data, max_nesting: 1000)  # false means no limit", "ruby", 500, rb, "require 'json'\na = 1\nARGV[0].to_i.times { a = [a] }\nJSON.generate(a, max_nesting: 1000)\nputs 'OK'", ".rb")
    if wanted("go"):
        src = 'package main\nimport ("bufio"; "fmt"; "os"; "strconv"; "strings")\nfunc main() { n, _ := strconv.Atoi(os.Args[1]); s := bufio.NewScanner(strings.NewReader(strings.Repeat("a", n))); s.Buffer(nil, 10*1024*1024); if s.Scan() && len(s.Text()) == n { fmt.Println("OK") } else { fmt.Println("FAIL", s.Err()) } }'
        code("go.scanner-line-bytes", "scanner.Buffer(nil, 10*1024*1024)  // before the first Scan()", "go", 5 << 20, ["env", f"HOME={WORK}", "GO111MODULE=off", "CGO_ENABLED=0", conda("go", "go"), "run"], src, ".go")


def clients():
    B = hc.BASE
    def client(limit_id, how, lang, n, cmd, read, path):
        if wanted(limit_id.split(".")[0]):
            def probe(n):
                g = read(run([*cmd, B + path.format(n)], timeout=60, cwd=WORK))
                return (g["body"] == 5 and g["status"] == 200) if "redirect" in path else g["big"] == n
            check(limit_id, how, n, probe, lang)
    from core import write
    js = lambda body, name: write(f"cl/fix-{name}.mjs", hc.NODE % body)
    py = lambda body, name: write(f"cl/fix-{name}.py", hc.PYC % hc.indent(body))
    node = conda("node26", "node")
    client("curl.redirects", "curl -L --max-redirs 100 https://example.com", "sh", 80, [conda("curl", "curl"), "-sSL", "--max-redirs", "100", "-D", "-", "-o", "/dev/null", "-w", "END %{http_code}"], hc.curl_got, "/redirect/{}")
    client("wget.redirects", "wget --max-redirect=100 https://example.com", "sh", 80, ["wget", "-t", "1", "-S", "-O", "/dev/null", "--max-redirect=100"], hc.wget_got, "/redirect/{}")
    big = "node --max-http-header-size=65536 app.js"
    client("node-fetch-builtin.response-header-size", big, "sh", 50000, [node, "--max-http-header-size=65536", js(hc.FETCH, "fetch")], hc.parse_got, "/resp-header/{}")
    client("node-http-get.response-header-size", "http.get(url, { maxHeaderSize: 65536 }, callback);", "js", 50000, [node, js(hc.NODE_HTTP.replace("http.get(url,", "http.get(url, { maxHeaderSize: 65536 },"), "hget")], hc.parse_got, "/resp-header/{}")
    client("axios.response-header-size", big, "sh", 50000, [node, "--max-http-header-size=65536", js(hc.JS["axios"], "ax1")], hc.parse_got, "/resp-header/{}")
    client("got.response-header-size", big, "sh", 50000, [node, "--max-http-header-size=65536", js(hc.JS["got"], "got1")], hc.parse_got, "/resp-header/{}")
    client("node-fetch.response-header-size", big, "sh", 50000, [node, "--max-http-header-size=65536", js(hc.JS["node-fetch"], "nf1")], hc.parse_got, "/resp-header/{}")
    client("superagent.response-header-size", big, "sh", 50000, [node, "--max-http-header-size=65536", js(hc.JS["superagent"], "sa1")], hc.parse_got, "/resp-header/{}")
    client("axios.redirects", "axios.get(url, { maxRedirects: 50 })", "js", 40, [node, js(hc.JS["axios"].replace("get(url)", "get(url, { maxRedirects: 50 })"), "ax2")], hc.parse_got, "/redirect/{}")
    client("got.redirects", "got(url, { maxRedirects: 50 })", "js", 40, [node, js(hc.JS["got"].replace("retry: { limit: 0 }", "retry: { limit: 0 }, maxRedirects: 50"), "got2")], hc.parse_got, "/redirect/{}")
    client("node-fetch.redirects", "fetch(url, { follow: 50 })", "js", 40, [node, js(hc.JS["node-fetch"].replace("f(url)", "f(url, { follow: 50 })"), "nf2")], hc.parse_got, "/redirect/{}")
    client("superagent.redirects", "superagent.get(url).redirects(50)", "js", 40, [node, js(hc.JS["superagent"].replace(".get(url)", ".get(url).redirects(50)"), "sa2")], hc.parse_got, "/redirect/{}")
    client("requests.redirects", "session = requests.Session()\nsession.max_redirects = 100", "python", 80, [PY, py("import requests\ns = requests.Session(); s.max_redirects = 100\nr = s.get(url); got(r.status_code, '', len(r.headers), r.text)", "rq")], hc.parse_got, "/redirect/{}")
    client("httpx.redirects", "httpx.Client(follow_redirects=True, max_redirects=100)", "python", 80, [PY, py("import httpx\nr = httpx.Client(follow_redirects=True, max_redirects=100).get(url); got(r.status_code, '', len(r.headers), r.text)", "hx")], hc.parse_got, "/redirect/{}")
    client("urllib3.redirects", "urllib3.request('GET', url, retries=urllib3.Retry(redirect=50, total=50))", "python", 40, [PY, py("import urllib3\nr = urllib3.request('GET', url, retries=urllib3.Retry(redirect=50, total=50)); got(r.status, '', len(r.headers), r.data)", "u3")], hc.parse_got, "/redirect/{}")
    ah = "import aiohttp\nasync def m():\n    async with aiohttp.ClientSession(%s) as s, s.get(url%s) as r: got(r.status, r.headers.get('x-big'), len(r.headers), await r.text())\nasyncio.run(m())"
    client("aiohttp-client.redirects", "session.get(url, max_redirects=50)", "python", 40, [PY, py(ah % ("", ", max_redirects=50"), "a1")], hc.parse_got, "/redirect/{}")
    client("aiohttp-client.response-header-size", "aiohttp.ClientSession(max_field_size=65536, max_line_size=65536)", "python", 50000, [PY, py(ah % ("max_field_size=65536, max_line_size=65536", ""), "a2")], hc.parse_got, "/resp-header/{}")
    client("java-httpclient.redirects", "java -Djdk.httpclient.redirects.retrylimit=50 App", "sh", 40, [], hc.parse_got, "/redirect/{}") if False else None
    code = "<?php $c = stream_context_create(['http' => ['max_redirects' => 100]]); $r = @file_get_contents($argv[1], false, $c); echo $r === false ? 'FAIL' : 'GOT 200 0 1 ' . strlen($r);"
    client("php-file-get-contents.redirects", "$context = stream_context_create(['http' => ['max_redirects' => 100]]);\nfile_get_contents($url, false, $context);", "php", 80, [conda("php", "php"), "-n", write("cl/fix-php.php", code)], hc.parse_got, "/redirect/{}")


def data_stores():
    import databases as db
    import brokers as br
    import socket
    import shutil
    if wanted("mysql"):
        import pymysql
        d, p = f"{WORK}/fixmy", db.port()
        os.makedirs(d); shutil.chown(d, "mysql", "mysql")
        my = conda("mysql9", "mysqld")
        run([my, "--no-defaults", "--initialize-insecure", "--user=mysql", f"--datadir={d}/d"], timeout=300)
        db.popen([my, "--no-defaults", f"--datadir={d}/d", f"--port={p}", f"--socket={d}/s", "--user=mysql", "--mysqlx=OFF", f"--pid-file={d}/pid", "--max-allowed-packet=256M", "--max-connections=500"], "fixmy")
        c = lambda **k: pymysql.connect(unix_socket=f"{d}/s", user="root", password="", max_allowed_packet=1 << 30, **k)
        db.wait_until(lambda: c().close() or True, 90)

        def gc(n):
            with c().cursor() as cur:
                cur.execute("set session group_concat_max_len = 1000000")
                cur.execute(f"select group_concat(x separator '') from (select repeat('a', {n}) x) q")
                return len(cur.fetchone()[0]) == n

        def size(n):
            with c().cursor() as cur:
                cur.execute("select length('" + "a" * n + "')")
                return cur.fetchone()[0] == n

        def conns(n):
            held = [c() for _ in range(n)]
            [h.close() for h in held]
            return True
        check("mysql.group-concat-length", "SET SESSION group_concat_max_len = 1000000;", 500000, gc, "sql")
        check("mysql.query-size", "[mysqld]\nmax_allowed_packet = 256M", 100 << 20, size, "ini")
        check("mysql.connections", "[mysqld]\nmax_connections = 500", 400, conns, "ini")
        db.stop_all()
    if wanted("postgresql"):
        import psycopg
        d, p, b = f"{WORK}/fixpg", db.port(), f"{MM}/pg19/bin"
        os.makedirs(d); shutil.chown(d, "postgres", "postgres")
        env = {**os.environ, "LC_ALL": "C.UTF-8"}
        run(["setpriv", "--reuid=postgres", "--regid=postgres", "--clear-groups", f"{b}/initdb", "-D", d, "-A", "trust", "-U", "postgres"], env=env)
        db.popen([f"{b}/postgres", "-D", d, "-p", str(p), "-k", d, "-c", "max_connections=300", "-c", "listen_addresses=127.0.0.1"], "fixpg", "postgres", env=env)
        dsn = f"host=127.0.0.1 port={p} user=postgres"
        db.wait_until(lambda: psycopg.connect(dsn).close() or True, 60)

        def conns(n):
            held = [psycopg.connect(dsn) for _ in range(n)]
            [h.close() for h in held]
            return True

        def hashed(n):
            with psycopg.connect(dsn, autocommit=True) as c:
                c.execute("drop table if exists t; create table t (token text); alter table t add exclude using hash (token with =)")
                # Backslashes as well, and the same text twice must still be refused.
                for text in (db.noise(n), "C:\\temp", "\\x41", "A"):
                    c.execute("insert into t values (%s)", (text,))
                    try:
                        c.execute("insert into t values (%s)", (text,))
                        return False
                    except psycopg.errors.ExclusionViolation:
                        pass
            return True
        check("postgresql.connections", "max_connections = 300  # postgresql.conf, needs a restart", 250, conns, "ini")
        check("postgresql.indexed-text-length", "ALTER TABLE t ADD EXCLUDE USING hash (token WITH =);", 100000, hashed, "sql")
        db.stop_all()
    if wanted("memcached"):
        p = db.port()
        db.popen(["memcached", "-u", "root", "-p", str(p), "-l", "127.0.0.1", "-I", "8m"], "fixmc")

        def mc(n):
            s = socket.create_connection(("127.0.0.1", p), timeout=20)
            s.sendall(b"set k 0 0 %d\r\n" % n + b"v" * n + b"\r\n")
            a = s.recv(100)
            return a.startswith(b"STORED"), a.decode()

        def ttl(n):
            import time
            s = socket.create_connection(("127.0.0.1", p), timeout=20)
            s.sendall(b"set t 0 %d 1\r\nv\r\n" % (int(time.time()) + n))
            s.recv(100)
            s.sendall(b"get t\r\n")
            return s.recv(100).startswith(b"VALUE")
        db.wait_until(lambda: mc(1)[0], 10)
        check("memcached.value-size", "memcached -I 8m", 5 << 20, mc, "sh")
        check("memcached.ttl-seconds", "expires = int(time.time()) + 60 * 86400  # past 30 days, send a date instead of a number of seconds", 60 * 86400, ttl, "python")
        db.stop_all()
    if wanted("nats"):
        p = db.port()
        conf = f"{WORK}/fixnats.conf"
        open(conf, "w").write(f'listen: "127.0.0.1:{p}"\nmax_payload: 8MB\n')
        db.popen([conda("nats", "nats-server"), "-c", conf], "fixnats")

        def pub(n):
            s = socket.create_connection(("127.0.0.1", p), timeout=20)
            f = s.makefile("rb"); f.readline()
            s.sendall(b'CONNECT {"verbose":false}\r\nPUB a %d\r\n' % n + bytes(n) + b"\r\nPING\r\n")
            return f.readline().startswith(b"PONG")
        db.wait_until(lambda: pub(1), 10)
        check("nats.message-size", "max_payload: 8MB  # nats-server.conf", 5 << 20, pub, "conf")
        db.stop_all()
    if wanted("etcd"):
        import base64, urllib.request
        p, q = db.port(), db.port()
        u, v = f"http://127.0.0.1:{p}", f"http://127.0.0.1:{q}"
        db.popen([conda("etcd", "etcd"), "--data-dir", f"{WORK}/fixetcd", "--listen-client-urls", u, "--advertise-client-urls", u, "--listen-peer-urls", v, "--initial-advertise-peer-urls", v, "--initial-cluster", f"default={v}", "--max-request-bytes", "10485760", "--max-txn-ops", "1000"], "fixetcd")
        e = lambda x: base64.b64encode(x).decode()

        def call(path, body):
            return urllib.request.urlopen(urllib.request.Request(u + path, json.dumps(body).encode()), timeout=60).status == 200
        db.wait_until(lambda: call("/v3/kv/put", {"key": e(b"a"), "value": e(b"b")}), 40)
        check("etcd.value-size", "etcd --max-request-bytes 10485760", 5 << 20, lambda n: call("/v3/kv/put", {"key": e(b"a"), "value": e(bytes(n))}), "sh")
        check("etcd.operations-per-transaction", "etcd --max-txn-ops 1000", 500, lambda n: call("/v3/kv/txn", {"success": [{"requestPut": {"key": e(b"k%d" % i), "value": e(b"x")}} for i in range(n)]}), "sh")
        db.stop_all()
    if wanted("rabbitmq"):
        import pika
        p, d = db.port(), f"{WORK}/fixrabbit"
        os.makedirs(d)
        open(f"{d}/r.conf", "w").write("max_message_size = 134217728\nchannel_max = 2047\n")
        env = {**os.environ, "HOME": d, "RABBITMQ_NODENAME": f"r{p}@localhost", "RABBITMQ_NODE_PORT": str(p), "RABBITMQ_NODE_IP_ADDRESS": "127.0.0.1", "RABBITMQ_MNESIA_BASE": d, "RABBITMQ_LOG_BASE": d, "RABBITMQ_CONFIG_FILE": f"{d}/r.conf",
               "RABBITMQ_DIST_PORT": str(db.port()), "ERL_EPMD_PORT": str(db.port()), "RABBITMQ_ENABLED_PLUGINS_FILE": f"{d}/plugins", "RABBITMQ_PID_FILE": f"{d}/pid", "PATH": f"{MM}/rabbit/bin:" + os.environ["PATH"]}
        db.popen([conda("rabbit", "rabbitmq-server")], "fixrabbit", env=env)
        params = pika.ConnectionParameters("127.0.0.1", p, heartbeat=0)
        db.wait_until(lambda: pika.BlockingConnection(params).close() or True, 120, 1)

        def pub(n):
            c = pika.BlockingConnection(params); ch = c.channel(); q = ch.queue_declare("", exclusive=True).method.queue
            ch.confirm_delivery(); ch.basic_publish("", q, bytes(n), mandatory=True); c.close()
            return True

        def chans(n):
            c = pika.BlockingConnection(params)
            [c.channel() for _ in range(n)]
            c.close()
            return True
        check("rabbitmq.message-size", "max_message_size = 134217728  # rabbitmq.conf", 50 << 20, pub, "ini")
        check("rabbitmq.channels-per-connection", "channel_max = 2047  # rabbitmq.conf", 1000, chans, "ini")
        db.stop_all()
    if wanted("mawk"):
        check("mawk.sprintf-characters", "sudo apt install gawk  # gawk has no such limit", 1000000, lambda n: run(["gawk", "-v", f"n={n}", 'BEGIN { s = "a"; while (length(s) < n) s = s s; print length(sprintf("%s", substr(s, 1, n))) }']).stdout.strip() == str(n), "sh")


def newer():
    """Rust, NestJS, gRPC, Kubernetes, OpenSearch and Postfix."""
    from http_apps import RUST
    from runtimes import program
    m = lambda path, ctype, make, key="size", less=0: lambda s: lambda n: hp.judge(post(s, path, ctype, make(n)), lambda g: (g.get(key) == n - less, f"got {g}"))
    five = 5 << 20
    text = lambda n: b"a" * n
    bodies = lambda js, tx, fo, lang: [("json-body-size", js, lang, five, m("/json", JSON, json_body, less=8)), ("text-body-size", tx, lang, five, m("/text", "text/plain", text)), ("urlencoded-body-size", fo, lang, five, m("/form", FORM, form_body, less=2))]
    one = "let app = app.layer(axum::extract::DefaultBodyLimit::max(10 * 1024 * 1024));"
    server("axum", simple(RUST, "axum"), [*bodies(one, one, one, "rust"), ("body-size", one, "rust", five, body_probe), ("file-size", one, "rust", five, m("/upload", MULTI, multi_file, "file"))])
    actix = lambda kind: f"App::new().app_data(web::{kind}::default().limit(10 * 1024 * 1024))"
    server("actix", simple(RUST, "actix"), [*bodies(actix("JsonConfig"), actix("PayloadConfig"), actix("FormConfig"), "rust"), ("body-size", actix("PayloadConfig"), "rust", five, body_probe)])
    rocket = lambda kind: f'# Rocket.toml\n[default.limits]\n{kind} = "10 MiB"'
    if wanted("rocket"):  # the settings in Rocket.toml and in code are the same; this tests the file
        write("Rocket.toml", '[default]\naddress = "127.0.0.1"\n[default.limits]\njson = "10 MiB"\nstring = "10 MiB"\nform = "10 MiB"\nbytes = "10 MiB"\n')
        server("rocket", simple(RUST, "rocket"), [*bodies(rocket("json"), rocket("string"), rocket("form"), "toml"), ("body-size", rocket("bytes"), "toml", five, body_probe)], env={"ROCKET_CONFIG": f"{hp.WORK}/Rocket.toml"})
    nest = "const app = await NestFactory.create<NestExpressApplication>(AppModule);\napp.useBodyParser("
    server("nestjs", simple(conda("node24", "node"), f"{APPS}/frameworks.mjs", "nestjs"), [
        ("json-body-size", nest + "'json', { limit: '10mb' });", "ts", five, m("/json", JSON, json_body, less=8)),
        ("urlencoded-body-size", nest + "'urlencoded', { limit: '10mb', extended: true });", "ts", five, m("/form", FORM, form_body, less=2)),
        ("urlencoded-fields", nest + "'urlencoded', { extended: true, parameterLimit: 10000 });", "ts", 5000, m("/form", FORM, fields, "keys")),
    ])
    import rpc
    if wanted("grpc-python"):
        for name, what, how in (("request-message-size", "request", "grpc.server(pool, options=[('grpc.max_receive_message_length', 50 * 1024 * 1024)])"), ("answer-message-size", "answer", "grpc.insecure_channel(target, options=[('grpc.max_receive_message_length', 50 * 1024 * 1024)])"),
                                ("metadata-size", "metadata", "grpc.server(pool, options=[('grpc.max_metadata_size', 1024 * 1024), ('grpc.absolute_max_metadata_size', 1024 * 1024)])")):
            new = "[('grpc.max_receive_message_length', 50 << 20), ('grpc.max_metadata_size', 1 << 20), ('grpc.absolute_max_metadata_size', 1 << 20)]"
            src = rpc.PYTHON.replace("%r", repr(what), 1).replace("options=[]", f"options={new}")
            check(f"grpc-python.{name}", how, 100000 if what == "metadata" else 20 << 20, program([PY], src, ".py", f"fix-grpc-{what}"), "python")
    if wanted("grpc-node"):
        for name, what, how in (("request-message-size", "request", "new grpc.Server({ 'grpc.max_receive_message_length': 50 * 1024 * 1024 })"), ("answer-message-size", "answer", "new Client(address, credentials, { 'grpc.max_receive_message_length': 50 * 1024 * 1024 })")):
            src = rpc.NODE.replace("%r", repr(what), 1).replace(": {})", ": { 'grpc.max_receive_message_length': 50 << 20 })").replace("? {} : BIG", "? { 'grpc.max_receive_message_length': 50 << 20 } : BIG")
            check(f"grpc-node.{name}", how, 20 << 20, program([conda("node24", "node")], src, ".mjs", f"fix-grpc-node-{what}"), "js")
    import databases
    import platforms
    if wanted("kubernetes"):
        check("kubernetes.kubectl-apply-size", "kubectl apply --server-side -f file.yaml", 900000, platforms.kubectl_apply(*platforms.start_kubernetes(), "--server-side"), "shell")
        databases.stop_all()
    if wanted("opensearch"):
        _, call, index = platforms.start_opensearch()
        up = {"index.max_result_window": 50000, "index.mapping.total_fields.limit": 5000, "index.mapping.depth.limit": 50, "index.mapping.nested_fields.limit": 200, "index.mapping.nested_objects.limit": 50000, "index.max_terms_count": 200000, "index.max_regex_length": 5000, "index.max_inner_result_window": 1000}
        for key, value in (("search.max_buckets", 200000), ("indices.query.bool.max_clause_count", 5000)):
            call("PUT", "/_cluster/settings", {"persistent": {key: value}})
        t = platforms.tests(call, index, up)
        put = lambda key: f'PUT /my-index/_settings\n{{ "{key}": {up[key]} }}'
        cluster = lambda key, value: f'PUT /_cluster/settings\n{{ "persistent": {{ "{key}": {value} }} }}'
        for name, key, n in (("fields-per-index", "index.mapping.total_fields.limit", 4000), ("field-nesting", "index.mapping.depth.limit", 40), ("nested-fields-per-index", "index.mapping.nested_fields.limit", 150)):
            check(f"opensearch.{name}", put(key), n, t[name], "json")
        index(up, platforms.KINDS)
        for name, key, n in (("nested-objects-per-document", "index.mapping.nested_objects.limit", 30000), ("result-window", "index.max_result_window", 40000), ("terms-per-query", "index.max_terms_count", 150000), ("inner-hits-window", "index.max_inner_result_window", 800), ("regex-length", "index.max_regex_length", 4000)):
            check(f"opensearch.{name}", put(key), n, t[name], "json")
        check("opensearch.aggregation-buckets", cluster("search.max_buckets", 200000), 150000, t["aggregation-buckets"], "json")
        check("opensearch.bool-clauses", cluster("indices.query.bool.max_clause_count", 5000), 4000, t["bool-clauses"], "json")
        databases.stop_all()
    if wanted("postfix"):
        import mail
        check("postfix.message-size", "message_size_limit = 50000000  # main.cf", 30 << 20, mail.message(mail.start("message_size_limit = 50000000")), "ini")
        databases.stop_all()


if __name__ == "__main__":
    path = os.path.join(RUNS, "fixes.json")
    for part in (web_servers, app_servers, frameworks, languages, clients, data_stores, newer):
        try:
            part()
        except Exception as e:
            import traceback
            traceback.print_exc()
    old = json.load(open(path)) if os.path.exists(path) and ONLY else {}
    old.update(DONE)
    with open(path, "w") as f:
        json.dump(dict(sorted(old.items())), f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{len(DONE)} fixes work")
