// Draws the sign for one limit, and loads the data once.
let data;
export const all = () => (data ??= fetch("search.json").then((r) => r.json()));
export const say = (n) => n.toLocaleString("en-US");
export const el = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text) x.textContent = text; return x; };

export function plate([, , , max, tested, unit, after, silent]) {
  const p = el("div", "plate " + (max === null ? "open" : silent ? "silent" : "loud")), ok = el("div", "ok");
  const label = ["value", "year", "index"].includes(unit) ? "" : unit;
  if (max === null) { ok.append(el("strong", "", "No limit found"), el("span", "", `tested up to ${say(tested)} ${label}`)); p.append(ok); return p; }
  const time = unit === "seconds" && max < 86400;
  ok.append(el("strong", "", time && !max ? "Under 1" : say(max)), el("span", "", time && !max ? "second" : max === 1 ? label.replace(/s$/, "") : label));
  const over = el("div", "over"), step = time ? "After that" : `At ${say(max + 1)}`;
  over.append(el("b", "", silent ? `${step}: no error` : step), el("span", "", silent ? after.replace(/^No error\. /, "") : after));
  p.append(ok, over);
  return p;
}
