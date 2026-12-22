Deno.serve({ port: +Deno.env.get('PORT'), hostname: '127.0.0.1' }, async (req) => {
  let pad = 0, n = 0; for (const [k, v] of req.headers) { if (k.startsWith('x-pad')) pad += v.length; if (k.startsWith('x-n')) n++; }
  let body = 0; if (req.body) for await (const c of req.body) body += c.length;
  return Response.json({ url: req.url.length - new URL(req.url).origin.length, x: (req.headers.get('x-test') ?? '').length, pad, n, body });
});
