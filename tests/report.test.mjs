// Reports from people and AI agents: writing, reading back, comparing, and the automatic answer.
import test from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { spawn } from "node:child_process";
import { FIELDS, compare, read, write } from "../bin/report.js";
import { answer } from "../.github/answer-report.mjs";
import { measure } from "../bin/measure.js";

const { limits } = JSON.parse(readFileSync(new URL("../data/limits.json", import.meta.url), "utf8"));
const form = readFileSync(new URL("../.github/ISSUE_TEMPLATE/report.yml", import.meta.url), "utf8");
const one = { limit: "nginx.header-size", version: "1.24.0", value: "16000", what_happens: "HTTP 400", how: "curl ...\n### not a heading we know\nmore", who: "Claude" };

test("the form asks for the same things as the tool writes", () => {
  for (const [id, title] of FIELDS) assert.match(form, new RegExp(`id: ${id}\\n    attributes: \\{ label: ${title}[,}]`));
});

test("a report can be read back from its issue", () => {
  const r = read(write(one).body);
  assert.equal(r.limit, one.limit);
  assert.equal(r.value, "16000");
  assert.equal(r.installed, undefined);
  assert.ok(write({ ...one, how: "x".repeat(9000) }).url.length < 8000);
});

test("numbers are compared with the right version", () => {
  const v = (x) => compare(limits, { ...one, ...x }).verdict;
  assert.equal(v({ value: "8,182" }), "matches");
  assert.equal(v({ value: 8182, version: "1.24" }), "matches");
  assert.equal(v({}), "differs");
  assert.equal(v({ version: "1.99.0", value: 8182 }), "other-version");
  assert.equal(v({ version: "1.99.0" }), "other-version-differs");
  assert.equal(v({ limit: "envoy.header-size" }), "not-listed");
  assert.equal(v({ value: "a lot" }), "unclear");
  assert.equal(v({ limit: "node.body-size", version: "26.15.1", value: "none" }), "matches");
  assert.equal(v({ limit: "nginx.keepalive-idle", version: "1.24.0", value: "75.9" }), "matches");
});

test("the automatic answer repeats nothing unchecked", () => {
  const nasty = write({ limit: "nginx.header-size", version: "9 @everyone <img src=x> [x](http://bad.example)", value: "1" }).body;
  const { text, label } = answer(limits, nasty, 2);
  assert.equal(label, "report: other version");
  assert.doesNotMatch(text, /@everyone|<img|bad\.example/);
  assert.match(text, /2 other open reports/);
  for (const version of ["www.bad.example", "1.bad.example", "see http://bad.example", ""]) {
    const said = answer(limits, write({ limit: "nginx.header-size", version, value: "8182" }).body).text;
    assert.doesNotMatch(said, /bad|undefined/, version);
    assert.match(said, /Version of the report was not tested here/);
  }
  assert.match(answer(limits, write({ limit: "nginx.header-size", version: "v1.99.0-alpine3", value: "8182" }).body).text, /Version v1\.99\.0-alpine3 was not tested/);
  assert.doesNotMatch(answer(limits, write({ limit: "@everyone", version: "1", value: "1" }).body).text, /@everyone/);
});

test("measuring a server on this computer finds Node's own limit", async () => {
  const server = createServer({ maxHeaderSize: 16384 }, (q, r) => { q.resume(); q.on("end", () => r.end("ok")); }).listen(0, "127.0.0.1");
  await new Promise((r) => server.once("listening", r));
  const m = await measure(`http://127.0.0.1:${server.address().port}`, { only: ["header-size", "body-size"], most_body: 1 << 20 });
  server.close();
  assert.equal(m.results["header-size"].max, 16363);
  assert.equal(m.results["body-size"].max, null);
});

test("other people's servers are not measured", async () => {
  await assert.rejects(measure("https://example.com"), /Only servers on this computer/);
  await assert.rejects(measure("http://localhost.example.com"), /Only servers on this computer/);
});

test("the MCP server writes a report but does not send it", async () => {
  const cli = new URL("../bin/real-limits.mjs", import.meta.url).pathname;
  const p = spawn("node", [cli, "mcp"], { stdio: ["pipe", "pipe", "inherit"] });
  p.stdin.end(JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "report_difference", arguments: { limit: "nginx.header-size", version: "1.24.0", value: "16000" } } }) + "\n");
  let out = "";
  for await (const d of p.stdout) out += d;
  const text = JSON.parse(out).result.content[0].text;
  assert.match(text, /This differs/);
  assert.match(text, /Nothing has been sent/);
  assert.match(text, /issues\/new\?template=report\.yml/);
});
