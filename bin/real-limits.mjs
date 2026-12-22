#!/usr/bin/env node
// Real Limits on the command line, and as an MCP server for AI agents. No dependencies, no network.
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { find, row } from "./find.js";

const DATA = JSON.parse(readFileSync(new URL("../data/limits.json", import.meta.url), "utf8"));
const { version: VERSION } = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const { meta, programs, limits } = DATA;
const byId = new Map(limits.map((l) => [l.id, l]));
const rows = limits.map((l) => { const p = programs.find((x) => x.id === l.program); return row([p.id, p.name, ...p.also_called].join(" "), l.title, [l.limit.replaceAll("-", " "), l.search_words, l.setting ?? "", l.unit].join(" "), l.what_happens ?? "", l.max); });

// ---- finding things ---------------------------------------------------------------------------

const say = (n) => n.toLocaleString("en-US");
const plain = (t) => String(t).toLowerCase().replace(/[^a-z0-9.+#-]+/g, " ").trim();
const unit = (l, n) => (["value", "year", "index"].includes(l.unit) ? "" : ` ${n === 1 && l.unit !== "queries" ? l.unit.replace(/ies$/, "y").replace(/s$/, "") : l.unit}`);
const newerFirst = (a, b) => b.localeCompare(a, "en", { numeric: true });

/** "nginx", "Postgres 16" or "node@18" to a program and, when given, a version. */
function program(text) {
  const [, name, version] = plain(text).replace("@", " ").match(/^(.*?)(?:[ @]v?(\d[\w.]*))?$/) ?? [];
  for (const wanted of [plain(text), name]) {
    const p = programs.find((x) => x.id === wanted) ?? programs.find((x) => plain(x.name) === wanted) ?? programs.find((x) => x.also_called.includes(wanted));
    if (p) return { ...p, version: wanted === name ? version : undefined };
  }
  const near = programs.filter((x) => name && (x.id.startsWith(name) || plain(x.name).startsWith(name)));
  if (near.length === 1) return { ...near[0], version };
  const close = (near.length ? near : programs.filter((x) => name && plain(x.name + " " + x.id + " " + x.also_called.join(" ")).includes(name.split(" ")[0]))).slice(0, 8);
  throw new Error(`No program called "${text}".${close.length ? ` Did you mean: ${close.map((x) => x.id).join(", ")}?` : " Use list_programs (or: real-limits programs) to see all of them."}`);
}

/** The result for the version asked for, or the newest one. */
function pick(l, version) {
  const r = version && l.results.find((x) => x.version === version || x.version.startsWith(version + "."));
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
  const value = r.max === null ? `no limit found (tested up to ${say(r.tested_to)}${unit(l)})` : `${l.unit === "seconds" && r.max < 86400 ? "about " : ""}${say(r.max)}${unit(l, r.max)}. Past that: ${r.past_it.what_happens}`;
  return `${l.id} (${l.program_name} ${r.version}): ${l.title}: ${value}`;
}

function full(l, version) {
  const r = pick(l, version);
  const out = [line(l, version), `Counted: ${l.counts}`];
  if (r.past_it?.further_on) out.push(`Far past the limit: ${r.past_it.further_on}`);
  if (l.setting) out.push(`Setting: ${l.setting}`);
  if (l.fix) out.push(`Fix (tested, ${say(l.fix.tested_with)}${unit(l, l.fix.tested_with)} worked):\n${l.fix.code}`);
  if (l.note) out.push(`Note: ${l.note}`);
  if (l.results.length > 1) out.push(`All versions tested: ${l.results.map((x) => `${x.version} (${x.source}): ${x.max === null ? `none up to ${say(x.tested_to)}` : say(x.max)}`).join("; ")}`);
  for (const c of l.elsewhere ?? []) out.push(`${c.who} says ${c.says} (${c.verdict}): ${c.url}`);
  out.push(`Details: ${l.url}`);
  return out.join("\n");
}

const slim = ({ search_words, ...l }) => l;

// ---- the questions it can answer ------------------------------------------------------------------

function search({ query, program: name, silent_only = false, max_results = 8 }) {
  let hits = find(rows, query, limits.length).map((i) => limits[i]);
  if (name) { const p = program(name); hits = hits.filter((l) => l.program === p.id); if (!hits.length) hits = limits.filter((l) => l.program === p.id); }
  if (silent_only) hits = hits.filter((l) => l.silent);
  hits = hits.slice(0, Math.min(Math.max(1, max_results), 50));
  if (!hits.length) return { text: `Nothing found for "${query}". Try the program's name, or one word from the error message.`, data: { limits: [] } };
  return { text: hits.map((l, i) => (i < 3 ? full(l) : line(l))).join("\n\n"), data: { limits: hits.map(slim) } };
}

function list(name) {
  const p = program(name), own = limits.filter((l) => l.program === p.id);
  return { text: `${p.name}. ${p.setup}\n\n${own.map((l) => line(l, p.version)).join("\n")}\n\n${p.url}`, data: { program: p, limits: own.map(slim) } };
}

function check({ id, value, version }) {
  const l = limit(id), r = pick(l, version);
  const n = Number(value);
  if (!Number.isFinite(n)) throw new Error("value must be a number");
  const asked = version && !(r.version === version || r.version.startsWith(version + ".")) ? ` Version ${version} was not tested, so this is about ${r.version}.` : "";
  const fits = r.max === null ? (n <= r.tested_to ? true : null) : n <= r.max;
  const text = (fits === null ? `Unknown: ${l.program_name} ${r.version} worked up to ${say(r.tested_to)}${unit(l)}, and larger was not tested.` : fits ? `Fits: ${say(n)} is within what ${l.program_name} ${r.version} accepts by default (${r.max === null ? `no limit found up to ${say(r.tested_to)}` : say(r.max)}${unit(l)}).` : `Too much: ${say(n)} is over the default of ${l.program_name} ${r.version}, which is ${say(r.max)}${unit(l)}. What happens: ${r.past_it.what_happens}`) + asked;
  return { text: fits === false ? `${text}\n\n${full(l, version)}` : text, data: { fits, value: n, limit: slim(l), version: r.version } };
}

const PATHS = {
  url: ["url-length", "page-url-length"], header: ["header-size", "fetch-request-header-size"], all_headers: ["headers-total"], header_count: ["header-count"],
  body: ["body-size", "json-body-size", "route-handler-body-size"], upload: ["file-size", "upload-file-size", "body-size", "post-body-size"], response_header: ["response-header-size", "fetch-response-header-size"],
  wait: ["app-response-wait", "wait-for-response"], redirects: ["redirects", "page-redirects"],
};

function stack({ programs: names, what, value }) {
  const keys = PATHS[what];
  if (!keys) throw new Error(`"what" must be one of: ${Object.keys(PATHS).join(", ")}`);
  const steps = names.map((name) => {
    const p = program(name);
    const own = keys.map((k) => byId.get(`${p.id}.${k}`)).filter(Boolean).map((l) => ({ l, r: pick(l, p.version) }));
    const best = own.sort((a, b) => (a.r.max ?? Infinity) - (b.r.max ?? Infinity))[0];
    return { name: p.name, ...best };
  });
  const known = steps.filter((s) => s.l && s.r.max !== null).sort((a, b) => a.r.max - b.r.max);
  const lines = steps.map((s) => (s.l ? `- ${line(s.l, s.r.version)}` : `- ${s.name}: not measured for "${what}"`));
  const weakest = known[0];
  let head = weakest ? `First to give up: ${weakest.name} ${weakest.r.version}, at ${say(weakest.r.max)}${unit(weakest.l, weakest.r.max)}.` : "No limit found in any of these.";
  const over = value === undefined ? [] : known.filter((s) => value > s.r.max);
  if (value !== undefined) head = over.length ? `${say(value)} is too much for: ${over.map((s) => `${s.name} (${say(s.r.max)})`).join(", ")}.` : `${say(value)} fits everywhere it was measured.${weakest ? ` The lowest is ${weakest.name} with ${say(weakest.r.max)}${unit(weakest.l, weakest.r.max)}.` : ""}`;
  const fixes = (value === undefined ? known.slice(0, 1) : over).filter((s) => s.l.fix).map((s) => `Tested fix for ${s.name}:\n${s.l.fix.code}`);
  return {
    text: [head, "", ...lines, ...(fixes.length ? ["", ...fixes] : [])].join("\n"),
    data: { what, value: value ?? null, too_much_for: over.map((s) => s.l.id), lowest: weakest ? { id: weakest.l.id, version: weakest.r.version, max: weakest.r.max, unit: weakest.l.unit } : null, steps: steps.map((s) => ({ program: s.name, id: s.l?.id ?? null, version: s.r?.version ?? null, max: s.r?.max ?? null, tested_to: s.r?.tested_to ?? null })) },
  };
}

function everyProgram({ group } = {}) {
  const own = programs.filter((p) => !group || p.group === group);
  const versions = (id) => [...new Set(limits.filter((l) => l.program === id).flatMap((l) => l.results.map((r) => r.version)))].sort(newerFirst);
  const data = own.map((p) => ({ id: p.id, name: p.name, group: p.group, versions: versions(p.id), limits: limits.filter((l) => l.program === p.id).length }));
  return { text: data.map((p) => `${p.id}: ${p.name} ${p.versions.join(", ")} (${p.limits} limits)`).join("\n"), data: { programs: data } };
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
    description: "Follow a request through several programs and find which one gives up first, for example chromium, nginx, node and express for a request body.",
    inputSchema: { type: "object", properties: { programs: { type: "array", items: { type: "string" }, minItems: 1, maxItems: 20, description: "In the order the request passes them, for example [\"chromium\", \"caddy\", \"node 20\", \"express\"]" }, what: { type: "string", enum: Object.keys(PATHS), description: "What grows: url, header (one header, such as a cookie or token), all_headers, header_count, body, upload, response_header, wait (seconds for a slow answer) or redirects" }, value: { type: "number", description: "Optional. The size, count or seconds you need" } }, required: ["programs", "what"], additionalProperties: false } },
  { name: "list_programs", title: "List programs", run: everyProgram,
    description: "All programs that were measured, with the versions tested.",
    inputSchema: { type: "object", properties: { group: { type: "string", enum: GROUPS, description: "Optional. Only this kind of program" } }, additionalProperties: false } },
];
for (const t of TOOLS) t.annotations = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };

const NEW = ["2026-07-28"], OLD = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const ME = { name: "real-limits", title: "Real Limits", version: VERSION, websiteUrl: meta.website };
const HELP = `${meta.about} Look here before you state or choose a size, count or time limit of nginx, Node.js, PostgreSQL, Chrome, PHP and ${meta.programs - 5} other programs. Numbers are defaults for the version named; settings, hosting platforms and other versions can change them.`;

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

function answer(method, params = {}) {
  const asked = params?._meta?.["io.modelcontextprotocol/protocolVersion"];
  const modern = asked !== undefined;
  if (modern && !NEW.includes(asked)) throw new RpcError(-32022, "Unsupported protocol version", { supported: [...NEW, ...OLD], requested: asked });
  const wrap = (result, keep) => (modern ? { resultType: "complete", ...result, ...(keep ? { ttlMs: 3600000, cacheScope: "public" } : {}), _meta: { "io.modelcontextprotocol/serverInfo": ME } } : result);
  switch (method) {
    case "initialize": return { protocolVersion: OLD.includes(params.protocolVersion) ? params.protocolVersion : OLD[0], capabilities: { tools: {} }, serverInfo: ME, instructions: HELP };
    case "server/discover": return wrap({ supportedVersions: [...NEW, ...OLD], capabilities: { tools: {} }, instructions: HELP }, true);
    case "ping": return {};
    case "tools/list": return wrap({ tools: TOOLS.map(({ run, ...t }) => t) }, true);
    case "tools/call": {
      const tool = TOOLS.find((t) => t.name === params.name);
      if (!tool) throw new RpcError(-32602, `Unknown tool: ${params.name}`);
      try {
        const args = params.arguments ?? {}, problem = wrong(tool.inputSchema, args);
        if (problem) throw new Error(problem);
        return wrap({ content: [{ type: "text", text: tool.run(args).text }], isError: false });
      } catch (error) {
        return wrap({ content: [{ type: "text", text: error.message }], isError: true });
      }
    }
    default: throw new RpcError(-32601, `Method not found: ${method}`);
  }
}

function serve() {
  const send = (m) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");
  const one = (m) => {
    if (m === null || typeof m !== "object" || typeof m.method !== "string") { if (m?.id === undefined || m?.method !== undefined || !("result" in m || "error" in m)) send({ id: m?.id ?? null, error: { code: -32600, message: "Invalid request" } }); return; }
    if (m.id === undefined) return; // a notification
    try { send({ id: m.id, result: answer(m.method, m.params) }); }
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
  real-limits programs                    everything that was measured
  real-limits mcp                         run as an MCP server for AI agents

  --json    print JSON
  --silent  only limits that fail without an error

${meta.website}`;

function main(argv) {
  const json = argv.includes("--json"), silent = argv.includes("--silent");
  const args = argv.filter((a) => a !== "--json" && a !== "--silent"), [first, ...rest] = args;
  const show = ({ text, data }, code = 0) => { process.stdout.write((json ? JSON.stringify(data, null, 1) : text) + "\n"); process.exitCode = code; };
  if (first === "mcp") return serve();
  if (first === "--version" || first === "-v") return show({ text: VERSION, data: { version: VERSION } });
  if (!first && silent) { const own = limits.filter((l) => l.silent); return show({ text: own.map((l) => line(l)).join("\n"), data: { limits: own.map(slim) } }); }
  if (!first || first === "help" || first === "--help" || first === "-h") return show({ text: USAGE, data: meta });
  if (first === "programs") return show(everyProgram());
  if (first === "check") { if (rest.length < 2) throw new Error("Use: real-limits check <limit id> <value> [version]"); const r = check({ id: rest[0], value: rest[1].replace(/[,_]/g, ""), version: rest[2] }); return show(r, r.data.fits === null ? 3 : r.data.fits ? 0 : 1); }
  if (first === "stack") {
    const last = rest.at(-1)?.replace(/[,_]/g, ""), value = rest.length > 2 && /^\d+$/.test(last) ? Number(last) : undefined;
    const r = stack({ what: rest[0], programs: value === undefined ? rest.slice(1) : rest.slice(1, -1), value });
    return show(r, r.data.too_much_for.length ? 1 : 0);
  }
  if (args.length === 1 && byId.has(first)) return show({ text: full(byId.get(first)), data: slim(byId.get(first)) });
  if (!silent && args.join(" ").match(/^[\w.+-]+(?:[ @]v?\d[\w.]*)?$/)) { try { return show(list(args.join(" "))); } catch { /* not a program: search */ } }
  const r = search({ query: args.join(" "), silent_only: silent, max_results: 10 });
  show(r, r.data.limits.length ? 0 : 1);
}

try { main(process.argv.slice(2)); } catch (error) { process.stderr.write(error.message + "\n"); process.exitCode = 2; }
process.stdout.on("error", (e) => { if (e.code === "EPIPE") process.exit(0); });
