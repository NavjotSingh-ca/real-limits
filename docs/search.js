// Finds limits as you type. Works with words, program names and pasted error messages.
import { find, missing, row } from "./find.js";
import { all as limits, el, plate } from "./plate.js";

{
  const box = document.getElementById("q"), list = document.getElementById("results"), home = document.getElementById("home");
  let data;
  const load = () => (data ??= limits().then((all) => ({ all, rows: all.map((r) => row(r[0] + " " + r[8].split("|")[0], r[1], r[8].split("|")[1], r[6] + " " + (r[8].split("|")[2] ?? ""), r[3])) })));
  async function show() {
    const text = box.value.trim();
    home.hidden = !!text; list.hidden = !text;
    if (!text) return;
    const { all, rows } = await load();
    if (box.value.trim() !== text) return;
    const gap = missing(text, rows), found = gap?.only ? [] : find(rows, text).map((i) => all[i]);
    list.replaceChildren();
    if (gap) list.append(el("h2", "", "Not measured here"), el("p", "", gap.text));
    if (gap?.only) return;
    if (!found.length) { list.append(el("h2", "", "Nothing found"), el("p", "", "Try the program's name, such as nginx or Chrome, or one word from the error message.")); return; }
    const ul = el("ul", "rows");
    for (const r of found) {
      const li = el("li"), a = el("a"); a.href = r[2]; a.append(el("b", "", r[0]), " " + r[1]); li.append(a, plate(r)); ul.append(li);
    }
    list.append(el("h2", "", found.length === 1 ? "1 limit" : `${found.length} limits`), ul);
  }

  let timer;
  box.addEventListener("focus", load, { once: true });
  box.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => { history.replaceState(null, "", box.value ? "?q=" + encodeURIComponent(box.value) : location.pathname); show(); }, 90); });
  const q = new URLSearchParams(location.search).get("q");
  if (q) { box.value = q; show(); }
}
