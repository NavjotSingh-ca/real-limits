"""The same echo app for every Python server: WSGI, ASGI, aiohttp, tornado and http.server."""
import json, os, sys

def report(url, headers, body):
    low = [(k.lower().replace("_", "-"), v) for k, v in headers]
    return json.dumps({"url": url, "x": sum(len(v) for k, v in low if k == "x-test"), "pad": sum(len(v) for k, v in low if k.startswith("x-pad")),
                       "n": sum(1 for k, _ in low if k.startswith("x-n")), "body": body}).encode()

def wsgi(env, start):
    got, f = 0, env["wsgi.input"]
    want = int(env.get("CONTENT_LENGTH") or 0)
    while got < want:
        d = f.read(min(1 << 20, want - got))
        if not d: break
        got += len(d)
    url = env.get("RAW_URI") or env.get("REQUEST_URI") or env["PATH_INFO"]
    out = report(len(url), [(k[5:], v) for k, v in env.items() if k.startswith("HTTP_")], got)
    start("200 OK", [("Content-Type", "application/json"), ("Content-Length", str(len(out)))])
    return [out]

async def asgi(scope, receive, send):
    if scope["type"] == "lifespan":
        while True:
            m = await receive()
            await send({"type": m["type"] + ".complete"})
            if m["type"].endswith("shutdown"): return
    if scope["type"] != "http": return
    got = 0
    while True:
        m = await receive()
        got += len(m.get("body", b""))
        if m["type"] == "http.disconnect" or not m.get("more_body"): break
    out = report(len(scope["path"]), [(k.decode("latin1"), v.decode("latin1")) for k, v in scope["headers"]], got)
    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(out)).encode())]})
    await send({"type": "http.response.body", "body": out})

if __name__ == "__main__":
    port, kind = int(os.environ["PORT"]), sys.argv[1]
    R = bool(os.environ.get("RAISED"))
    if kind == "waitress":
        import waitress; waitress.serve(wsgi, host="127.0.0.1", port=port, **(dict(max_request_header_size=1 << 20, max_request_body_size=4 << 30) if R else {}))
    elif kind == "cheroot":
        from cheroot import wsgi as w; w.Server(("127.0.0.1", port), wsgi).start()
    elif kind == "werkzeug":
        from werkzeug.serving import run_simple; run_simple("127.0.0.1", port, wsgi)
    elif kind == "http.server":
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *a): pass
            def do_GET(self):
                want = int(self.headers.get("Content-Length") or 0); got = 0
                while got < want:
                    d = self.rfile.read(min(1 << 20, want - got))
                    if not d: break
                    got += len(d)
                out = report(len(self.path), self.headers.items(), got)
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
            do_POST = do_GET
        ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    elif kind == "aiohttp":
        from aiohttp import web
        async def h(r):
            got = 0
            async for c in r.content.iter_any(): got += len(c)
            return web.Response(body=report(len(r.raw_path), r.headers.items(), got), content_type="application/json")
        app = web.Application(); app.router.add_route("*", "/{t:.*}", h); web.run_app(app, host="127.0.0.1", port=port, print=None, **(dict(max_line_size=65536, max_field_size=65536) if R else {}))
    elif kind == "tornado":
        import asyncio, tornado.web
        class T(tornado.web.RequestHandler):
            def get(self): self.set_header("Content-Type", "application/json"); self.finish(report(len(self.request.uri), self.request.headers.get_all(), len(self.request.body)))
            post = get
        async def main():
            tornado.web.Application([(r"/.*", T)]).listen(port, "127.0.0.1", **(dict(max_header_size=1 << 20, max_body_size=1 << 30) if R else {})); await asyncio.Event().wait()
        asyncio.run(main())
