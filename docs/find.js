// Ranks limits for a question, a program name or a pasted error message.
// Used by the command line tool, the MCP server and the website.

const STOP = new Set("a an the is are was be of in on to for and or not my me i it at by from with what why how when which does do can will this that get getting got after when more than just only our we you your have has i'm im problem issue too many much big large long max maximum default limit limits error errors failed exceeded value size node_modules".split(" "));

const COMMON = new Set(["nginx", "node", "express", "postgresql", "chromium", "python"]);

export const words = (text, stem = true) => String(text).toLowerCase().replace(/(\d)[,_](?=\d{3})/g, "$1").split(/[^a-z0-9.#+_$-]+/).map((w) => w.replace(/^[.\-]+|[.\-]+$/g, "")).map((w) => (stem ? w.replace(/([a-z]{2}[^s\W\d])s$/, "$1") : w)).filter(Boolean);

const PIECES = /[^a-z0-9]+|(?<=[a-z])(?=\d)/;

/** Says if a word of the question is the name of a row's program. "request" is an ordinary word, "requests" is a program, so names count as they were typed. */
function names(question) {
  const typed = new Set(words(question, false).flatMap((w) => [w, ...w.split(PIECES)]));
  return (r, w) => r.typed.some((x) => typed.has(x) && (w === undefined || words(x)[0] === w));
}

/** rows: [{ name, title, rest, after, max }] in words. Returns indexes, best first. */
export function find(rows, question, most = 30) {
  const has = (r, w) => r.set.has(w) || (w.length > 2 && r.list.some((x) => x.startsWith(w)));
  const count = (w) => rows.reduce((sum, r) => sum + has(r, w), 0);
  const dull = (w) => STOP.has(w) || STOP.has(w + "s") || /^(\d{1,2}|\d*\.?\d*[kmg]b)$/.test(w); // "5 MB" says how much, not what
  // "node18", "raw-body" and "java.lang.IllegalStateException" are not words here, but their parts can be.
  const parts = (w) => (dull(w) || count(w) ? [w] : [w, ...w.split(PIECES).filter((x) => x !== w && x.length > 2 && !dull(x) && count(x))]);
  const all = words(question).flatMap(parts), useful = all.filter((w) => !dull(w));
  const ask = [...new Set(useful.length ? useful : all)].slice(0, 40);
  if (!ask.length) return [];
  const long = ask.length > 6, phrase = ask.length > 1 && all.length > 2 ? ` ${words(question).join(" ")} ` : null;
  // A word that is everywhere says little; a rare one says a lot.
  const weight = new Map(ask.map((w) => { const n = count(w); return [w, n ? Math.log(1 + rows.length / n) : 0]; }));
  const isName = names(question);
  // When someone names a program, stay with that program.
  const named = new Set(rows.flatMap((r) => ask.filter((w) => isName(r, w))));
  const rank = (least) => rows.map((r, index) => {
    let score = 0, hits = 0;
    for (const w of ask) {
      const near = (list) => w.length > 2 && list.some((x) => x.startsWith(w));
      // An HTTP status counts most where the program really answers with it.
      const status = /^[45]\d\d$/.test(w) && r.after.includes(w);
      const s = isName(r, w) ? 3 : status ? (r.rest.includes(w) ? 2.6 : 2.5) : r.title.includes(w) ? 2 : r.rest.includes(w) ? 1.7 : near(r.name) ? 1.5 : near(r.title) || near(r.rest) ? 1 : r.after.includes(w) ? 1.2 : w.length > 2 && r.max !== null && (String(r.max) === w || String(r.max + 1) === w) ? 2 : 0;
      if (s) hits++;
      score += s * weight.get(w);
    }
    if (named.size && !r.name.some((w) => named.has(w))) score *= 0.35;
    if (phrase && r.said.includes(phrase)) score *= 1.6; // word for word what this program says
    if (r.typed.some((w) => COMMON.has(w))) score *= 1.05; // when all else is equal, the one that most people run
    return { index, hits, score: score * (hits / ask.length) ** (long ? 0.4 : 1.3) };
  }).filter((r) => r.hits >= least && r.score > 0).sort((a, b) => b.score - a.score || a.index - b.index).slice(0, most).map((r) => r.index);
  const found = rank(Math.min(ask.length, long ? 2 : Math.ceil(ask.length / 2)));
  // Nothing? Then leave out the words that are not in the data at all, such as "OSError".
  const known = ask.filter((w) => weight.get(w)).length;
  if (found.length || !known) return found;
  const fewer = rank(Math.ceil(known / 2));
  return fewer.length || !named.size ? fewer : rank(2);
}

// Things people ask about that no program here decides. Saying so is better than a wrong match.
const HOSTS = { lambda: ["AWS Lambda", "https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html"], vercel: ["Vercel", "https://vercel.com/docs/functions/limitations"], cloudflare: ["Cloudflare", "https://developers.cloudflare.com/workers/platform/limits/"], netlify: ["Netlify"], heroku: ["Heroku"], cloudfront: ["Amazon CloudFront"], "api gateway": ["API Gateway"], "cloud run": ["Google Cloud Run"], "app engine": ["Google App Engine"], azure: ["Azure"], "load balancer": ["Your cloud's load balancer"], elb: ["The AWS load balancer"], alb: ["The AWS load balancer"] };

/** One or two sentences about what this data does not have, or null. Without a program's name next to it, any match would be a wrong one: `only` is true. */
export function missing(question, rows = []) {
  const text = ` ${String(question).toLowerCase().replace(/[^a-z0-9]+/g, " ")} `, out = [];
  const host = Object.keys(HOSTS).find((h) => text.includes(` ${h} `));
  if (host) out.push(`${HOSTS[host][0]} has limits of its own, often lower ones. They are not in this data, so look them up in its documentation${HOSTS[host][1] ? `: ${HOSTS[host][1]}` : "."}`);
  if (/ (open files|open file descriptors|emfile|enfile|ulimit|nofile) /.test(text)) out.push("The number of files a program may have open is not in this data. It is set by whatever starts the program: a shell, systemd or Docker. See it with: ulimit -n");
  return out.length ? { text: out.join("\n"), only: !rows.some((r) => names(question)(r)) } : null;
}

/** One searchable row. */
export function row(name, title, rest, after, max) {
  const r = { name: words(name), typed: words(name, false), title: words(title), rest: words(rest), after: words(after), max };
  r.list = [...r.name, ...r.title, ...r.rest, ...r.after];
  r.set = new Set(r.list);
  r.said = ` ${r.after.join(" ")} `;
  return r;
}
