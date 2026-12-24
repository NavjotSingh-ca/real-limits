"""HTTP client libraries: redirects, response headers and how long they wait."""

import os
import re
import select
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from core import WORK, Fail, Recorder, conda, forge, optional, run, ubuntu, write
from http_apps import APPS, CF, PY, RUST, UB, pip_version, rust_version
from wire import HOST, Origin


class Site(Origin):
    @staticmethod
    def _answer(conn, target, low, headers, body):
        parts = target.split("/")
        status, extra, out = "200 OK", "", b"hello"
        if parts[1] == "redirect" and int(parts[2]) > 0:
            status, extra = "302 Found", f"Location: http://{HOST}:{SITE.port}/redirect/{int(parts[2]) - 1}\r\n"
        elif parts[1] == "resp-header":
            extra = "X-Big: " + "a" * int(parts[2]) + "\r\n"
        elif parts[1] == "resp-count":
            extra = "".join(f"X-N{i}: 1\r\n" for i in range(int(parts[2]) - 1))  # Content-Length makes one more
        elif parts[1] == "slow":
            # Timed here, from the request arriving to the client hanging up, so program start-up does not count.
            start = time.time()
            ready, _, _ = select.select([conn], [], [], float(parts[2]))
            if ready:
                GAVE_UP[parts[3]] = time.time() - start
                return
        conn.sendall(f"HTTP/1.1 {status}\r\n{extra}Content-Length: {len(out)}\r\n\r\n".encode() + out)


GAVE_UP = {}
SITE = Site()
BASE = f"http://{HOST}:{SITE.port}"

NODE = """import { createRequire } from 'node:module'; const need = createRequire('/opt/js/'); const url = process.argv[2];
const got = (s, h, n, b) => { console.log('GOT', s, h?.length ?? 0, n, b.length); process.exit(); };
const why = (e) => { const c = e.cause ?? e; console.log('FAIL ' + String(c.message || e.message || c.code).split('\\n')[0] + (c.code ? ` (${c.code})` : '')); process.exit(); };
try { %s } catch (e) { why(e); }"""
JS = {
    "axios": "const r = await need('axios').get(url); got(r.status, r.headers['x-big'], Object.keys(r.headers).length, r.data);",
    "got": "const m = await import('/opt/js/node_modules/got/dist/source/index.js'); const g = m.got ?? m.default; const r = await g(url, { retry: { limit: 0 } }); got(r.statusCode, r.headers['x-big'], Object.keys(r.headers).length, r.body);",
    "node-fetch": "const f = (await import('/opt/js/node_modules/node-fetch/src/index.js')).default; const r = await f(url); got(r.status, r.headers.get('x-big'), [...r.headers].length, await r.text());",
    "superagent": "const r = await need('superagent').get(url).buffer(true).parse((res, cb) => { let d = ''; res.on('data', (c) => (d += c)); res.on('end', () => cb(null, d)); }); got(r.status, r.headers['x-big'], Object.keys(r.headers).length, r.body);",
}
FETCH = "const r = await fetch(url); got(r.status, r.headers.get('x-big'), [...r.headers].length, await r.text());"
NODE_HTTP = "const http = need('node:http'); http.get(url, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => got(r.statusCode, r.headers['x-big'], Object.keys(r.headers).length, d)); }).on('error', why);"
PYC = """import sys, asyncio
url = sys.argv[1]
def got(s, h, n, b): print('GOT', s, len(h or ''), n, len(b))
try:
%s
except Exception as e:
    print('FAIL', type(e).__name__ + ':', str(e).split('\\n')[0])
"""
PYTHON = {
    "requests": "import requests\nr = requests.get(url); got(r.status_code, r.headers.get('x-big'), len(r.headers), r.text)",
    "httpx": "import httpx\nr = httpx.get(url, follow_redirects=True); got(r.status_code, r.headers.get('x-big'), len(r.headers), r.text)",
    "urllib3": "import urllib3\nr = urllib3.request('GET', url); got(r.status, r.headers.get('x-big'), len(r.headers), r.data)",
    "aiohttp-client": "import aiohttp\nasync def m():\n    async with aiohttp.ClientSession() as s, s.get(url) as r: got(r.status, r.headers.get('x-big'), len(r.headers), await r.text())\nasyncio.run(m())",
}
URLLIB = "import urllib.request\nr = urllib.request.urlopen(url); got(r.status, r.headers.get('x-big'), len(r.headers), r.read())"
indent = lambda s: "\n".join("    " + l for l in s.split("\n"))


def script(cmd, source, suffix, name):
    path = write(f"cl/run-{name}{suffix}", source)
    return lambda url: [*cmd, path, url]


def parse_got(r):
    out = r.stdout.strip().split("\n")[-1] if r.stdout.strip() else ""
    if out.startswith("GOT "):
        s, h, n, b = map(int, out[4:].split())
        return {"status": s, "big": h, "n": n, "body": b}
    raise Fail(out[5:] if out.startswith("FAIL ") else (r.stderr.strip().split("\n") or [""])[-1] or f"exit code {r.returncode}")


def curl(binary):
    return lambda url: [binary, "-sSL", "-D", "-", "-o", "/dev/null", "-w", "END %{http_code} %{num_redirects}", url]


def curl_got(r):
    if r.returncode:
        raise Fail(r.stderr.strip().split("\n")[0])
    big = re.findall(r"^X-Big: (.*?)\r?$", r.stdout, re.M)
    return {"status": int(re.search(r"END (\d+)", r.stdout).group(1)), "big": len(big[-1]) if big else 0, "n": len(re.findall(r"^X-N", r.stdout, re.M)) + 1, "body": 5}


def wget_got(r):
    if r.returncode:
        lines = [l.strip() for l in r.stderr.strip().split("\n") if l.strip()]
        raise Fail(next((l for l in lines if "exceeded" in l or "rror" in l or "failed" in l), lines[-1] if lines else f"exit code {r.returncode}"))
    big = re.findall(r"X-Big: (a*)", r.stderr)
    return {"status": 200, "big": len(big[-1]) if big else 0, "n": len(re.findall(r"X-N\d", r.stderr)) + 1, "body": 5}


def catalogue():
    import json
    ver = lambda *c: run(list(c)).stdout.split("\n")[0]
    nv = optional()(lambda p: json.load(open(f"/opt/js/node_modules/{p}/package.json"))["version"])
    node = conda("node24", "node")
    out = [
        ("curl", ubuntu("curl"), UB, curl("/usr/bin/curl"), curl_got),
        ("curl", forge("curl", "curl"), CF, curl(conda("curl", "curl")), curl_got),
        ("wget", ubuntu("wget"), UB, lambda url: ["wget", "-t", "1", "-S", "-O", "/dev/null", url], wget_got),
        ("node-fetch-builtin", forge("node24", "nodejs"), CF, script([node], NODE % FETCH, ".mjs", "fetch24"), parse_got),
        ("node-fetch-builtin", forge("node26", "nodejs"), CF, script([conda("node26", "node")], NODE % FETCH, ".mjs", "fetch26"), parse_got),
        ("node-http-get", forge("node24", "nodejs"), CF, script([node], NODE % NODE_HTTP, ".mjs", "nodehttp"), parse_got),
        ("bun-fetch", forge("bun", "bun"), CF, script([conda("bun", "bun")], NODE % FETCH, ".mjs", "bun"), parse_got),
        ("deno-fetch", forge("deno", "deno"), CF, script([conda("deno", "deno"), "run", "-A"], NODE % FETCH, ".mjs", "deno"), parse_got),
        ("python-urllib", ubuntu("python3.12"), UB, script(["/usr/bin/python3.12"], PYC % indent(URLLIB), ".py", "urllib312"), parse_got),
        ("python-urllib", forge("py315", "python"), CF, script([conda("py315", "python")], PYC % indent(URLLIB), ".py", "urllib315"), parse_got),
    ]
    for lib, src in JS.items():
        out.append((lib, nv(lib), "npm", script([node], NODE % src, ".mjs", lib), parse_got))
    for lib, src in PYTHON.items():
        out.append((lib, pip_version(lib.replace("-client", "")), "pypi", script([PY], PYC % indent(src), ".py", lib), parse_got))
    gobin = f"{WORK}/goclient"
    build = optional(None)(run)
    r = build([conda("go", "go"), "build", "-o", gobin, f"{APPS}/clients.go"], env={**os.environ, "HOME": WORK, "GO111MODULE": "off", "CGO_ENABLED": "0"}, timeout=300)
    assert os.environ.get("LATEST") or not r.returncode, r.stderr
    out.append(("reqwest", rust_version("reqwest"), "crates.io", lambda url: [RUST, "get", url], parse_got))
    out.append(("go-http-get", forge("go", "go"), CF, lambda url: [gobin, url], parse_got))
    build([conda("jdk", "javac"), "-nowarn", "-d", WORK, f"{APPS}/Get.java"])
    out.append(("java-httpclient", forge("jdk", "openjdk"), CF, lambda url: [conda("jdk", "java"), "-cp", WORK, "Get", "client", url], parse_got))
    out.append(("java-urlconnection", forge("jdk", "openjdk"), CF, lambda url: [conda("jdk", "java"), "-cp", WORK, "Get", "conn", url], parse_got))
    for v, src, b in ((ubuntu("php8.3-cli"), UB, "/usr/bin/php8.3"), (forge("php", "php"), CF, conda("php", "php"))):
        code = "<?php $r = @file_get_contents($argv[1], false, null, 0); $h = function_exists('http_get_last_response_headers') ? http_get_last_response_headers() : ($http_response_header ?? []); if ($r === false) { echo 'FAIL ' . (error_get_last()['message'] ?? 'returns false'); exit; } $big = 0; $n = 0; foreach ($h as $l) { if (str_starts_with($l, 'X-Big: ')) $big = strlen($l) - 7; if (str_starts_with($l, 'X-N')) $n++; } echo \"GOT 200 $big \" . ($n + 1) . ' ' . strlen($r);"
        out.append(("php-file-get-contents", v, src, script([b, "-n"], code, ".php", f"php{v}"), parse_got))
    return out


CEILING = 400


def main():
    rec = Recorder("http_clients")
    only = sys.argv[1:]
    todo = [c for c in catalogue() if not only or c[0] in only]
    waits = []
    for key, version, source, cmd, read in todo:
        def ask(path, timeout=60):
            return read(run(cmd(BASE + path), timeout=timeout, cwd=WORK))

        def redirects(n):
            g = ask(f"/redirect/{n}")
            return (g["status"] == 200 and g["body"] == 5), f"stops and hands you the HTTP {g['status']} redirect", "silent"
        if key != "node-http-get":  # does not follow redirects at all
            rec.measure(f"{key}.redirects", version, source, redirects, ceiling=200)
        rec.measure(f"{key}.response-header-size", version, source, lambda n: (ask(f"/resp-header/{n}")["big"] == n, "no error: the header was cut or dropped", "silent"), ceiling=1 << 24, repeat=1)
        rec.measure(f"{key}.response-header-count", version, source, lambda n: (ask(f"/resp-count/{n}")["n"] == n, "no error: headers were dropped", "silent"), ceiling=20000, repeat=1)
        if rec.wanted(f"{key}.wait-for-response"):
            waits.append((key, version, source, cmd, read))

    def wait(c):
        key, version, source, cmd, read = c
        tag = f"{key}-{version}"
        try:
            read(run(cmd(BASE + f"/slow/{CEILING}/{tag}"), timeout=CEILING + 60, cwd=WORK))
            return {"max": None, "tested_to": CEILING}
        except Fail as f:
            return {"max": round(GAVE_UP[tag], 1), "over": {"kind": "timeout", "detail": f.detail}}
    with ThreadPoolExecutor(40) as pool:
        for c, r in zip(waits, pool.map(optional(None)(wait), waits)):
            if r is None:
                continue
            rec.add(f"{c[0]}.wait-for-response", c[1], c[2], r)
    rec.save()


if __name__ == "__main__":
    main()
