// Ranks limits for a question, a program name or a pasted error message.
// Used by the command line tool, the MCP server and the website.

const STOP = new Set("a an the is are was be of in on to for and or not my me i it at by from with what why how when which does do can will this that get getting got after when more than just only our we you your have has i'm im problem issue too many much big large long max maximum default limit limits error errors failed exceeded value size".split(" "));

export const words = (text) => String(text).toLowerCase().replace(/(\d)[,_](?=\d{3})/g, "$1").split(/[^a-z0-9.#+_$-]+/).map((w) => w.replace(/^[.\-]+|[.\-]+$/g, "").replace(/([a-z]{2}[^s\W\d])s$/, "$1")).filter(Boolean);

/** rows: [{ name, title, rest, after, max }] in words. Returns indexes, best first. */
export function find(rows, question, most = 30) {
  const all = words(question), useful = all.filter((w) => !STOP.has(w) && !STOP.has(w + "s"));
  const ask = [...new Set(useful.length ? useful : all)].slice(0, 40);
  if (!ask.length) return [];
  const long = ask.length > 6;
  // A word that is everywhere says little; a rare one says a lot.
  const has = (r, w) => r.set.has(w) || (w.length > 2 && r.list.some((x) => x.startsWith(w)));
  const weight = new Map(ask.map((w) => { const n = rows.reduce((sum, r) => sum + has(r, w), 0); return [w, n ? Math.log(1 + rows.length / n) : 0]; }));
  const least = Math.min(ask.length, long ? 2 : Math.ceil(ask.length / 2));
  // When someone names a program, stay with that program.
  const named = new Set(rows.flatMap((r) => ask.filter((w) => r.name.includes(w))));
  return rows.map((r, index) => {
    let score = 0, hits = 0;
    for (const w of ask) {
      const near = (list) => w.length > 2 && list.some((x) => x.startsWith(w));
      const s = r.name.includes(w) ? 3 : r.title.includes(w) ? 2 : r.rest.includes(w) ? 1.7 : near(r.name) ? 1.5 : near(r.title) || near(r.rest) ? 1 : r.after.includes(w) ? 1.2 : r.max !== null && (String(r.max) === w || String(r.max + 1) === w) ? 4 : 0;
      if (s) hits++;
      score += s * weight.get(w);
    }
    if (named.size && !r.name.some((w) => named.has(w))) score *= 0.35;
    return { index, hits, score: score * (hits / ask.length) ** (long ? 0.4 : 1.3) };
  }).filter((r) => r.hits >= least && r.score > 0).sort((a, b) => b.score - a.score || a.index - b.index).slice(0, most).map((r) => r.index);
}

/** One searchable row. */
export function row(name, title, rest, after, max) {
  const r = { name: words(name), title: words(title), rest: words(rest), after: words(after), max };
  r.list = [...r.name, ...r.title, ...r.rest, ...r.after];
  r.set = new Set(r.list);
  return r;
}
