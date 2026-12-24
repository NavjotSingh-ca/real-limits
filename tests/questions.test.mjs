// What people and agents really ask: pasted errors, slips of the keyboard, other languages, and things that are not in the data.
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";

const cli = new URL("../bin/real-limits.mjs", import.meta.url).pathname;
const { first, none } = JSON.parse(readFileSync(new URL("questions.json", import.meta.url), "utf8"));
const ask = (questions) => {
  const lines = questions.map((query, id) => JSON.stringify({ jsonrpc: "2.0", id, method: "tools/call", params: { name: "search_limits", arguments: { query } } }));
  const out = spawnSync("node", [cli, "mcp"], { input: lines.join("\n") + "\n", encoding: "utf8", maxBuffer: 1e9 }).stdout.trim().split("\n").map(JSON.parse);
  return questions.map((_, id) => out.find((m) => m.id === id).result);
};
const top = (text) => text.match(/^([\w.-]+\.[\w-]+) \(/m)?.[1];

test("the first answer is the right one", () => {
  const questions = Object.keys(first), answers = ask(questions);
  const wrong = questions.map((q, i) => [q, first[q], top(answers[i].content[0].text)]).filter(([, wanted, got]) => wanted !== got);
  assert.deepEqual(wrong, []);
});

test("a question that is not about this data gets no limit as its answer", () => {
  const questions = Object.keys(none), answers = ask(questions);
  questions.forEach((q, i) => {
    assert.equal(top(answers[i].content[0].text), undefined, q);
    assert.ok(answers[i].content[0].text.startsWith(none[q]), `${q}: ${answers[i].content[0].text.slice(0, 200)}`);
    assert.ok(!answers[i].isError, q);
  });
});

test("a version in the question is used, and said when it was not tested", () => {
  const [node, caddy, old, status, none, python] = ask(["node 18 header count", "caddy 2.6 header size", "postgres 9.6 max parameters", "nginx 413", "", "python 3.10 json nesting"]).map((r) => r.content[0].text);
  assert.match(node, /^node\.header-count \(Node\.js 18\./);
  assert.match(caddy, /^caddy\.header-size \(Caddy 2\.6\.2\).*1,052,627/);
  assert.match(old, /^PostgreSQL 9\.6 was not tested/);
  assert.doesNotMatch(status, /not tested/);
  assert.match(none, /^Ask with a few words/);
  assert.match(python, /Python 3\.10\.22\).*995 levels/);
});

test("very long and strange input is answered quickly", () => {
  const started = Date.now();
  const [log, word, tail, signs] = ask(["PayloadTooLargeError: request entity too large\n    at readStream (/app/node_modules/raw-body/index.js:163:17)\n".repeat(5000), "a".repeat(1e6), ", client: ".repeat(50000), "((((.*+?^${}()|[]\\ nginx\u0000 413"]);
  assert.equal(top(log.content[0].text), "express.json-body-size");
  assert.ok(word.content[0].text.length < 500);
  assert.ok(tail.content[0].text.length < 500);
  assert.equal(top(signs.content[0].text), "nginx.body-size");
  assert.ok(Date.now() - started < 15000);
});
