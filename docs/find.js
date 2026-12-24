// Ranks limits for a question, a program name or a pasted error message, and says so when the answer is not in the data.
// Used by the command line tool, the MCP server and the website.

const STOP = new Set("a an the is are was be of in on to for and or not my me i it at by from with what why how when which does do can will this that get getting got after when more than just only our we you your have has i'm im problem issue too many much big large long max maximum default limit limits error errors failed exceeded value size length node_modules http https www com".split(" "));

// Ordinary words. That one of these is not in the data says nothing about the question.
const PLAIN = new Set(`about above across again against all allow allowed almost already also always another any anything app appears application apply around as away back bad because become been before behind being below best better between both break broke broken but button call called cannot cant change check clear come configure correct could crash crashes create cut data
 day delete did didnt different disappear disappeared done dont down during each early else end enough even ever every exact exactly example expected fail fails far fast few find fine first fix fixed found full gave give goes gone good had half handle happen happens hard hello help here high hit hour i idea if increase inside instead into its itself keep keeps kind know last later least leave left less let like little load local logged look lost lot low made make makes maybe mean means minute missing more most move much must near need never new next no nothing now off often ok old once one open
 or other others out over own page part people place please possible production project put raise random read reading reads real really reason related response return returned returns right run running said same save say says second see seem seems seen send sending sends server service setting settings several shall should show shows silent silently since small so some someone something sometimes soon start started still stop stops store stored such suddenly support sure system take takes tell test than thank thanks their them then there these they thing things think those though through throws time times together tried truncated try trying turn two type under until up upload uploading us use used user users uses using usually version very via want wanted wants way well were where whether while who whole whose without wont work working works would write writing wrong yes yet yesterday zero`.split(/\s+/));

// Words that only say how something is counted.
const MEASURE = new Set("length number count byte character char amount total exceed cap restriction version per kb mb gb rangeerror typeerror valueerror runtimeerror exception invalid domexception comparison".split(" "));

const COMMON = new Set(["nginx", "node", "express", "postgresql", "chromium", "python"]);

export const words = (text, stem = true) => String(text).toLowerCase().replaceAll("\u00df", "ss").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/(\d)[,_](?=\d{3})/g, "$1").split(/[^a-z0-9.#+_$-]+/).map((w) => w.replace(/^[.\-]+|[.\-]+$/g, "")).map((w) => (stem ? w.replace(/([a-z]+[^\Wsiu\d])s$/, "$1") : w)).filter(Boolean);

const PIECES = /[^a-z0-9]+|(?<=[a-z])(?=\d)/;

/** The part of a pasted text that counts: not a whole log, and not what nginx adds about the request. */
const start = (question) => String(question ?? "").slice(0, 4000).replace(/, client: [^]*?(?=\n|$)/g, " ").replace(/^\s*(-?(ba|z|da)?sh|error): /i, "").replace(/\bnet::(?=ERR_)/g, "");

/** Says if a word of the question is the name of a row's program. "request" is an ordinary word, "requests" is a program, so names count as they were typed. */
function names(question) {
  const typed = new Set(words(question, false).flatMap((w) => [w, ...w.split(PIECES)]));
  return (r, w) => r.typed.some((x) => typed.has(x) && (w === undefined || words(x)[0] === w));
}

const has = (r, w) => r.set.has(w) || (w.length > 2 && r.list.some((x) => x.startsWith(w)));
const counter = (rows) => { const known = new Map(); return (w) => known.get(w) ?? (known.set(w, rows.reduce((sum, r) => sum + has(r, w), 0)), known.get(w)); };
const dull = (w) => STOP.has(w) || STOP.has(w + "s") || /^([a-z]|\d{1,2}|\d*\.?\d*[kmg]b)$/.test(w); // "5 MB" says how much, not what

/** The words of a question that say something: { all, ask } */
function split(question, count) {
  // "node18", "raw-body" and "java.lang.IllegalStateException" are not words here, but their parts can be.
  const parts = (w) => (dull(w) || count(w) ? [w] : [w, ...w.split(PIECES).flatMap((x) => words(x)).filter((x) => x !== w && x.length > 2 && !dull(x) && count(x))]);
  const all = words(question).slice(0, 400).flatMap(parts), useful = all.filter((w) => !dull(w));
  return { all, ask: [...new Set(useful.length ? useful : all)].slice(0, 40) };
}

// Names that are ordinary words most of the time. They count, but they do not leave other programs out.
const SOFT = new Set(["fetch", "browser", "mail", "email", "password", "certificate", "kernel", "shell"]);

/** rows: [{ name, title, rest, after, max }] in words. Returns indexes, best first. */
export function find(rows, asked, most = 30, count = counter(rows)) {
  const question = start(asked), { all, ask } = split(question, count);
  if (!ask.length) return [];
  const plain = words(question).slice(0, 60), plainText = ` ${plain.join(" ")} `, long = ask.length > 6, status = /^\W*(http\S* |error:? )*[45]\d\d\b/i.test(question), phrase = plain.length > 2 ? ` ${plain.join(" ")} ` : null;
  const runs = (n) => [...new Set(plain.slice(n - 1).map((_, i) => plain.slice(i, i + n)).filter((r) => n > 2 || r.some((w) => !dull(w))).map((r) => ` ${r.join(" ")} `))];
  const two = runs(2), three = runs(3);
  // A word that is everywhere says little; a rare one says a lot, unless it is an ordinary word.
  const weight = new Map(ask.map((w) => { const n = count(w); return [w, n ? Math.log(1 + rows.length / n) * (PLAIN.has(w) ? 0.5 : 1) : 0]; }));
  const isName = names(question);
  // When someone names a program, stay with that program.
  const named = new Set(rows.flatMap((r) => ask.filter((w) => !SOFT.has(w) && isName(r, w))));
  const rank = (least) => rows.map((r, index) => {
    let score = 0, hits = 0;
    for (const w of ask) {
      const near = (list) => w.length > 2 && list.some((x) => x.startsWith(w));
      // An HTTP status counts most where the program really answers with it.
      const answers = /^[45]\d\d$/.test(w) && r.after.includes(w);
      const s = isName(r, w) ? (SOFT.has(w) ? 2 : 3) : answers ? (r.rest.includes(w) ? 2.6 : 2.5) : r.title[0] === w ? 2.1 : r.title.includes(w) ? 2 : r.rest.includes(w) ? 1.7 : near(r.name) ? 1.5 : near(r.title) || near(r.rest) ? 1 : r.after.includes(w) ? 1.2 : w.length > 2 && r.max !== null && (String(r.max) === w || String(r.max + 1) === w) ? 2 : 0;
      if (s) hits++;
      score += s * weight.get(w);
    }
    if (hits < least || !score) return null;
    if (named.size && !r.name.some((w) => named.has(w))) score *= 0.35;
    // Words that stand together in the question and here too, as in a pasted message.
    const together = (list) => list.reduce((n, x) => n + r.text.includes(x), 0);
    score *= (phrase && !status && r.said.includes(phrase) ? 1.55 : phrase && r.text.includes(phrase) ? 1.5 : 1) * (1 + 0.08 * Math.min(6, together(two)) + 0.2 * Math.min(8, together(three)));
    if (r.key && plainText.includes(r.key)) score *= 1.25; // "cookie size" is about the largest cookie, not about how many there may be
    if (isName(r, r.name[0])) score *= 1.3; // "node" is Node.js first, and only then its libraries
    if (r.typed.some((w) => COMMON.has(w))) score *= status ? 1.25 : 1.1; // when all else is equal, the one that most people run
    return { index, score: score * (hits / ask.length) ** (long ? 0.4 : 1.3) };
  }).filter(Boolean).sort((a, b) => b.score - a.score || a.index - b.index).slice(0, most).map((r) => r.index);
  const found = rank(Math.min(ask.length, long ? 2 : Math.ceil(ask.length / 2)));
  // Nothing? Then leave out the words that are not in the data at all, such as "OSError".
  const known = ask.filter((w) => weight.get(w)).length;
  if (found.length || !known) return found;
  const fewer = rank(Math.ceil(known / 2));
  return fewer.length || !named.size ? fewer : rank(2);
}

/** How many keys were hit wrong: 1 for "ngnix", "lenght" and "conection", more than 2 for another word. */
function apart(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 9;
  let before = [], row = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const next = [i];
    for (let j = 1; j <= b.length; j++) {
      next[j] = Math.min(row[j] + 1, next[j - 1] + 1, row[j - 1] + (a[i - 1] !== b[j - 1]));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) next[j] = Math.min(next[j], before[j - 2] + 1);
    }
    before = row; row = next;
  }
  return row[b.length];
}

/** The word somebody meant, or null. */
function meant(w, rows) {
  if (!/^[a-z][a-z.]{3,}$/.test(w) || PLAIN.has(w) || PLAIN.has(w + "s")) return null;
  w = words(w)[0] ?? w;
  const best = (list, most) => { let near = null; for (const x of new Set(list)) { if (x.length < 5 || x[0] !== w[0] || !/^[a-z.]+$/.test(x)) continue; const d = apart(w, x); if (d <= most) { most = d - 1; near = x; } } return near; };
  return best(rows.flatMap((r) => r.typed), w.length > 7 ? 2 : 1) ?? (w.length > 5 ? best(rows.flatMap((r) => [...r.title, ...r.rest]), 1) : null);
}

/** Which program somebody meant when no name matches, for "Did you mean". */
export const closest = (name, list) => { const w = String(name).toLowerCase(); return list.map((x) => [apart(w, x), x]).filter(([d]) => d <= (w.length > 7 ? 2 : 1) && w.length > 3).sort((a, b) => a[0] - b[0]).map(([, x]) => x); };

// Things people ask about that no program here decides. Saying so is better than a wrong match.
const HOSTS = { lambda: ["AWS Lambda", "https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html"], vercel: ["Vercel", "https://vercel.com/docs/functions/limitations"], cloudflare: ["Cloudflare", "https://developers.cloudflare.com/workers/platform/limits/"], netlify: ["Netlify"], heroku: ["Heroku"], cloudfront: ["Amazon CloudFront"], "api gateway": ["API Gateway"], "cloud run": ["Google Cloud Run"], "app engine": ["Google App Engine"], azure: ["Azure"], "load balancer": ["Your cloud's load balancer"], elb: ["The AWS load balancer"], alb: ["The AWS load balancer"] };
const OTHERS = {
  Safari: "safari|webkit", "Internet Explorer": "internet explorer|ie ?11", "Oracle Database": "oracle|ora \\d+", "SQL Server": "sql server|mssql|t sql", DynamoDB: "dynamodb", Kafka: "kafka|recordtoolargeexception", "Amazon SQS": "sqs", "Amazon SNS": "sns", Firestore: "firestore|firebase", Cassandra: "cassandra", ClickHouse: "clickhouse", BigQuery: "bigquery", Snowflake: "snowflake",
  GitHub: "github", GitLab: "gitlab", Docker: "docker", Windows: "windows|win32|ntfs|max path|powershell", macOS: "macos|mac os|osx", IIS: "iis", Envoy: "envoy", Istio: "istio", Kong: "kong", Pulsar: "pulsar", Gmail: "gmail", Outlook: "outlook|exchange server", Slack: "slack", Discord: "discord api", Stripe: "stripe", GraphQL: "graphql|apollo", Electron: "electron", "React Native": "react native", Excel: "excel",
};
const PLACES = new Set(["GitHub", "GitLab", "Docker", "Windows", "macOS"]); // often only where something runs
const TOPICS = [
  [/ (open files|open file descriptors|emfile|enfile|ulimit|nofile) /, "The number of files a program may have open is not in this data. It is set by whatever starts the program: a shell, systemd or Docker. See it with: ulimit -n"],
  [/ (err http2 [a-z ]+|http ?2|h2|goaway|quic|http ?3) /, "HTTP/2 and HTTP/3 were not tested. The numbers for web servers here are for HTTP/1.1."],
  [/ (heap out of memory|heap limit|heap space|java heap|outofmemoryerror|max old space size|oomkilled|oom killed|exit code 137|exit status 137|out of memory) /, "How much memory a program may use in all is not in this data. It is set by the program's own options (node --max-old-space-size, java -Xmx), by its container, or by what the computer has."],
  [/ (econnrefused|connection refused) /, "This error is not about a limit. Nothing is listening at that address, or a firewall refuses the connection."],
  [/ (etimedout|connect timeout|connection timeout|und err connect timeout) /, "How long a program tries to open a connection was not measured, only how long it waits for the answer."],
  [/ (eaddrinuse|address already in use|enospc|no space left on device|eacces|permission denied|cors|same ?site|handshake|certificate (has )?expired|err cert [a-z ]+|err ssl [a-z ]+|err name not resolved|err content length mismatch|database is locked|mix of collations|syntax error at) /, "This is not about a limit that was measured here."],
  [/ worker connections /, "The number of connections of an nginx worker (worker_connections, 512 unless the config says something else) was not measured."],
  [/ (max execution time|maximum execution time|execution time of|statement timeout|lock wait timeout|deadlock (found|detected)) /, "How long a script or a query may run is not in this data."],
  [/ (maxclients|max number of clients|max clients) /, "The number of clients at the same time (maxclients in Redis) was not measured."],
  [/ (maxmemory|used memory) /, "Redis's memory limit (maxmemory) was not measured. Redis has none until you set it."],
  [/ (429|too many requests|rate limit[a-z]*) /, "Limits on how many requests you may send in a time are not in this data. The service you call sets them."],
  [/ (context window|context length|maximum context|token limit|input tokens|output tokens|prompt is too long|tokens per) /, "Limits of AI models are not in this data."],
  [/ (spring servlet multipart|spring boot [a-z ]*(upload|file|multipart)[a-z ]*|filesizelimitexceeded[a-z]*|maxuploadsizeexceeded[a-z]*|maximum upload size exceeded) /, "Spring Boot has its own limit for uploaded files (spring.servlet.multipart.max-file-size). It was not measured."],
  [/ (max|maximum|largest)? ?(object|file|upload) size (in |on |for )?(s3|minio) | (s3|minio) (max |maximum |largest )?(object|file|upload) size |entitytoolarge/, "The largest object in S3 or MinIO was not measured."],
  [/ row size too large 8126 /, "This message is about another limit: a row must fit in half a page of InnoDB, about 8,126 bytes. It was not measured. Long columns made as TEXT or BLOB count for much less."],
  [/ (pods per node|max pods) /, "The number of pods on one node was not measured."],
  [/ (database size|table size|rows per table|max rows|maximum rows|number of rows) /, "The size of a whole table or database was not measured."],
  [/ (indexeddb|cache storage|cachestorage) /, "IndexedDB and Cache Storage were not measured. Their limit depends on the free disk space."],
];
// Names that are also ordinary words, or that say who runs a service.
const WEAK = new Set("browser mail email password certificate shell kernel fetch go next es ats nest sh ssl tls ubuntu debian".split(" "));

/** One or two sentences about what this data does not have, or null. Without a program's name next to it, any match would be a wrong one: `only` is true. */
export function missing(asked, rows = []) {
  const question = start(asked), text = ` ${question.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim()} `, out = [];
  const isName = names(question), any = rows.some((r) => r.typed.some((x) => !WEAK.has(x) && isName({ typed: [x] })));
  const host = Object.keys(HOSTS).find((h) => text.includes(` ${h} `));
  if (host) out.push(`${HOSTS[host][0]} has limits of its own, often lower ones. They are not in this data, so look them up in its documentation${HOSTS[host][1] ? `: ${HOSTS[host][1]}` : "."}`);
  for (const [name, pattern] of Object.entries(OTHERS)) if (new RegExp(` (${pattern}) `).test(text) && !(any && PLACES.has(name))) out.push(`${name} is not in this data.`);
  let topic = false;
  for (const [pattern, says] of TOPICS) if (pattern.test(text)) { out.push(says); topic = true; }
  return out.length ? { text: out.join("\n"), only: !any || (topic && !/ (http ?2|h2|http ?3|quic) /.test(text)) } : null;
}

const MORE = "Say a little more: which program, or what gets too big. For example: nginx header size.";

/** Everything a tool needs to answer: { found: indexes, says: text to show first or null, missing: true when the data does not have it } */
export function look(rows, asked, most = 30) {
  let question = start(asked);
  if (!words(question).length) return { found: [], says: "Ask with a few words: a program and what gets too big, or an error message.", missing: false };
  const gap = missing(question, rows);
  if (!gap && words(question).every(dull)) return { found: [], says: MORE, missing: false };
  if (gap?.only) return { found: [], says: gap.text, missing: true };
  const count = counter(rows), says = gap ? [gap.text] : [];
  if (/[^\p{Script=Latin}\P{L}]/u.test(question)) says.push("Only the English words of the question were searched.");
  // Slips of the keyboard. Only for words that are nowhere in the data.
  if (words(question).length <= 12) for (const w of new Set(words(question, false))) {
    if (dull(w) || count(words(w)[0] ?? w)) continue;
    const right = meant(w, rows);
    if (right) { question = question.replace(new RegExp(`(?<![a-z])${w.replace(/\W/g, "\\$&")}(?![a-z])`, "gi"), right); says.push(`Searched for "${right}" instead of "${w}".`); }
  }
  const found = find(rows, question, most, count), { ask } = split(question, count), isName = names(question);
  const strong = rows.map((r) => ({ ...r, typed: r.typed.filter((x) => !WEAK.has(x)) })), own = strong.filter((r) => ask.some((w) => isName(r, w)));
  const rest = ask.filter((w) => !strong.some((r) => isName(r, w)) && !/^v?\d+(\.\d+)+$/.test(w) && !MEASURE.has(w)), topic = rest.filter((w) => !PLAIN.has(w));
  const typed = new Map(words(question, false).flatMap((w) => [w, ...w.split(PIECES)]).map((w) => [words(w)[0] ?? w, w])), show = (list) => list.slice(0, 4).map((w) => `"${typed.get(w) ?? w}"`).join(", ");
  // The program is here, but what was asked about it is not.
  if (own.length && topic.length && !own.some((r) => rest.some((w) => has(r, w) || String(r.max) === w || String(r.max + 1) === w))) {
    const name = [...typed.values()].find((w) => own.some((r) => r.typed.includes(w)));
    const titles = [...new Set(own.map((r) => r.heading))];
    return { found: [], says: [...says, `Nothing about ${show((topic.length ? topic : rest).filter((w) => !/_/.test(topic[0]) || w === topic[0]))} was measured for ${name}. What was measured: ${titles.slice(0, 30).join("; ")}${titles.length > 30 ? "; and more" : ""}.`].join("\n"), missing: true };
  }
  const plain = words(question), quoted = plain.some((_, i) => i > 1 && !plain.slice(i - 2, i + 1).every(dull) && rows[found[0]]?.text.includes(` ${plain.slice(i - 2, i + 1).join(" ")} `));
  if (!own.length && !quoted && found.length) {
    const said = plain.filter((w) => !dull(w) && !PLAIN.has(w) && !MEASURE.has(w));
    if (!said.length) return { found: [], says: [...says, MORE].join("\n"), missing: false };
    if (ask.length > 6) says.push("No clear match. These limits share some words with the message, and may be about something else.");
    if (said.length <= 8 && said.every((w) => !count(w) && !(w.includes(".") && w.split(PIECES).some((x) => x.length > 2 && count(x))))) return { found: [], says: [...says, `Not in this data: ${show(said)}. Try the program's name, or another word from the error message.`].join("\n"), missing: true };
  }
  const strange = topic.filter((w) => /^[a-z][a-z0-9_-]{2,}$/.test(w) && !count(w) && !PLAIN.has(w + "s") && !w.split("-").some((x) => count(x)));
  if (found.length && strange.length && !quoted && plain.length <= 8) says.push(`Not in this data: ${show(strange)}. These limits come closest, and may be about something else.`);
  return { found, says: says.join("\n") || null, missing: !!gap };
}

// Parts of names that say nothing by themselves, as in "qs (query string parser)".
const PART = new Set("string query parser storage object server client built-in builtin api library core dev traffic worker workers thread names line command in of on with from".split(" "));

/** One searchable row. */
export function row(name, title, rest, after, max, key = "") {
  const r = { name: words(name), typed: words(name, false).filter((w) => !PART.has(w)), heading: title, title: words(title), rest: words(rest), after: words(after), max };
  r.list = [...r.name, ...r.title, ...r.rest, ...r.after];
  r.set = new Set(max === null ? r.list : [...r.list, String(max), String(max + 1)]);
  r.said = ` ${r.after.join(" ")} `;
  r.key = key.includes("-") ? ` ${words(key.replaceAll("-", " ")).join(" ")} ` : "";
  r.text = ` ${r.title.join(" ")} | ${r.rest.join(" ")} | ${r.after.join(" ")} `;
  return r;
}
