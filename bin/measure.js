// Finds the limits of a web server that runs on this computer, with the same requests as probes/http_proxies.py.
// It only changes sizes and counts. It never sends anything found on the computer.

import { connect } from "node:net";
import { connect as connectTls } from "node:tls";

const LOCAL = /^(localhost|127(\.\d+){3}|\[::1\]|.+\.localhost)$/i;
const CHUNK = Buffer.alloc(1 << 16);

/** Sends one request and reads the start of the answer: { status, server } or { why }. */
function ask(at, lines, { method = "GET", path = at.path, body = 0, seconds = 20 } = {}) {
  return new Promise((done) => {
    const open = at.tls ? connectTls({ host: at.host, port: at.port, rejectUnauthorized: false, servername: at.tls }) : connect(at.port, at.host);
    let got = Buffer.alloc(0), ended = false;
    const end = (r) => { if (!ended) { ended = true; clearTimeout(timer); open.destroy(); done(r); } };
    const timer = setTimeout(() => end({ why: "no answer" }), seconds * 1000);
    open.setNoDelay(true);
    open.on(at.tls ? "secureConnect" : "connect", () => {
      open.write(`${method} ${path} HTTP/1.1\r\nHost: ${at.name}\r\n${lines.map((l) => l + "\r\n").join("")}\r\n`, "latin1");
      let left = body;
      const more = () => { while (left > 0 && !ended) { const part = CHUNK.subarray(0, Math.min(left, CHUNK.length)); left -= part.length; if (!open.write(part)) { open.once("drain", more); return; } } };
      more();
    });
    open.on("data", (d) => {
      got = got.length < 1 << 16 ? Buffer.concat([got, d]) : got;
      const text = got.toString("latin1"), m = text.match(/^HTTP\/1\.[01] (\d{3})([^\r\n]*)/);
      if (m && m[1] !== "100" && text.includes("\r\n\r\n")) end({ status: Number(m[1]), reason: m[2].trim(), server: text.match(/\r\nserver: *([^\r\n]*)/i)?.[1] ?? "", via: text.match(/\r\nvia: *([^\r\n]*)/i)?.[1] ?? "", powered: text.match(/\r\nx-powered-by: *([^\r\n]*)/i)?.[1] ?? "" });
    });
    // A server can hang up right after its answer. Give the answer a moment to arrive.
    open.on("error", (e) => setTimeout(() => end({ why: e.code === "ECONNREFUSED" ? "nothing is listening there" : "connection reset" }), 50));
    open.on("close", (failed) => failed || setTimeout(() => end({ why: "connection closed" }), 20)); // after an error, the line above answers
  });
}

/** Header lines, Host included, that add up to exactly n bytes. */
function totalling(at, n, piece = 4000) {
  let left = n - `Host: ${at.name}\r\n`.length, i = 0;
  const lines = [];
  while (left > 0) {
    let size = Math.min(piece, left);
    if (left - size > 0 && left - size < 20) size -= 20;
    const name = `X-Pad${i++}: `;
    lines.push(name + "a".repeat(size - name.length - 2));
    left -= size;
  }
  return lines;
}

/** Grows until it fails, halves down to the edge, then checks both sides twice more. */
async function edge(works, start, ceiling) {
  let good = start, bad = null, step = Math.max(1, start), said = "";
  const test = async (n) => { const r = await works(n); if (!r.ok) said = r.said; return r.ok; };
  if (!(await test(start))) return { failed: said };
  while (bad === null && good < ceiling) { const n = Math.min(ceiling, good + step); step *= 2; if (await test(n)) good = n; else bad = n; }
  if (bad === null) return { max: null, tested_to: ceiling };
  while (bad - good > 1) { const mid = Math.floor((good + bad) / 2); if (await test(mid)) good = mid; else bad = mid; }
  for (let i = 0; i < 2; i++) if (!(await test(good)) || (await test(bad))) return { max: good, moves: true, what_happens: said };
  return { max: good, what_happens: said };
}

const NAMES = [[/^nginx/i, "nginx"], [/^apache-coyote/i, "tomcat"], [/^apache/i, "apache"], [/^caddy/i, "caddy"], [/^lighttpd/i, "lighttpd"], [/^h2o/i, "h2o"], [/^ats\b/i, "trafficserver"], [/^squid/i, "squid"], [/^gunicorn/i, "gunicorn"], [/^uvicorn/i, "uvicorn"], [/^hypercorn/i, "hypercorn"],
  [/^daphne/i, "daphne"], [/^granian/i, "granian"], [/^waitress/i, "waitress"], [/^cheroot/i, "cheroot"], [/^werkzeug/i, "werkzeug"], [/^tornadoserver/i, "tornado"], [/aiohttp/i, "aiohttp"], [/^kestrel/i, "kestrel"], [/^jetty/i, "jetty"], [/^python\/|^simplehttp|^basehttp/i, "python-http.server"]];

/** Which program answered, as far as it says so itself. */
function guess(r) {
  if (/varnish/i.test(r.via)) return { program: "varnish" };
  for (const [pattern, program] of NAMES) if (pattern.test(r.server)) return { program, version: r.server.match(/^[^/\s]+\/(\d[\w.]*)/)?.[1] };
  if (/^php/i.test(r.powered) && !r.server) return { program: "php-builtin", version: r.powered.match(/\/(\d[\w.]*)/)?.[1] };
  return {};
}

export const PARTS = ["url-length", "header-size", "headers-total", "header-count", "body-size"];

export async function measure(address, { only = PARTS, anywhere = false, most_body = 64 << 20, tell = () => {} } = {}) {
  let url;
  try { url = new URL(/^https?:\/\//i.test(address) ? address : `http://${address}`); } catch { throw new Error(`"${address}" is not an address. Example: http://localhost:3000`); }
  if (!anywhere && !LOCAL.test(url.hostname)) throw new Error("Only servers on this computer are measured (localhost). These tests send very large requests, so run them against your own server only.");
  const at = { host: url.hostname.replace(/^\[|\]$/g, ""), name: "localhost", port: Number(url.port) || (url.protocol === "https:" ? 443 : 80), path: url.pathname + url.search, tls: url.protocol === "https:" ? url.hostname : "" };
  if (anywhere) at.name = url.host;
  const first = await ask(at, []);
  if (first.why) throw new Error(`${url.origin}: ${first.why}.`);
  const verdict = (r, normal) => ({ ok: r.status === normal, said: r.status ? `HTTP ${r.status} ${r.reason}`.trim() : `${r.why} with no HTTP answer` });
  const tests = {
    "url-length": async () => { const base = at.path + (at.path.includes("?") ? "&" : "?"); return edge(async (n) => verdict(await ask(at, [], { path: base + "a".repeat(n - base.length) }), first.status), base.length + 1, 1 << 22); },
    "header-size": () => edge(async (n) => verdict(await ask(at, ["X-Test: " + "a".repeat(n)]), first.status), 1, 1 << 22),
    "headers-total": () => edge(async (n) => verdict(await ask(at, totalling(at, n)), first.status), 100, 1 << 22),
    "header-count": () => edge(async (n) => verdict(await ask(at, Array.from({ length: n - 1 }, (_, i) => `X-N${i}: 1`)), first.status), 2, 20000),
    "body-size": async () => {
      const post = (n) => ask(at, [`Content-Length: ${n}`, "Content-Type: application/octet-stream"], { method: "POST", body: n, seconds: 60 }), small = await post(1);
      if (!small.status || small.status >= 400) return { skipped: `a small POST to ${at.path} already gets ${small.status ? `HTTP ${small.status}` : small.why}. Give an address that accepts POST.` };
      return edge(async (n) => verdict(await post(n), small.status), 1, most_body);
    },
  };
  const results = {};
  for (const part of only) { tell(part); results[part] = await tests[part](); }
  return { address: url.origin + at.path, status: first.status, ...guess(first), results };
}
