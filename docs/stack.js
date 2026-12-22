// Follows one request through several programs and shows which gives up first.
import { all, el, plate, say } from "./plate.js";

const WHAT = {
  "A cookie": ["cookie-size", "header-size", "response-header-size"], "One header, such as a login token": ["header-size", "fetch-request-header-size"], "The URL": ["url-length", "page-url-length"],
  "The body, such as JSON or an upload": ["body-size", "json-body-size", "route-handler-body-size", "post-body-size"], "The wait for a slow answer": ["app-response-wait", "wait-for-response"],
};
const PARTS = ["chromium", "firefox", "axios", "requests", "nginx", "apache", "caddy", "haproxy", "traefik", "varnish", "node", "bun", "deno", "go", "gunicorn", "uvicorn", "uwsgi", "puma", "tomcat", "kestrel", "express", "nestjs", "fastify", "nextjs", "axum", "actix", "django", "flask", "fastapi", "php"];
const section = document.getElementById("stack"), out = document.getElementById("weakest");

const rows = await all();
const at = new Map(rows.map((r) => [r[2], r]));
const name = (id) => rows.find((r) => r[2].startsWith(id + "/"))?.[0].replace(/ \/ Starlette| \(Kestrel\)| httpd| \(Rust\)/, "");

function chip(box, type, group, value, label, on) {
  const l = el("label", "chip"), i = el("input");
  Object.assign(i, { type, name: group, value, checked: on });
  l.append(i, el("span", "", label));
  box.append(l);
}
Object.keys(WHAT).forEach((w, i) => chip(document.getElementById("what"), "radio", "what", w, w, i === 0));
for (const id of PARTS) if (name(id)) chip(document.getElementById("parts"), "checkbox", "part", id, name(id), ["nginx", "node"].includes(id));

function show() {
  const keys = WHAT[section.querySelector("[name=what]:checked").value];
  const picked = [...section.querySelectorAll("[name=part]:checked")].map((i) => i.value);
  const best = (id) => keys.map((k) => at.get(`${id}/#${k}`)).filter(Boolean).sort((a, b) => (a[3] ?? Infinity) - (b[3] ?? Infinity))[0];
  const found = picked.map((id) => [id, best(id)]), known = found.filter(([, r]) => r).sort((a, b) => (a[1][3] ?? Infinity) - (b[1][3] ?? Infinity));
  const without = found.filter(([, r]) => !r).map(([id]) => name(id));
  out.replaceChildren();
  if (!picked.length) { out.append(el("p", "", "Pick at least one program.")); return; }
  if (known.length) {
    const [, r] = known[0];
    out.append(el("h3", "", r[3] === null ? "None of these has a limit of its own that we could find" : `${r[0]} gives up first${r[5] === "seconds" ? `, after about ${say(r[3])} seconds` : `, at ${say(r[3] + 1)} ${r[5]}`}`));
  }
  const ul = el("ul", "rows");
  for (const [, r] of known) { const li = el("li"), a = el("a"); a.href = r[2]; a.append(el("b", "", r[0]), " " + r[1]); li.append(a, plate(r)); ul.append(li); }
  out.append(ul);
  if (section.querySelector("[name=what]:checked").value === "A cookie" && known.length) out.append(el("p", "", "A cookie travels twice: in the answer that sets it, and in every request after that. Leave about 200 characters of room for its attributes and the other headers. Several smaller cookies get past the browser, but nginx still counts them together."));
  if (without.length) out.append(el("p", "", `No limit of its own measured for this: ${without.join(", ")}.`));
}
section.addEventListener("change", show);
show();
section.hidden = false;
