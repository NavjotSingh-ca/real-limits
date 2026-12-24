// The monthly run: what may be added to the published numbers, and what may not.
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const script = new URL("../probes/compare.py", import.meta.url).pathname;
const over = { kind: "error", detail: "HTTP 400 @everyone `x` | <b>" };
const row = (id, version, max, more = {}) => ({ id, version, source: "conda-forge", max, over, ...more });

test("a number that did not come out the same twice is not added, and nothing strange is let in", () => {
  const folder = mkdtempSync(join(tmpdir(), "real-limits-"));
  mkdirSync(join(folder, "again"));
  const save = (where, results) => writeFileSync(join(folder, where), JSON.stringify({ results }));
  save("http_proxies.json", [row("nginx.header-size", "9.9.1", 8182), row("nginx.url-length", "9.9.1", 5000), row("nginx.body-size", "9.9.1", 7), row("nginx.headers-total", "9.9.1", "1; rm"), row("nginx.header-count", "$(id)", 5)]);
  save("again/http_proxies.json", [row("nginx.url-length", "9.9.1", 5000), row("nginx.body-size", "9.9.1", 8)]);
  const run = (...more) => spawnSync("python3", ["-c", `import sys, runpy; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")`, script, folder, ...more], { encoding: "utf8", env: { ...process.env, GITHUB_OUTPUT: join(folder, "output") } });
  const said = run().stdout;
  assert.match(said, /2 are for versions that were not measured before, and 1 of those have another limit/);
  assert.match(said, /Measured twice, with two answers[^]*`nginx\.body-size`/);
  assert.match(said, /2 results did not have the form of a result/);
  assert.match(said, /`HTTP 400 @everyone 'x' ' <b>`/); // as code, so that it notifies nobody
  assert.match(readFileSync(join(folder, "output"), "utf8"), /total=3\n[^]*versions=2\nchanged=1\nunsure=1/);
  assert.equal(run("--changed").stdout.trim(), "nginx.url-length");
});
