// Node, Bun and Deno (through its node:http support). Reports what reached the app.
import http from 'node:http';
http.createServer((req, res) => {
  let body = 0;
  req.on('data', (d) => (body += d.length));
  req.on('end', () => {
    const h = req.headers, raw = req.rawHeaders.filter((_, i) => i % 2 === 0).map((k) => k.toLowerCase());
    const pad = Object.entries(h).filter(([k]) => k.startsWith('x-pad')).reduce((n, [, v]) => n + v.length, 0);
    const out = JSON.stringify({ url: req.url.length, x: (h['x-test'] ?? '').length, pad, n: raw.filter((k) => k.startsWith('x-n')).length, body });
    res.setHeader('Content-Type', 'application/json');
    res.setHeader('Content-Length', out.length);
    res.end(out);
  });
}).listen(+process.env.PORT, '127.0.0.1');
