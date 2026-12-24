// The published data must be complete, consistent and up to date with the website.
import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";

const at = (p) => new URL("../" + p, import.meta.url);
const data = JSON.parse(readFileSync(at("data/limits.json"), "utf8"));

test("every limit is complete", () => {
  const ids = new Set();
  for (const l of data.limits) {
    assert.ok(!ids.has(l.id), `${l.id} is there twice`);
    ids.add(l.id);
    assert.equal(l.id, `${l.program}.${l.limit}`);
    for (const k of ["title", "counts", "unit", "version", "summary", "url", "search_words"]) assert.ok(l[k], `${l.id} has no ${k}`);
    assert.equal(l.version, l.results[0].version, l.id);
    assert.equal(l.max, l.results[0].max, l.id);
    for (const r of l.results) {
      if (r.max === null) assert.ok(r.tested_to > 0 && !r.past_it, l.id);
      else assert.ok(Number.isInteger(r.max) && r.max >= 0 && r.past_it.what_happens.length > 3, `${l.id} ${r.version}`);
    }
    if (l.fix) assert.ok(l.fix.care.length > 20, `the fix for ${l.id} does not say what it costs`);
    if (l.warning) assert.ok(l.silent && l.what_happens.endsWith(l.warning), l.id);
    if (l.fix && l.max !== null) assert.ok(l.fix.tested_with > l.max, `the fix for ${l.id} was not tested past the limit`);
  }
  assert.equal(ids.size, data.meta.limits);
  assert.equal(data.limits.reduce((n, l) => n + l.results.length, 0), data.meta.measurements);
});

test("nothing from the test machine is left in the texts", () => {
  for (const l of data.limits) assert.doesNotMatch(JSON.stringify({ ...l, setting: "", fix: "" }), /127\.0\.0\.1|reallimits-|\/tmp\/|\/home\/|\/opt\//, l.id);
});

test("every link inside the website leads somewhere", () => {
  const pages = ["index.html", ...readdirSync(at("docs/"), { withFileTypes: true }).filter((d) => d.isDirectory() && existsSync(at(`docs/${d.name}/index.html`))).map((d) => `${d.name}/index.html`)];
  assert.ok(pages.length >= data.programs.length + 2);
  for (const page of pages) {
    const html = readFileSync(at(`docs/${page}`), "utf8");
    for (const [, link] of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
      if (/^https?:/.test(link)) continue;
      const url = new URL(link.replaceAll("&amp;", "&"), new URL(`docs/${page}`, at(""))), file = new URL(url.pathname + (url.pathname.endsWith("/") ? "index.html" : ""), url);
      assert.ok(existsSync(file), `${page} links to ${link}`);
      if (url.hash) assert.ok(readFileSync(file, "utf8").includes(`id="${url.hash.slice(1)}"`), `${page} links to ${link}`);
    }
  }
});

test("each program has its page, text and JSON", () => {
  for (const p of data.programs) {
    const s = p.id.replaceAll(".", "-");
    for (const f of [`docs/${s}/index.html`, `docs/${s}.md`, `docs/api/${s}.json`]) assert.ok(existsSync(at(f)), f);
  }
});
