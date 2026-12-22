// The MCP server must work with clients from before and after the 2026-07-28 revision, and the command line must give useful exit codes.
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";

const cli = new URL("../bin/real-limits.mjs", import.meta.url).pathname;
const run = (...args) => spawnSync("node", [cli, ...args], { encoding: "utf8", maxBuffer: 1e8 });
const talk = (...messages) => spawnSync("node", [cli, "mcp"], { input: messages.map((m) => (typeof m === "string" ? m : JSON.stringify({ jsonrpc: "2.0", ...m })) + "\n").join(""), encoding: "utf8", maxBuffer: 1e8 }).stdout.trim().split("\n").filter(Boolean).map(JSON.parse).sort((a, b) => (a.id ?? 99) - (b.id ?? 99)); // answers can come in any order
const now = { _meta: { "io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {} } };
const call = (id, name, args, meta = {}) => ({ id, method: "tools/call", params: { name, arguments: args, ...meta } });

test("older clients: initialize, then use tools", () => {
  const [hello, tools, result] = talk({ id: 1, method: "initialize", params: { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "t", version: "1" } } }, { method: "notifications/initialized" }, { id: 2, method: "tools/list" }, call(3, "search_limits", { query: "nginx cookie too large" }));
  assert.equal(hello.result.protocolVersion, "2025-06-18");
  assert.equal(tools.result.tools.length, 7);
  assert.equal(tools.result.resultType, undefined);
  assert.match(result.result.content[0].text, /nginx\.header-size.*8,182/);
});

test("newer clients: no initialize", () => {
  const [found, tools, result, bad] = talk({ id: 1, method: "server/discover", params: now }, { id: 2, method: "tools/list", params: now }, call(3, "list_program_limits", { program: "postgres 16" }, now), { id: 4, method: "tools/list", params: { _meta: { "io.modelcontextprotocol/protocolVersion": "1900-01-01" } } });
  assert.ok(found.result.supportedVersions.includes("2026-07-28"));
  assert.equal(tools.result.resultType, "complete");
  assert.equal(tools.result.cacheScope, "public");
  assert.match(result.result.content[0].text, /PostgreSQL 16/);
  assert.equal(bad.error.code, -32022);
});

test("mistakes get an answer that helps", () => {
  const [a, b, c, d, e] = talk(call(1, "check_value", { id: "nginx.header-size" }), call(2, "check_value", { id: "nginx.header", value: 1 }), call(3, "list_program_limits", { program: "ngnix" }), { id: 4, method: "nope" }, "not json");
  assert.match(a.result.content[0].text, /"value" is missing/);
  assert.match(b.result.content[0].text, /nginx\.header-size/);
  assert.ok(c.result.isError);
  assert.equal(d.error.code, -32601);
  assert.equal(e.error.code, -32700);
});

test("check_stack finds the weakest part", () => {
  const [r] = talk(call(1, "check_stack", { programs: ["chrome", "nginx", "node 20", "express"], what: "body", value: 500000 }));
  assert.match(r.result.content[0].text, /^500,000 is too much for: Express \(102,400\)\./);
});

test("command line exit codes", () => {
  assert.equal(run("check", "nginx.header-size", "8182").status, 0);
  assert.equal(run("check", "nginx.header-size", "8183").status, 1);
  assert.equal(run("check", "node.body-size", "99999999999999").status, 3);
  assert.equal(run("check", "nope", "1").status, 2);
  assert.match(run("nginx", "1.24").stdout, /nginx 1\.24\.0/);
  assert.match(run("--help").stdout, /real-limits check/);
  assert.ok(JSON.parse(run("--json", "--silent").stdout).limits.every((l) => l.silent));
});
