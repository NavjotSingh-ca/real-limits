// Compares a measured number with the published ones and writes a report about it.
// Used by the command line tool, the MCP server and the check that answers reports on GitHub.

export const REPO = "NavjotSingh-ca/real-limits";
const say = (n) => Number(n).toLocaleString("en-US");
const tidy = (t, most) => String(t ?? "").replace(/\r/g, "").trim().slice(0, most);

/** The parts of a report. The same titles are in .github/ISSUE_TEMPLATE/report.yml. */
export const FIELDS = [
  ["limit", "Limit", 100], ["version", "Program version", 60], ["installed", "How it was installed", 120], ["value", "Largest value that worked", 40],
  ["what_happens", "What happened one step further", 500], ["how", "How you measured it", 1500], ["who", "Who measured it", 100],
];

const same = (a, b) => { const p = String(a).trim().replace(/^v/, ""), q = String(b).trim(); return p === q || q.startsWith(p + ".") || p.startsWith(q + "-") || p.startsWith(q + "+"); };

/** What a report means for the published data. */
export function compare(limits, { limit: id, version, value }) {
  const l = limits.find((x) => x.id === String(id ?? "").trim());
  if (!l) return { verdict: "not-listed", text: "This limit is not in the list yet." };
  const none = value === null || /^(none|no limit)/i.test(String(value).trim());
  const n = none ? null : Number(String(value).replace(/[,_ ]/g, ""));
  if (!none && !Number.isFinite(n)) return { verdict: "unclear", limit: l, text: "The value is not a number, so it can't be compared." };
  const tested = l.results.find((r) => same(version, r.version)), r = tested ?? l.results[0];
  // Timers and stack depth differ a little from try to try.
  const loose = l.unit === "seconds" ? 1.5 : r.other_run ? Math.abs(r.other_run - r.max) * 2 : 0;
  const equal = r.max === null ? none || n <= r.tested_to : !none && Math.abs(n - r.max) <= loose;
  const ours = r.max === null ? `no limit found, tested up to ${say(r.tested_to)}` : say(r.max), yours = none ? "no limit found" : say(n);
  if (tested) return equal
    ? { verdict: "matches", limit: l, text: `This matches: for version ${r.version} the published number is ${ours}.` }
    : { verdict: "differs", limit: l, text: `This differs: for version ${r.version} the published number is ${ours}, and here it is ${yours}.` };
  const list = l.results.map((x) => x.version).join(", ");
  return equal
    ? { verdict: "other-version", limit: l, text: `Version ${tidy(version, 60)} was not tested here (${list} were). The number is the same as for ${r.version}: ${ours}.` }
    : { verdict: "other-version-differs", limit: l, text: `Version ${tidy(version, 60)} was not tested here (${list} were). It has ${yours}, and ${r.version} has ${ours}. The limit may have changed between versions.` };
}

/** The report as an issue: title, text, and a link that opens it filled in. */
export function write(report) {
  const parts = FIELDS.map(([key, title, most]) => [key, title, tidy(report[key], most) || "Not given"]);
  const title = `[report] ${tidy(report.limit, 100)} ${tidy(report.version, 60)}: ${tidy(report.value, 40)}`;
  const link = new URL(`https://github.com/${REPO}/issues/new`);
  link.searchParams.set("template", "report.yml");
  link.searchParams.set("title", title);
  for (const [key, , text] of parts) link.searchParams.set(key, text);
  return { title, body: parts.map(([, heading, text]) => `### ${heading}\n\n${text}`).join("\n\n"), url: link.href };
}

/** Reads a report back from the text of an issue. */
export function read(body) {
  const out = {};
  for (const [key, title, most] of FIELDS) {
    const m = String(body ?? "").replace(/\r/g, "").match(new RegExp(`(?:^|\\n)### ${title}\\s*\\n([\\s\\S]*?)(?=\\n### |$)`));
    const text = tidy(m?.[1], most);
    if (text && text !== "Not given" && text !== "_No response_") out[key] = text;
  }
  return out;
}
