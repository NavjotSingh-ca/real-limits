// Answers a report: compares it with the published data, counts who else saw the same, and sets a label.
// The text of an issue can be written by anyone. It is only read here, never run, and only checked values are repeated.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { compare, read } from "../bin/report.js";

const LABEL = { matches: "report: matches", differs: "report: differs", "other-version": "report: other version", "other-version-differs": "report: other version", "not-listed": "report: not listed", unclear: "report: unclear" };
const NEXT = {
  matches: "Nothing to change. Thank you for checking.",
  differs: "This one needs a new measurement. If something was changed in the settings, or there is a proxy or framework in front, please say so here.",
  "other-version": "Good to know that it still holds. The version will be added when it is measured here.",
  "other-version-differs": "This version should be measured and added.",
  "not-listed": "It can be added once there is a test for it.",
  unclear: "Please put only a number in \"Largest value that worked\", or the word none.",
};
const MARK = "<!-- answer to a report -->";

/** The answer to one report. others: how many other open reports give the same limit, version and value. */
export function answer(limits, body, others = 0) {
  const given = read(body), c = compare(limits, given), known = c.limit;
  // Only what looks like a version is repeated: "1.28.0", not a name, a link or a sentence.
  const fine = /^v?\d[\w.+~-]{0,39}$/.test(given.version ?? "") && !/\.[a-z]{2,}$/i.test(given.version);
  const text = compare(limits, { ...given, version: fine ? given.version : "of the report" }).text;
  return {
    label: LABEL[c.verdict],
    text: [MARK, `**${known ? `${known.program_name}: ${known.title}` : "Not in the list"}**`, "", text, ...(others ? ["", `${others} other open ${others === 1 ? "report gives" : "reports give"} the same number.`] : []), "", NEXT[c.verdict], ...(known ? ["", `[See the published number](${known.url})`] : []), "", "<sub>This answer was written automatically. A report never changes the published data by itself.</sub>"].join("\n"),
  };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { issue, repository } = JSON.parse(readFileSync(process.env.GITHUB_EVENT_PATH, "utf8"));
  const { limits } = JSON.parse(readFileSync(new URL("../data/limits.json", import.meta.url), "utf8"));
  const api = async (path, options = {}) => {
    const r = await fetch(`https://api.github.com/repos/${repository.full_name}${path}`, { ...options, headers: { Authorization: `Bearer ${process.env.GH_TOKEN}`, Accept: "application/vnd.github+json", "Content-Type": "application/json" } });
    if (!r.ok && !options.optional) throw new Error(`${options.method ?? "GET"} ${path}: ${r.status} ${await r.text()}`);
    return r.status === 204 || !r.ok ? null : r.json();
  };
  const mine = read(issue.body), key = (r) => [r.limit, r.version, String(r.value ?? "").replace(/[,_ ]/g, "")].join("|").toLowerCase();
  const open = await api("/issues?state=open&per_page=100");
  const others = new Set(open.filter((i) => i.number !== issue.number && i.user.id !== issue.user.id && i.title.startsWith("[report]") && key(read(i.body)) === key(mine)).map((i) => i.user.id)).size;
  const { label, text } = answer(limits, issue.body, others);
  const before = (await api(`/issues/${issue.number}/comments?per_page=100`)).find((c) => c.user.type === "Bot" && c.body.startsWith(MARK));
  await (before ? api(`/issues/comments/${before.id}`, { method: "PATCH", body: JSON.stringify({ body: text }) }) : api(`/issues/${issue.number}/comments`, { method: "POST", body: JSON.stringify({ body: text }) }));
  for (const old of issue.labels.map((l) => l.name).filter((n) => n.startsWith("report: ") && n !== label)) await api(`/issues/${issue.number}/labels/${encodeURIComponent(old)}`, { method: "DELETE", optional: true });
  await api(`/issues/${issue.number}/labels`, { method: "POST", body: JSON.stringify({ labels: [label] }) });
  console.log(label);
}
