#!/usr/bin/env node
// Real Limits on the command line, and as an MCP server for AI agents. No dependencies.
// It answers from the data file next to it. It only opens connections for "measure", to a server on this computer,
// and only sends a report when someone runs "report --send".
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { closest, find, look, missing, row } from "./find.js";
import { measure, PARTS } from "./measure.js";
import { REPO, compare, write } from "./report.js";

const DATA = JSON.parse(readFileSync(new URL("../data/limits.json", import.meta.url), "utf8"));
const { version: VERSION } = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const { meta, programs, limits } = DATA;
const byId = new Map(limits.map((l) => [l.id, l]));
const rows = limits.map((l) => { const p = programs.find((x) => x.id === l.program); return row([p.id, p.name, ...p.also_called].join(" "), l.title, [l.limit.replaceAll("-", " "), l.search_words, l.setting ?? "", l.unit].join(" "), [l.what_happens ?? "", l.results[0]?.past_it?.further_on ?? ""].join(" "), l.max, l.limit); });

// ---- finding things ---------------------------------------------------------------------------

const say = (n) => n.toLocaleString("en-US");
const plain = (t) => String(t).toLowerCase().replace(/[^a-z0-9.+#-]+/g, " ").trim();
const unit = (l, n) => (["value", "year", "index"].includes(l.unit) ? "" : ` ${n === 1 && l.unit !== "queries" ? l.unit.replace(/ies$/, "y").replace(/s$/, "") : l.unit}`);
const newerFirst = (a, b) => b.localeCompare(a, "en", { numeric: true });

/** "bcrypt 72" is about the limit of 72, not about a version 72. */
const ownNumber = (id, v) => limits.some((l) => l.program === id && l.results.some((r) => String(r.max) === v)) && !limits.some((l) => l.program === id && l.results.some((r) => matches(r.version, v)));
/** "nginx", "Postgres 16" or "node@18" to a program and, when given, a version. */
function program(text) {
  const [, name, version] = plain(text).replace("@", " ").replace(/^([a-z]{3,})(\d[\d.]*)$/, "$1 $2").match(/^(.*?)(?:[ @]v?(\d[\w.]*))?$/) ?? [];
  if (/^[45]\d\d$/.test(version ?? "")) return undefined; // "nginx 413" is about an error, not about a version
  for (const wanted of [plain(text), name]) {
    const p = programs.find((x) => x.id === wanted) ?? programs.find((x) => plain(x.name) === wanted) ?? programs.find((x) => x.also_called.includes(wanted));
    if (p) return { ...p, version: wanted === name && !ownNumber(p.id, version) ? version : undefined };
  }
  const near = programs.filter((x) => name && (x.id.startsWith(name) || plain(x.name).startsWith(name)));
  if (near.length === 1) return { ...near[0], version };
  const close = (near.length ? near : programs.filter((x) => name && plain(x.name + " " + x.id + " " + x.also_called.join(" ")).includes(name.split(" ")[0]))).slice(0, 8);
  if (!close.length) close.push(...new Set(closest(name ?? "", programs.flatMap((x) => [x.id, ...x.also_called])).map((x) => programs.find((q) => q.id === x || q.also_called.includes(x)))));
  throw new Error(`No program called "${short(text)}".${close.length ? ` Did you mean: ${close.map((x) => x.id).join(", ")}?` : " Use list_programs (or: real-limits programs) to see all of them."}`);
}

const matches = (tested, asked) => tested === asked || tested.startsWith(asked + ".");

/** The result for the version asked for, or the newest one. */
function pick(l, version) {
  const r = version && l.results.find((x) => matches(x.version, version));
  return r ?? l.results[0];
}

function limit(id, version) {
  const l = byId.get(String(id).trim());
  if (l) return l;
  const close = find(rows, String(id).replace(/[.-]/g, " "), 5).map((i) => limits[i].id);
  throw new Error(`No limit with the id "${id}".${close.length ? ` Close matches: ${close.join(", ")}` : ""}`);
}

// ---- answering in text ---------------------------------------------------------------------------

function line(l, version) {
  const r = pick(l, version);
  const value = r.max === null ? `no limit found (tested up to ${say(r.tested_to)}${unit(l)})` : `${l.unit === "seconds" && r.max === 0 ? "less than 1 second" : `${l.unit === "seconds" && r.max < 86400 ? "about " : ""}${say(r.max)}${unit(l, r.max)}`}. Past that: ${r.past_it.what_happens}${l.warning && r.past_it.kind === "silent" ? " " + l.warning : ""}`;
  return `${l.id} (${l.program_name} ${r.version}): ${l.title}: ${value}`;
}

function full(l, version) {
  const r = pick(l, version);
  const out = [line(l, version), `Counted: ${l.counts}`];
  if (r.past_it?.further_on) out.push(`Far past the limit: ${r.past_it.further_on}`);
  if (l.setting) out.push(`Setting: ${l.setting}`);
  if (l.fix) out.push(`Fix (tested, ${say(l.fix.tested_with)}${unit(l, l.fix.tested_with)} worked):\n${l.fix.code}\nBefore you use it: ${l.fix.care}`);
  if (l.note) out.push(`Note: ${l.note}`);
  if (l.results.length > 1) out.push(`All versions tested: ${l.results.map((x) => `${x.version} (${x.source}): ${x.max === null ? `none up to ${say(x.tested_to)}` : say(x.max)}`).join("; ")}`);
  for (const c of l.elsewhere ?? []) out.push(`${c.who} says ${c.says} (${c.verdict}): ${c.url}`);
  out.push(`Details: ${l.url}`);
  return out.join("\n");
}

let agent = false; // true when an AI agent asks through MCP

const slim = ({ search_words, ...l }) => l;
const ASK = "If you run into a different number in practice, call report_difference. That is how this data gets corrected.";

// ---- the questions it can answer ------------------------------------------------------------------

// A question about whether a cookie or token of some size fits, not only what the limit is.
const COOKIE_FITS = /\b(cookie|token|jwt)s?\b.*(\d{3,}|\d ?kb|through|fits?\b)|(\d{3,}|\d ?kb).*\b(cookie|token|jwt)s?\b/i;

/** "caddy 2.6 header size" is about version 2.6: { caddy: "2.6" } */
function versionsIn(query) {
  const out = {}, text = ` ${String(query).slice(0, 4000).toLowerCase()} `;
  for (const p of programs) for (const name of [p.id, p.name.toLowerCase(), ...p.also_called.filter((x) => program(x).id === p.id)]) {
    const at = text.indexOf(name), before = text[at - 1];
    if (at < 0 || /[\w.-]/.test(before)) continue;
    // "node 18 header count" is about Node 18, "php 25 files" is not about PHP 25.
    const [, v, counted] = text.slice(at + name.length).match(/^(?:[ @/-]| version )?v?(\d{1,3}(?:\.\d+)*)(?!\d)( ?(?:%|[kmg]i?b\b|bytes?|characters?|seconds?|fields?|files?|levels?|columns?|headers?|cookies?|connections?|redirects?|minutes?|days?|x\b))?/) ?? [];
    if (v && !ownNumber(p.id, v) && (!counted || limits.some((l) => l.program === p.id && l.results.some((r) => matches(r.version, v)))) && !/^[45]\d\d$/.test(v) && !p.also_called.includes(name + v)) out[p.id] = v;
  }
  return out;
}

function search({ query, program: name, silent_only = false, max_results = 8 }) {
  const got = look(rows, query, limits.length), p = name === undefined ? null : program(name);
  let hits = got.found.map((i) => limits[i]);
  if (p) {
    if (!hits.some((l) => l.program === p.id)) hits = find(rows, query, limits.length).map((i) => limits[i]);
    hits = hits.filter((l) => l.program === p.id);
    if (!hits.length) return { text: `Nothing about "${short(query)}" was measured for ${p.name}. What was measured:\n\n${list(p.id).text}`, data: { limits: [] } };
  }
  if (silent_only) hits = hits.filter((l) => l.silent);
  hits = hits.slice(0, Math.min(Math.max(1, max_results), 50));
  const size = COOKIE_FITS.test(short(query, 4000)) ? `To see if a cookie or token of a certain size gets through every step, ${agent ? 'use check_stack with "what": "cookie" or "token"' : "use for example: real-limits stack cookie chromium nginx node 4000"}.` : null;
  const versions = p?.version ? { [p.id]: p.version } : versionsIn(query), tried = (l) => l.results.some((r) => matches(r.version, versions[l.program]));
  const old = [...new Set(hits.slice(0, 3).filter((l) => versions[l.program] && !tried(l)).map((l) => `${l.program_name} ${versions[l.program]} was not tested. The numbers below are for ${l.results.map((r) => r.version).join(", ")}.`))];
  const says = p ? null : got.says, data = { ...(says ? { [got.missing ? "not_in_this_data" : "about_this_answer"]: says } : {}), limits: hits.map(slim) };
  if (!hits.length) return { text: says ?? (silent_only && got.found.length ? `No limit for "${short(query)}" fails without an error.` : `Nothing found for "${short(query)}". Try the program's name, or one word from the error message.`), data };
  return { text: [says, ...old, size, ...hits.map((l, i) => (i < 3 ? full(l, versions[l.program]) : line(l, versions[l.program]))), ...(agent ? [ASK] : [])].filter(Boolean).join("\n\n"), data };
}

const short = (t, most = 200) => { const x = String(t).trim(); return x.length > most ? `${x.slice(0, most)}…` : x; };

function list(name) {
  const p = program(name), own = limits.filter((l) => l.program === p.id);
  const tested = [...new Set(own.flatMap((l) => l.results.map((r) => r.version)))].sort(newerFirst), other = p.version && !tested.some((v) => matches(v, p.version)) ? `Version ${p.version} was not tested. These numbers are for ${tested.join(", ")}.\n\n` : "";
  return { text: `${p.name}. ${p.setup}\n\n${other}${own.map((l) => line(l, p.version)).join("\n")}\n\n${p.url}`, data: { program: p, limits: own.map(slim) } };
}

function check({ id, value, version }) {
  const l = limit(id), r = pick(l, version);
  const n = Number(value);
  if (!Number.isFinite(n) || n < 0) throw new Error(`"${value}" is not a number I can check. Write it in full and without a unit, for example 9216 instead of 9 KB. This limit is counted in ${l.unit}.`);
  const asked = version && !matches(r.version, version) ? ` Version ${version} was not tested, so this is about ${r.version}.` : "";
  const fits = r.max === null ? (n <= r.tested_to ? true : null) : n <= r.max;
  const text = (fits === null ? `Unknown: ${l.program_name} ${r.version} worked up to ${say(r.tested_to)}${unit(l)}, and larger was not tested.` : fits ? `Fits: ${say(n)} is within what ${l.program_name} ${r.version} accepts by default (${r.max === null ? `no limit found up to ${say(r.tested_to)}` : say(r.max)}${unit(l)}).` : `Too much: ${say(n)} is over the default of ${l.program_name} ${r.version}, which is ${say(r.max)}${unit(l)}. What happens: ${r.past_it.what_happens}`) + asked;
  return { text: fits === false ? `${text}\n\n${full(l, version)}` : text, data: { fits, value: n, limit: slim(l), version: r.version } };
}

// What to look at in each program. The lowest one counts. A cookie travels twice: in the answer that sets it, and in every request after that.
const PATHS = {
  cookie: ["cookie-size", "header-size", "response-header-size"], token: ["header-size", "fetch-request-header-size"],
  url: ["url-length", "page-url-length"], header: ["header-size", "fetch-request-header-size"], all_headers: ["headers-total"], header_count: ["header-count"],
  body: ["body-size", "json-body-size", "route-handler-body-size"], upload: ["file-size", "upload-file-size", "body-size", "post-body-size"], response_header: ["response-header-size", "fetch-response-header-size"],
  wait: ["app-response-wait", "wait-for-response"], redirects: ["redirects", "page-redirects"],
};

const ROOM = {
  cookie: "Leave about 200 characters of room: the cookie's attributes (Path, HttpOnly and so on) and the other headers of the same answer count too. A cookie split into several gets past the browser, but in nginx the parts still share one buffer. To check that, leave the browser out and give the size of all parts together.",
  token: "Sent as \"Authorization: Bearer ...\", a token has 14 characters less than this. Cookies and other headers can take from the same space.",
};
// These read JSON and forms. Files go through another library, so their limit for a body is worth a mention.
const PARSERS = ["json-body-size", "route-handler-body-size"];

function stack({ programs: names, what, value }) {
  const keys = PATHS[what];
  if (!keys) throw new Error(`"what" must be one of: ${Object.keys(PATHS).join(", ")}`);
  const unknown = [];
  const steps = names.flatMap((name) => {
    let p;
    try { p = program(name); } catch (error) { unknown.push({ name, why: error.message }); return []; }
    const own = keys.map((k) => byId.get(`${p.id}.${k}`)).filter(Boolean).map((l) => ({ l, r: pick(l, p.version) }));
    const best = own.sort((a, b) => (a.r.max ?? Infinity) - (b.r.max ?? Infinity))[0];
    return [{ name: p.name, id: p.id, asked: p.version, ...best }];
  });
  if (!steps.length) throw new Error(unknown[0].why);
  const known = steps.filter((s) => s.l && s.r.max !== null).sort((a, b) => a.r.max - b.r.max);
  const parser = (s) => what === "upload" && PARSERS.map((k) => byId.get(`${s.id}.${k}`)).find((l) => l && l.max !== null);
  const lines = steps.map((s) => (s.l ? `- ${line(s.l, s.r.version)}${value > s.r.max && s.r.past_it?.further_on ? ` Further past it: ${s.r.past_it.further_on}` : ""}${s.asked && !matches(s.r.version, s.asked) ? ` (Version ${s.asked} was not tested.)` : ""}${["wait", "all_headers"].includes(what) && s.l.note ? ` ${s.l.note}` : ""}` : `- ${s.name}: not measured for "${what}"${parser(s) ? `, but its limit for a JSON body is ${say(parser(s).max)} bytes (${parser(s).id}). That one counts if the upload is sent as JSON, for example in base64` : ""}`));
  for (const u of unknown) lines.push(`- ${u.name}: ${missing(u.name)?.text ?? u.why}`);
  const weakest = known[0], blank = [...steps.filter((s) => !s.l).map((s) => s.name), ...unknown.map((u) => u.name)];
  let head = weakest ? `First to give up: ${weakest.name} ${weakest.r.version}, at ${say(weakest.r.max)}${unit(weakest.l, weakest.r.max)}.` : "No limit found in any of these.";
  const over = value === undefined ? [] : known.filter((s) => value > s.r.max);
  if (value !== undefined) head = over.length ? `${say(value)} is too much for: ${over.map((s) => `${s.name} (${say(s.r.max)})`).join(", ")}.` : `${say(value)} fits everywhere it was measured.${weakest ? ` The lowest is ${weakest.name} with ${say(weakest.r.max)}${unit(weakest.l, weakest.r.max)}.` : ""}`;
  if (blank.length) head += ` Not known for: ${blank.join(", ")}.`;
  if (ROOM[what]) lines.push("", ROOM[what]);
  const fixes = (value === undefined ? known.slice(0, 1) : over).filter((s) => s.l.fix).map((s) => `Tested fix for ${s.name}:\n${s.l.fix.code}\nBefore you use it: ${s.l.fix.care}`);
  return {
    text: [head, "", ...lines, ...(fixes.length ? ["", ...fixes] : [])].join("\n"),
    data: { what, value: value ?? null, too_much_for: over.map((s) => s.l.id), lowest: weakest ? { id: weakest.l.id, version: weakest.r.version, max: weakest.r.max, unit: weakest.l.unit } : null, steps: steps.map((s) => ({ program: s.name, id: s.l?.id ?? null, version: s.r?.version ?? null, max: s.r?.max ?? null, tested_to: s.r?.tested_to ?? null })), not_in_this_data: unknown.map((u) => u.name) },
  };
}

function everyProgram({ group } = {}) {
  const own = programs.filter((p) => !group || p.group === group);
  const versions = (id) => [...new Set(limits.filter((l) => l.program === id).flatMap((l) => l.results.map((r) => r.version)))].sort(newerFirst);
  const data = own.map((p) => ({ id: p.id, name: p.name, group: p.group, versions: versions(p.id), limits: limits.filter((l) => l.program === p.id).length }));
  return { text: data.map((p) => `${p.id}: ${p.name} ${p.versions.join(", ")} (${p.limits} limits)`).join("\n"), data: { programs: data } };
}

// ---- different numbers: measuring and reporting -------------------------------------------------------

const SECRETS = "Leave out passwords, keys, names and private addresses.";

function report(given) {
  const c = compare(limits, given), r = write(given);
  if (c.verdict === "matches") return { text: `${c.text} There is nothing to report.`, data: { ...c, limit: c.limit.id } };
  return {
    text: [c.text, "", "Nothing has been sent. The report is ready, and it will be public on GitHub. Show it to the person you work for and ask if you may send it.", "", `To send it, they can open this link and press the green button:\n${r.url}`, "", `Or, if the GitHub command line tool is signed in and they said yes, run "npx -y github:${REPO} report --send" with the same details.`, "", "The report:", "", r.body].join("\n"),
    data: { verdict: c.verdict, limit: c.limit?.id ?? null, sent: false, title: r.title, body: r.body, url: r.url },
  };
}

async function measureServer({ address, program: name, only }, how = {}) {
  const parts = only ?? PARTS, bad = parts.find((p) => !PARTS.includes(p));
  if (bad) throw new Error(`"${bad}" can't be measured this way. Choose from: ${PARTS.join(", ")}`);
  const m = await measure(address, { ...how, only: parts });
  const p = name ? program(name) : m.program ? program(m.program) : null, version = p?.version ?? (name ? undefined : m.version);
  const rows = parts.map((part) => {
    const r = m.results[part], l = p && byId.get(`${p.id}.${part}`), title = (l ?? limits.find((x) => x.limit === part)).title;
    if (r.skipped || r.failed) return { part, title, text: r.skipped ? `skipped: ${r.skipped}` : `could not start: ${r.failed}` };
    const unit = { "url-length": "characters", "header-size": "characters", "headers-total": "bytes", "header-count": "headers", "body-size": "bytes" }[part];
    const mine = r.max === null ? `nothing failed up to ${say(r.tested_to)} ${unit}` : `${say(r.max)} ${unit}${r.moves ? " (the edge moves)" : ""}. Past that: ${r.what_happens}`;
    if (!l) return { part, title, ...r, text: mine };
    const ours = pick(l, version), limited = r.max === null && ours.max !== null && ours.max > r.tested_to;
    const top = ours.max_when_sent_in_one_go ?? Math.max(ours.max, ours.other_run ?? 0);
    if (ours.past_it?.kind === "silent" && r.max !== ours.max) return { part, title, id: l.id, ...r, published: ours.max, published_version: ours.version, equal: null, text: `${mine}\n    published for ${ours.version}: ${say(ours.max)}. Past that it fails without an error, which can't be seen from outside.` };
    const equal = r.max === ours.max || limited || (r.max !== null && ours.max !== null && r.max >= ours.max && r.max <= top);
    return { part, title, id: l.id, ...r, published: ours.max, published_version: ours.version, equal, text: `${mine}\n    published for ${ours.version}: ${ours.max === null ? `no limit found up to ${say(ours.tested_to)}` : say(ours.max)}${equal ? " (the same)" : " (different)"}` };
  });
  const off = rows.filter((r) => r.equal === false);
  const text = [`${m.address}${p ? `: ${p.name}${version ? ` ${version}` : ""}` : ": the server does not say what it is"}`, "", ...rows.map((r) => `  ${r.title}: ${r.text}`)];
  if (off.length) text.push("", "Different numbers usually mean a changed setting, or something else in front of the app such as a proxy or framework.", `If this is a default setup, please report it: report_difference, or on the command line for example:`, `  npx -y github:${REPO} report ${off[0].id} ${off[0].max ?? "none"} --version ${version ?? "<version>"} --installed "<how>"`);
  if (!p) text.push("", "To compare, say what it is, for example: --as \"nginx 1.24\"");
  return { text: text.join("\n"), data: { address: m.address, program: p?.id ?? null, version: version ?? null, results: rows.map(({ text, ...r }) => r) } };
}

// ---- MCP server --------------------------------------------------------------------------------------

const GROUPS = [...new Set(programs.map((p) => p.group))];
const text = (description) => ({ type: "string", description });
const TOOLS = [
  { name: "search_limits", title: "Search software limits", run: search,
    description: `Search ${meta.limits} measured default limits of ${meta.programs} programs (web servers, app servers, frameworks, browsers, databases, message brokers, languages, HTTP clients, Linux). Use it when something fails near a size, count or time limit, when data is cut off or missing, or before choosing a maximum. Accepts plain words or a pasted error message. Each result has the exact number, what happens one step past it, and often a tested fix.`,
    inputSchema: { type: "object", properties: { query: text("Words or an error message, for example \"nginx header too large\" or \"payload too large 413 express\""), program: text("Optional. Only this program, for example \"nginx\" or \"postgres\""), silent_only: { type: "boolean", description: "Only limits that fail without an error" }, max_results: { type: "integer", minimum: 1, maximum: 50, default: 8 } }, required: ["query"], additionalProperties: false } },
  { name: "list_program_limits", title: "List all limits of one program", run: ({ program: p }) => list(p),
    description: "Every measured default limit of one program. Add a version to get the numbers for it, for example \"node 18\".",
    inputSchema: { type: "object", properties: { program: text("Program name, optionally with a version: \"nginx\", \"postgres 16\", \"node 18\"") }, required: ["program"], additionalProperties: false } },
  { name: "check_value", title: "Check a value against a limit", run: check,
    description: "Does this value fit within a program's default limit? Says what happens and how to raise the limit if it does not.",
    inputSchema: { type: "object", properties: { id: text("Limit id from search_limits, for example \"nginx.header-size\""), value: { type: "number", description: "The value you plan to use, in the limit's unit" }, version: text("Optional version, for example \"16\"") }, required: ["id", "value"], additionalProperties: false } },
  { name: "check_stack", title: "Find what breaks first in a stack", run: stack,
    description: "Follow a request through several programs and find which one gives up first, for example chromium, nginx, node and express for a request body. Also answers whether a cookie or login token of N characters gets through.",
    inputSchema: { type: "object", properties: { programs: { type: "array", items: { type: "string" }, minItems: 1, maxItems: 20, description: "In the order the request passes them, for example [\"chromium\", \"caddy\", \"node 20\", \"express\"]" }, what: { type: "string", enum: Object.keys(PATHS), description: "What grows: url, cookie (from the login answer to the next request), token (in the Authorization header), header (any one header), all_headers, header_count, body, upload, response_header, wait (seconds for a slow answer) or redirects" }, value: { type: "number", description: "Optional. The size, count or seconds you need" } }, required: ["programs", "what"], additionalProperties: false } },
  { name: "list_programs", title: "List programs", run: everyProgram,
    description: "All programs that were measured, with the versions tested.",
    inputSchema: { type: "object", properties: { group: { type: "string", enum: GROUPS, description: "Optional. Only this kind of program" } }, additionalProperties: false } },
  { name: "report_difference", title: "Report a number that does not match", run: report,
    description: `Use this whenever you ran something and saw a different limit from the published one, or measured a version, program or limit that is not listed. It compares your number and writes a report for the project. It sends nothing: show the report to the person you work for and let them decide. ${SECRETS}`,
    inputSchema: { type: "object", properties: { limit: text("Limit id, for example \"nginx.header-size\". For something new, make one up in the same form"), version: text("Exact version you ran, for example \"1.28.0\""), value: text("The largest value that worked, or \"none\" if nothing failed"), what_happens: text("What happened one step further, for example \"HTTP 400\""), installed: text("How it was installed, for example \"Docker image nginx:1.28\""), how: text(`The command or code that shows it. ${SECRETS}`), who: text("Your name or model, for example \"Claude\"") }, required: ["limit", "version", "value"], additionalProperties: false } },
  { name: "measure_server", title: "Measure a server on this computer", run: measureServer, live: true,
    description: "Find the real limits of a web server that runs on this computer (localhost only) and compare them with the published ones. Use it to check a setting, or to see what a whole local setup accepts. It sends many requests with long addresses, large headers and bodies up to 64 MB, so ask before you use it on anything but a development server.",
    inputSchema: { type: "object", properties: { address: text("For example \"http://localhost:3000\", or with a path that accepts POST to measure bodies"), program: text("Optional. What it is, for example \"nginx 1.24\". Otherwise the server's own answer is used"), only: { type: "array", items: { type: "string" }, minItems: 1, maxItems: 5, description: `Optional. Some of: ${PARTS.join(", ")}` } }, required: ["address"], additionalProperties: false } },
];
for (const { live, ...t } of TOOLS) Object.assign(TOOLS.find((x) => x.name === t.name), { annotations: { readOnlyHint: !live, destructiveHint: false, idempotentHint: true, openWorldHint: false } });

const NEW = ["2026-07-28"], OLD = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const ME = { name: "real-limits", title: "Real Limits", version: VERSION, websiteUrl: meta.website };
const HELP = `${meta.about} Look here before you state or choose a size, count or time limit of nginx, Node.js, PostgreSQL, Chrome, PHP and ${meta.programs - 5} other programs. Numbers are defaults for the version named; settings, hosting platforms and other versions can change them. ${ASK}`;

class RpcError extends Error { constructor(code, message, data) { super(message); this.code = code; this.data = data; } }

function wrong(schema, args) {
  for (const k of schema.required ?? []) if (args[k] === undefined) return `"${k}" is missing`;
  for (const [k, v] of Object.entries(args)) {
    const s = schema.properties[k];
    if (!s) return `"${k}" is not something this tool takes. It takes: ${Object.keys(schema.properties).join(", ")}`;
    const ok = { string: typeof v === "string", number: typeof v === "number", integer: Number.isInteger(v), boolean: typeof v === "boolean", array: Array.isArray(v) && v.length > 0 && v.every((x) => typeof x === "string") }[s.type];
    if (!ok) return `"${k}" must be ${s.type === "array" ? "a list of text" : `of type ${s.type}`}`;
    if (s.enum && !s.enum.includes(v)) return `"${k}" must be one of: ${s.enum.join(", ")}`;
  }
}

async function answer(method, params = {}) {
  const asked = params?._meta?.["io.modelcontextprotocol/protocolVersion"];
  const modern = asked !== undefined;
  if (modern && !NEW.includes(asked)) throw new RpcError(-32022, "Unsupported protocol version", { supported: [...NEW, ...OLD], requested: asked });
  const wrap = (result, keep) => (modern ? { resultType: "complete", ...result, ...(keep ? { ttlMs: 3600000, cacheScope: "public" } : {}), _meta: { "io.modelcontextprotocol/serverInfo": ME } } : result);
  switch (method) {
    case "initialize": return { protocolVersion: OLD.includes(params.protocolVersion) ? params.protocolVersion : OLD[0], capabilities: { tools: {} }, serverInfo: ME, instructions: HELP };
    case "server/discover": return wrap({ supportedVersions: [...NEW, ...OLD], capabilities: { tools: {} }, instructions: HELP }, true);
    case "ping": return {};
    case "tools/list": return wrap({ tools: TOOLS.map(({ run, live, ...t }) => t) }, true);
    case "tools/call": {
      const tool = TOOLS.find((t) => t.name === params.name);
      if (!tool) throw new RpcError(-32602, `Unknown tool: ${params.name}`);
      try {
        const args = params.arguments ?? {}, problem = wrong(tool.inputSchema, args);
        if (problem) throw new Error(problem);
        return wrap({ content: [{ type: "text", text: (await tool.run(args)).text }], isError: false });
      } catch (error) {
        return wrap({ content: [{ type: "text", text: error.message }], isError: true });
      }
    }
    default: throw new RpcError(-32601, `Method not found: ${method}`);
  }
}

function serve() {
  const send = (m) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");
  const one = async (m) => {
    if (m === null || typeof m !== "object" || typeof m.method !== "string") { if (m?.id === undefined || m?.method !== undefined || !("result" in m || "error" in m)) send({ id: m?.id ?? null, error: { code: -32600, message: "Invalid request" } }); return; }
    if (m.id === undefined) return; // a notification
    try { send({ id: m.id, result: await answer(m.method, m.params ?? {}) }); }
    catch (error) { send({ id: m.id, error: { code: error.code ?? -32603, message: error.message, ...(error.data ? { data: error.data } : {}) } }); }
  };
  createInterface({ input: process.stdin }).on("line", (raw) => {
    if (!raw.trim()) return;
    let m;
    try { m = JSON.parse(raw); } catch { send({ id: null, error: { code: -32700, message: "Parse error" } }); return; }
    if (Array.isArray(m)) m.forEach(one); else one(m);
  });
}

// ---- command line ----------------------------------------------------------------------------------------

const USAGE = `Real Limits ${VERSION}: ${meta.limits} default limits of ${meta.programs} programs, measured ${meta.measured_on}.

  real-limits nginx                       all limits of one program
  real-limits postgres 16                 the same, for one version
  real-limits cookie too large            search, or paste an error message
  real-limits nginx.header-size           one limit in detail
  real-limits check nginx.header-size 9000
                                          does it fit? exit code 0 yes, 1 no, 3 unknown
  real-limits stack header chromium caddy node
                                          which one gives up first? (${Object.keys(PATHS).join(", ")})
  real-limits stack cookie chromium nginx node 4000
                                          does a cookie of 4,000 characters get through?
  real-limits programs                    everything that was measured
  real-limits measure http://localhost:3000
                                          find the limits of your own server, and compare
  real-limits report nginx.header-size 16000 --version 1.40
                                          write a report about a different number
  real-limits mcp                         run as an MCP server for AI agents

  --json    print JSON
  --silent  only limits that fail without an error

${meta.website}`;

/** Splits "--name value" and "--name" from the plain words. */
function options(argv, withValue, plain) {
  const found = {}, words = [];
  for (let i = 0; i < argv.length; i++) {
    const name = argv[i].match(/^--([\w-]+)$/)?.[1];
    if (withValue.includes(name)) { if (argv[i + 1] === undefined) throw new Error(`--${name} needs a value`); found[name] = argv[++i]; }
    else if (plain.includes(name)) found[name] = true;
    else if (name) throw new Error(`There is no option --${name}`);
    else words.push(argv[i]);
  }
  return [found, words];
}

function sendReport(o, [id, value]) {
  const given = { limit: id, value, version: o.version, installed: o.installed, what_happens: o.after, how: o.how, who: o.who };
  if (!id || value === undefined || !o.version) throw new Error(`Use: real-limits report <limit id> <largest value that worked, or none> --version <version> [--installed "Docker image nginx:1.28"] [--after "HTTP 400"] [--how "the command that shows it"] [--who <name>] [--send]`);
  const r = report(given);
  if (!o.send || r.data.verdict === "matches") return r;
  try {
    const at = execFileSync("gh", ["issue", "create", "-R", REPO, "--title", r.data.title, "--body", r.data.body], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
    return { text: `Sent. Thank you! ${at}`, data: { ...r.data, sent: true, issue: at } };
  } catch (error) {
    throw new Error(`Could not send it: ${error.code === "ENOENT" ? "the GitHub command line tool (gh) is not installed" : String(error.stderr ?? error.message).trim()}\nOpen this link instead and press the green button:\n${r.data.url}`);
  }
}

async function main(argv) {
  const json = argv.includes("--json"), silent = argv.includes("--silent");
  const args = argv.filter((a) => a !== "--json" && a !== "--silent"), [first, ...rest] = args;
  const show = ({ text, data }, code = 0) => { process.stdout.write((json ? JSON.stringify(data, null, 1) : text) + "\n"); process.exitCode = code; };
  if (first === "mcp") { agent = true; return serve(); }
  if (first === "--version" || first === "-v") return show({ text: VERSION, data: { version: VERSION } });
  if (!first && silent) { const own = limits.filter((l) => l.silent); return show({ text: own.map((l) => line(l)).join("\n"), data: { limits: own.map(slim) } }); }
  if (!first || first === "help" || first === "--help" || first === "-h") return show({ text: USAGE, data: meta });
  if (first === "programs") return show(everyProgram());
  if (first === "check") { if (rest.length < 2) throw new Error("Use: real-limits check <limit id> <value> [version]"); const r = check({ id: rest[0], value: rest[1].replace(/[,_]/g, ""), version: rest[2] }); return show(r, r.data.fits === null ? 3 : r.data.fits ? 0 : 1); }
  if (first === "report") return show(sendReport(...options(rest, ["version", "installed", "after", "how", "who"], ["send"])));
  if (first === "measure") {
    const [o, [address]] = options(rest, ["as", "only", "most-body"], ["i-own-it"]);
    if (!address) throw new Error("Use: real-limits measure http://localhost:3000 [--as \"nginx 1.24\"] [--only header-size,body-size] [--most-body 1000000000] [--i-own-it]");
    const r = await measureServer({ address, program: o.as, only: o.only?.split(",") }, { anywhere: !!o["i-own-it"], most_body: Number(o["most-body"] ?? 64 << 20), tell: (part) => process.stderr.isTTY && process.stderr.write(`measuring ${part}...\n`) });
    return show(r, r.data.results.some((x) => x.equal === false) ? 1 : 0);
  }
  if (first === "stack") {
    if (rest.length < 2) throw new Error(`Use: real-limits stack <${Object.keys(PATHS).join("|")}> <program> <program> ... [value]`);
    const last = rest.at(-1).replace(/[,_]/g, ""), value = rest.length > 2 && /^\d+$/.test(last) ? Number(last) : undefined;
    if (/^\d[\d.]* ?[kmg]i?b?$/i.test(last)) throw new Error(`Write "${last}" in full and without a unit, for example 9216 instead of 9 KB.`);
    // "node 18 9000": a number right after a name is its version.
    const names = (value === undefined ? rest.slice(1) : rest.slice(1, -1)).reduce((all, w) => (/^v?\d[\d.]*$/.test(w) && all.length ? [...all.slice(0, -1), `${all.at(-1)} ${w}`] : [...all, w]), []);
    const r = stack({ what: rest[0], programs: names, value });
    return show(r, r.data.too_much_for.length ? 1 : 0);
  }
  if (args.length === 1 && byId.has(first)) return show({ text: full(byId.get(first)), data: slim(byId.get(first)) });
  if (!silent && args.join(" ").match(/^[\w.+-]+(?:[ @]v?\d[\w.]*)?$/)) { try { return show(list(args.join(" "))); } catch { /* not a program: search */ } }
  const r = search({ query: args.join(" "), silent_only: silent, max_results: 10 });
  show(r, r.data.limits.length || r.data.not_in_this_data ? 0 : 1);
}

main(process.argv.slice(2)).catch((error) => { process.stderr.write(error.message + "\n"); process.exitCode = 2; });
process.stdout.on("error", (e) => { if (e.code === "EPIPE") process.exit(0); });
