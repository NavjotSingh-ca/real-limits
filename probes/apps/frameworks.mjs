// One small app per JavaScript framework. Usage: PORT=... node frameworks.mjs <name>
import { createRequire } from 'node:module';
const need = createRequire('/opt/js/');
const port = +process.env.PORT, host = '127.0.0.1', kind = process.argv[2];
const R = !!process.env.RAISED; // the same app with its limits raised, to test that the fix works
const size = (b) => (typeof b === 'string' ? b.length : Buffer.isBuffer(b) ? b.length : (b?.a?.length ?? 0));
const seen = (b) => ({ size: size(b), keys: b && typeof b === 'object' && !Buffer.isBuffer(b) ? Object.keys(b).length : 0 });

const apps = {
  express() {
    const e = need('express'), app = e();
    app.get('/x', (q, r) => r.json({}));
    app.post('/json', e.json(R ? { limit: '10mb' } : {}), (q, r) => r.json(seen(q.body)));
    app.post('/form', e.urlencoded(R ? { extended: false, limit: '10mb', parameterLimit: 10000 } : { extended: false }), (q, r) => r.json(seen(q.body)));
    app.post('/form-extended', e.urlencoded({ extended: true }), (q, r) => r.json(seen(q.body)));
    app.post('/text', e.text(R ? { limit: '10mb' } : {}), (q, r) => r.json(seen(q.body)));
    app.post('/raw', e.raw(R ? { limit: '10mb' } : {}), (q, r) => r.json(seen(q.body)));
    app.listen(port, host);
  },
  fastify() {
    const app = need('fastify')(R ? { bodyLimit: 10485760, routerOptions: { maxParamLength: 500 } } : {});
    app.get('/x', async () => ({}));
    app.post('/json', async (q) => seen(q.body));
    app.get('/item/:id', async (q) => ({ size: q.params.id.length }));
    app.listen({ port, host });
  },
  koa() {
    const Koa = need('koa'), app = new Koa(), bp = need('koa-bodyparser');
    app.use(bp(R ? { jsonLimit: '10mb', formLimit: '10mb' } : {}));
    app.use((c) => { c.body = seen(c.request.body); });
    app.listen(port, host);
  },
  async hapi() {
    const s = need('@hapi/hapi').server({ port, host });
    s.route([{ method: 'GET', path: '/x', handler: () => ({}) }, { method: 'POST', path: '/json', handler: (q) => seen(q.payload), ...(R && { options: { payload: { maxBytes: 10485760 } } }) }]);
    await s.start();
  },
  multer() {
    const e = need('express'), app = e(), multer = need('multer');
    app.get('/x', (q, r) => r.json({}));
    app.post('/upload', multer({ storage: multer.memoryStorage(), ...(R && { limits: { fieldSize: 10485760 } }) }).any(), (q, r) => r.json({ size: q.body.a?.length ?? 0, keys: Object.keys(q.body).length, name: Math.max(0, ...Object.keys(q.body).map((k) => k.length)), file: q.files?.[0]?.size ?? 0 }));
    app.listen(port, host);
  },
  async nestjs() {
    need('reflect-metadata');
    const { Body, Controller, Get, HttpCode, Module, Post } = need('@nestjs/common'), { NestFactory } = need('@nestjs/core');
    // The same as a controller class with @Get('x'), @Post('json') and @Post('form').
    class C { x() { return {}; } json(b) { return seen(b); } form(b) { return seen(b); } }
    const on = (name, route) => { for (const d of [route, HttpCode(200)]) d(C.prototype, name, Object.getOwnPropertyDescriptor(C.prototype, name)); };
    on('x', Get('x')); on('json', Post('json')); on('form', Post('form'));
    Body()(C.prototype, 'json', 0); Body()(C.prototype, 'form', 0);
    Controller()(C);
    class App {}
    Module({ controllers: [C] })(App);
    const app = await NestFactory.create(App, { logger: false });
    if (R) { app.useBodyParser('json', { limit: '10mb' }); app.useBodyParser('urlencoded', { limit: '10mb', extended: true, parameterLimit: 10000 }); }
    await app.listen(port, host);
  },
  hono() {
    const { Hono } = need('hono'), { serve } = need('@hono/node-server'), app = new Hono();
    app.get('/x', (c) => c.json({}));
    app.post('/json', async (c) => c.json(seen(await c.req.json())));
    app.post('/form', async (c) => c.json(seen(await c.req.parseBody())));
    serve({ fetch: app.fetch, port, hostname: host });
  },
  busboy() {
    const http = need('node:http'), busboy = need('busboy');
    http.createServer((q, r) => {
      if (q.method === 'GET') return r.setHeader('content-type', 'application/json').end('{}');
      const out = { size: 0, keys: 0, name: 0 };
      const b = busboy({ headers: q.headers, ...(R && { limits: { fieldSize: 10485760 } }) });
      b.on('field', (k, v) => { out.keys++; out.name = Math.max(out.name, k.length); if (k === 'a') out.size = v.length; });
      b.on('close', () => { const s = JSON.stringify(out); r.writeHead(200, { 'content-type': 'application/json', 'content-length': s.length }).end(s); });
      b.on('error', (e) => { r.writeHead(400, { 'content-length': e.message.length }).end(e.message); });
      q.pipe(b);
    }).listen(port, host);
  },
  formidable() {
    const http = need('node:http');
    const { formidable } = need('formidable');
    http.createServer(async (q, r) => {
      const send = (c, o) => { const s = JSON.stringify(o); r.writeHead(c, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(s) }).end(s); };
      if (q.method === 'GET') return send(200, {});
      try { const [f, files] = await formidable(R ? { maxFieldsSize: 52428800, maxFields: 10000, maxFileSize: 524288000, maxTotalFileSize: 524288000 } : {}).parse(q); send(200, { size: f.a?.[0]?.length ?? 0, keys: Object.keys(f).length, file: files.f?.[0]?.size ?? 0 }); }
      catch (e) { send(e.httpCode ?? 400, { error: e.message }); }
    }).listen(port, host);
  },
};
await apps[kind]();
