"""One small app per Python framework. Usage: PORT=... python pyframeworks.py <name>"""
import json, os, sys

port, kind = int(os.environ["PORT"]), sys.argv[1]
RAISED = bool(os.environ.get("RAISED"))  # the same app with its limits raised, to test that the fix works

if kind == "flask":
    from flask import Flask, request
    app = Flask("lim")
    if RAISED: app.config.update(MAX_FORM_MEMORY_SIZE=10 << 20, MAX_FORM_PARTS=10000)
    @app.get("/x")
    def x(): return {}
    @app.post("/form")
    def form(): return {"size": len(request.form.get("a", "")), "keys": len(request.form)}
    @app.post("/json")
    def js(): return {"size": len(request.get_json()["a"])}
    import waitress; waitress.serve(app, host="127.0.0.1", port=port)
elif kind == "django":
    from django.conf import settings
    settings.configure(DEBUG=False, ALLOWED_HOSTS=["*"], ROOT_URLCONF=__name__, SECRET_KEY="x", MIDDLEWARE=[], **(dict(DATA_UPLOAD_MAX_MEMORY_SIZE=10 << 20, DATA_UPLOAD_MAX_NUMBER_FIELDS=10000, DATA_UPLOAD_MAX_NUMBER_FILES=1000) if RAISED else {}))
    import django; django.setup()
    from django.http import JsonResponse
    from django.urls import path
    urlpatterns = [
        path("x", lambda r: JsonResponse({})),
        path("json", lambda r: JsonResponse({"size": len(json.loads(r.body)["a"])})),
        path("form", lambda r: JsonResponse({"size": len(r.POST.get("a", "")), "keys": len(r.POST), "files": len(r.FILES)})),
    ]
    from django.core.wsgi import get_wsgi_application
    import waitress; waitress.serve(get_wsgi_application(), host="127.0.0.1", port=port)
elif kind == "fastapi":
    from fastapi import FastAPI, Request
    app = FastAPI()
    @app.get("/x")
    async def x(): return {}
    @app.post("/json")
    async def js(b: dict): return {"size": len(b["a"])}
    @app.post("/form")
    async def form(r: Request):
        f = await (r.form(max_fields=10000, max_files=10000, max_part_size=10 << 20) if RAISED else r.form())
        return {"size": len(f["a"]) if isinstance(f.get("a"), str) else 0, "keys": sum(isinstance(v, str) for v in f.values()), "files": sum(not isinstance(v, str) for v in f.values())}
    import uvicorn; uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
elif kind == "aiohttp":
    from aiohttp import web
    async def h(r):
        if r.method == "GET": return web.json_response({})
        if r.path == "/form": f = await r.post(); return web.json_response({"size": len(f.get("a", "")), "keys": len(f)})
        return web.json_response({"size": len((await r.json())["a"])})
    app = web.Application(**(dict(client_max_size=10 << 20) if RAISED else {})); app.router.add_route("*", "/{t:.*}", h); web.run_app(app, host="127.0.0.1", port=port, print=None)
elif kind == "bottle":
    import bottle
    if RAISED: bottle.BaseRequest.MEMFILE_MAX = 10 << 20
    @bottle.get("/x")
    def x(): return {}
    @bottle.post("/json")
    def js(): return {"size": len(bottle.request.json["a"])}
    @bottle.post("/form")
    def form(): return {"size": len(bottle.request.forms.get("a", "")), "keys": len(bottle.request.forms)}
    import waitress; waitress.serve(bottle.default_app(), host="127.0.0.1", port=port)
elif kind == "quart":
    from quart import Quart, request
    app = Quart("lim")
    if RAISED: app.config["MAX_CONTENT_LENGTH"] = 100 << 20
    @app.get("/x")
    async def x(): return {}
    @app.post("/json")
    async def js(): return {"size": len((await request.get_json())["a"])}
    import uvicorn; uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
