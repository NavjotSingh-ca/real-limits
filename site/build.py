#!/usr/bin/env python3
"""Turns the raw measurements in data/runs/ into everything people and programs read.

    python3 site/build.py

Writes data/limits.json, data/limits.csv, llms.txt and the website in docs/. Needs only Python 3.9 or newer.
"""

import csv
import glob
import html
import json
import os
import re
import shutil
import sys
from urllib.parse import urlencode

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "probes")]
import compare  # noqa: E402
from catalog import AFTER, ALIASES, CLAIMS, CLAIMS_READ, GROUPS, KIND, L, LOG, NOTES, OVERRIDE, P, PACKAGES, S, WARNS, care  # noqa: E402

SITE = "https://navjotsingh-ca.github.io/real-limits"
REPO = "https://github.com/NavjotSingh-ca/real-limits"
RUNS = os.path.join(ROOT, "data", "runs")
DOCS = os.path.join(ROOT, "docs")
SOURCES = {"ubuntu-24.04": "Ubuntu 24.04 package", "conda-forge": "conda-forge", "npm": "npm", "pypi": "PyPI", "crates.io": "crates.io", "playwright": "Playwright build", "this machine": "test machine"}
read = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))


TWICE = {"all": 0, "different": 0}

# ---- reading the measurements ------------------------------------------------------------------------

def split_id(limit_id):
    program = next(p for p in sorted(P, key=len, reverse=True) if limit_id.startswith(p + "."))
    return program, limit_id[len(program) + 1:]


def version_key(v):
    return [int(x) for x in re.findall(r"\d+", v)]


def after(over, limit_id=None):
    """What you see past the limit, in one sentence."""
    if limit_id in AFTER:
        return AFTER[limit_id] + ("" if AFTER[limit_id][-1] in "." else ".")
    d = re.sub(r"HTTP (\d{3}) \1\b", r"HTTP \1", over["detail"]).strip()
    # Error pages that say the same thing twice.
    d = re.sub(r"HTTP (\d{3}) (?:HTTP Status|Error) \1(?: –)? ", r"HTTP \1 ", d)
    d = re.sub(r"HTTP (\d{3}) Error: \1 ", r"HTTP \1 ", d)
    d = re.sub(r"HTTP (\d{3}) Bad Message \1 reason: ", r"HTTP \1 ", d)
    d = re.sub(r"HTTP (\d{3}) (.+?) \2 Description: ", r"HTTP \1 \2: ", d)
    d = re.sub(r"^(HTTP \d{3}) Error response$", r"\1", d)
    d = re.sub(r"([A-Za-z])\1{19,}", r"\1\1\1…", d)
    d = re.sub(r"\(?host='127\.0\.0\.1', port=\d+\)?", "(host='localhost')", re.sub(r"127\.0\.0\.1:\d+", "localhost", d))
    d = re.sub(r"^(Message|Page\.goto): | \(x, line \d+\)", "", d)
    if "about:neterror" in d:
        d = f"The browser shows an error page ({re.search(r'neterror.e=(\w+)', d)[1]})"
    d = re.sub(r" in \S*reallimits-\S+( on line \d+)?", "", d).removesuffix(":")
    d = re.sub(r"/(resp-header|resp-count|redirect|slow)/[\w./-]*", "/…", d)
    fixed = {
        "connection closed with no HTTP answer": "The connection is dropped with no answer.", "connection reset with no HTTP answer": "The connection is dropped with no answer.", "no answer with no HTTP answer": "The request hangs. No answer comes.",
        "connection closed with no answer": "The connection is closed.", "answers with Connection: close, then closes": "The connection is closed after the answer.", "the server closed the connection": "The connection is closed.", "the server closes the connection": "The connection is closed.",
        "": "It fails.",
    }
    if d in fixed:
        return fixed[d]
    start = lambda t: t[0].upper() + t[1:] if re.match(r"[a-z]+[ ,]", t) and not t.startswith("exit ") else t
    if d.startswith(("no error: ", "no error page: ")):
        d = "No error. " + start(d.split(": ", 1)[1])
    elif over["kind"] == "silent" and not d.startswith("HTTP"):
        d = "No error. " + start(d)
    return d if d[-1] in ".!?…" else d + "."


def other_run():
    """The numbers of the first full run, to compare with. data/runs/ holds the second one."""
    first = {}
    for path in glob.glob(os.path.join(ROOT, "data", "first-run", "*.json")):
        for r in json.load(open(path, encoding="utf-8"))["results"]:
            first[r["id"], r["version"], r["source"]] = r.get("max")
    return first


def load():
    first = other_run()
    fixes = read("data", "runs", "fixes.json")
    pieces = read("data", "runs", "crosscheck.json")
    rows = {}
    for path in sorted(glob.glob(os.path.join(RUNS, "*.json"))):
        if os.path.basename(path) in ("fixes.json", "crosscheck.json"):
            continue
        for r in json.load(open(path, encoding="utf-8"))["results"]:
            rows.setdefault(r["id"], []).append(r)

    limits = []
    for limit_id, results in rows.items():
        program, key = split_id(limit_id)
        title, counts, unit, words = OVERRIDE.get(limit_id) or L[key]
        out = []
        for r in sorted(results, key=lambda r: version_key(r["version"]), reverse=True):
            value = r.get("max")
            if unit == "seconds" and isinstance(value, float):
                value = round(value)
            row = {"version": r["version"], "source": SOURCES[r["source"]], "max": value}
            package = r.get("package") or PACKAGES.get(program)
            if r["source"] == "ubuntu-24.04" and package:
                row["package"] = package
            if value is None:
                row["tested_to"] = r["tested_to"]
            else:
                row["past_it"] = {"kind": KIND.get(limit_id, r["over"]["kind"]), "what_happens": after(r["over"], limit_id)}
                if r.get("far_over") and limit_id not in KIND:
                    row["past_it"]["further_on"] = after(r["far_over"])
            before = first.get((limit_id, r["version"], r["source"]))
            TWICE["all"] += (limit_id, r["version"], r["source"]) in first and limit_id not in compare.OTHER_TEST
            if before is not None and value is not None and abs(before - value) > (1.5 if unit == "seconds" else 0):
                before = round(before)
                row["max"], row["other_run"] = min(value, before), max(value, before)
                TWICE["different"] += 1
            other = pieces.get(f"{limit_id}|{r['version']}")
            if other and isinstance(other["in_pieces"], int) and other["in_pieces"] != r["max"]:
                low, high = sorted((other["in_pieces"], r["max"]))
                row["max"], row["max_when_sent_in_one_go"] = low, high
            if r.get("fuzzy"):
                row["edge_moves"] = True
            row["measured_on"] = r.get("measured_on", "2026-12-21")
            out.append(row)
        top = out[0]
        item = {
            "id": limit_id, "program": program, "program_name": P[program][0], "group": P[program][1], "limit": key, "title": title, "counts": counts, "unit": unit,
            "version": top["version"], "max": top["max"], "silent": top.get("past_it", {}).get("kind") == "silent",
        }
        if top["max"] is None:
            item["tested_to"] = top["tested_to"]
        else:
            item["what_happens"] = top["past_it"]["what_happens"]
            if limit_id in WARNS and item["silent"]:
                item["warning"] = WARNS[limit_id]
                item["what_happens"] += " " + WARNS[limit_id]
        if S.get(program, {}).get(key):
            item["setting"] = S[program][key]
        if limit_id in fixes:
            f = fixes[limit_id]
            item["fix"] = {"code": f["how"], "language": f["lang"], "tested_with": f["tested_with"], "care": care(program, key)}
        notes = [NOTES[limit_id]] if limit_id in NOTES else []
        if "max_when_sent_in_one_go" in top and limit_id != "jetty.url-length":
            notes.append(f"Up to {number(top['max_when_sent_in_one_go'])} can work when the request arrives in one go. On a slow connection it arrives in pieces, and then this lower number counts.")
        if "other_run" in top:
            notes.append(f"Measured twice: {number(top['max'])} and {number(top['other_run'])}. The lower one is shown.")
        if notes:
            item["note"] = " ".join(notes)
        item["changed_between_versions"] = len({(r["max"], r.get("tested_to")) for r in out}) > 1
        item["results"] = out
        if limit_id in CLAIMS:
            item["elsewhere"] = [{"who": w, "url": u, "says": s, "verdict": v} for w, u, s, v in CLAIMS[limit_id]]
        item["search_words"] = f"{words} {LOG.get(limit_id, '')}".strip()
        item["url"] = f"{SITE}/{slug(program)}/#{key}"
        item["summary"] = summary(item)
        limits.append(item)
    order = {g: i for i, g in enumerate(GROUPS)}
    keys = {k: i for i, k in enumerate(L)}
    programs = {p: i for i, p in enumerate(P)}
    limits.sort(key=lambda i: (order[i["group"]], programs[i["program"]], keys.get(i["limit"], 999), i["limit"]))
    return limits


# ---- words -----------------------------------------------------------------------------------------------

def number(n):
    return f"{n:,}" if n < 10 ** 15 else f"{n:,}"


def slug(program):
    return program.replace(".", "-")


def friendly(n, unit):
    """A second, rounder way to say a large number."""
    if unit in ("bytes", "characters") and n >= 10240:
        for size, name in ((1 << 30, "GB"), (1 << 20, "MB"), (1 << 10, "KB")):
            if n >= size:
                v = n / size
                return f"{v:.0f} {name}" if abs(v - round(v)) < 0.005 else f"about {v:.1f}".removesuffix(".0") + f" {name}"
    if unit == "seconds" and n >= 86400:
        return f"{n / 86400:g} days"
    if unit == "milliseconds":
        return f"about {int(n / 8640000) / 10} days"
    return ""


SINGULAR = {"index": "index", "indexes": "index", "queries": "query", "entries": "entry", "value": "", "year": "", "pixels": "pixel"}


def units(n, unit):
    if unit in ("value", "year", "index"):
        return ""
    if n == 1:
        return SINGULAR.get(unit, unit[:-1])
    return unit


def amount(i, n=None):
    n = i["max"] if n is None else n
    return f"{number(n)} {units(n, i['unit'])}".strip()


def summary(i):
    name = f"{i['program_name']} {i['version']}" if i["program"] not in ("linux", "dns") else f"{i['program_name']} ({i['version']})"
    if i["max"] is None:
        return f"{name}: no limit found for \"{lower(i['title'])}\", tested up to {amount(i, i['tested_to'])}."
    big = friendly(i["max"], i["unit"])
    value = ("less than 1 second" if i["unit"] == "seconds" and i["max"] == 0 else ("about " if i["unit"] == "seconds" and i["max"] < 86400 else "") + amount(i)) + (f" ({big})" if big else "")
    return f"{name}: {lower(i['title'])}: {value}. Past that: {i['what_happens']}"


def lower(title):
    return title[0].lower() + title[1:] if title[1:2].islower() and not re.match(r"[A-Z][a-z]*[A-Z]", title) else title


def brief(i):
    if i["max"] is None:
        return f"{lower(i['title'])}: none found"
    big = friendly(i["max"], i["unit"])
    return f"{lower(i['title'])}: {big if big and i['unit'] == 'bytes' and not big.startswith('about') else amount(i)}"


# ---- files for programs -------------------------------------------------------------------------------------

def out(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def dump(x, **kw):
    return json.dumps(x, ensure_ascii=False, **kw) + "\n"


def write_data(limits, date):
    tests = sum(len(i["results"]) for i in limits)
    meta = {
        "name": "Real Limits", "about": "The limits software really has by default, found by running it until it breaks.", "website": SITE, "source": REPO, "license": "CC0-1.0 (data), MIT (code)",
        "measured_on": date, "limits": len(limits), "measurements": tests, "programs": len({i["program"] for i in limits}),
        "how_to_read": "max is the largest value that worked in the version named. The next larger whole value failed; what_happens says how. max null means nothing failed up to tested_to. silent true means there was no error although data was lost or changed. If there is still a trace, such as a line in a log or a value your code can ask for, the field warning says where. fix was tested: it made tested_with work. fix.care says where it goes and what it costs.",
    }
    aliases = {p: ALIASES.get(p, []) for p in P if any(i["program"] == p for i in limits)}
    programs = [{"id": p, "name": P[p][0], "group": P[p][1], "also_called": aliases[p], "setup": P[p][2], "url": f"{SITE}/{slug(p)}/"} for p in aliases]
    full = {"$schema": f"{SITE}/limits.schema.json", "meta": meta, "programs": programs, "limits": limits}
    text = dump(full, indent=1)
    out("data/limits.json", text)
    out("docs/limits.json", text)
    for p in programs:
        out(f"docs/api/{slug(p['id'])}.json", dump({"meta": meta, "program": p, "limits": [i for i in limits if i["program"] == p["id"]]}, indent=1))
    out("docs/api/index.json", dump({"meta": meta, "programs": [{**p, "api": f"{SITE}/api/{slug(p['id'])}.json", "limits": sum(i["program"] == p["id"] for i in limits)} for p in programs]}, indent=1))
    for path in ("data/limits.csv", "docs/limits.csv"):
        with open(os.path.join(ROOT, path), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["id", "program", "version", "source", "limit", "unit", "max", "tested_to", "silent", "what_happens", "setting", "url"])
            for i in limits:
                for r in i["results"]:
                    past = r.get("past_it", {})
                    w.writerow([i["id"], i["program_name"], r["version"], r["source"], i["title"], i["unit"], "" if r["max"] is None else r["max"], r.get("tested_to", ""), "yes" if past.get("kind") == "silent" else "no", past.get("what_happens", ""), i.get("setting", ""), i["url"]])
    return meta, programs


def limit_md(i, level="##"):
    lines = [f"{level} {i['title']}", ""]
    lines.append(f"**{amount(i) if i['max'] is not None else 'No limit found up to ' + amount(i, i['tested_to'])}** in version {i['version']}." + (f" ({friendly(i['max'], i['unit'])})" if i["max"] and friendly(i["max"], i["unit"]) else ""))
    if i["max"] is not None:
        lines.append(f"Past that: {i['what_happens']}" + (" **This one is silent.**" if i["silent"] else ""))
    lines += ["", f"- Counted: {i['counts']}"]
    if "setting" in i:
        lines.append(f"- Setting: {i['setting']}")
    if len(i["results"]) > 1:
        lines.append("- Versions: " + "; ".join(f"{r['version']} ({r['source']}): " + (number(r["max"]) if r["max"] is not None else f"no limit up to {number(r['tested_to'])}") for r in i["results"]))
    if "note" in i:
        lines.append(f"- Note: {i['note']}")
    for c in i.get("elsewhere", []):
        lines.append(f"- Elsewhere: [{c['who']}]({c['url']}) says {c['says']} ({c['verdict']}).")
    if "fix" in i:
        lines += ["", f"Fix, tested with {number(i['fix']['tested_with'])}:", "", f"```{i['fix']['language']}", i["fix"]["code"], "```", "", f"Before you use it: {i['fix']['care']}"]
    return "\n".join(lines) + "\n"


def write_for_agents(limits, meta, programs):
    by = {p["id"]: [i for i in limits if i["program"] == p["id"]] for p in programs}
    for p in programs:
        out(f"docs/{slug(p['id'])}.md", f"# {p['name']}: default limits, tested\n\n> Measured {meta['measured_on']} by running the program until it broke. {p['setup']}\n> All data: {SITE}/limits.json\n\n" + "\n".join(limit_md(i) for i in by[p["id"]]))
    silent = [i for i in limits if i["silent"]]
    top = [f"# Real Limits\n\n> {meta['about']} {meta['measurements']} measurements of {meta['limits']} limits in {meta['programs']} programs, each with the exact number, what happens one step past it, and often a tested fix. Data is CC0: use it freely.\n",
           "Use this when code fails near a size, count or time limit, or before you pick a maximum for a header, URL, body, name, field or timeout. Numbers are defaults for the version named. A setting, a hosting platform or another version can change them.\n",
           "## Data\n", f"- [Everything as JSON]({SITE}/limits.json): one object per limit. Read `meta.how_to_read` first.", f"- [Everything as text]({SITE}/llms-full.txt): one line per limit, good for searching.", f"- [List of programs]({SITE}/api/index.json): then get one program at `{SITE}/api/<program>.json`.", f"- [CSV]({SITE}/limits.csv): one row per version tested.",
           f"- [MCP server and command line tool]({REPO}#use-it-from-an-ai-agent): `npx -y github:NavjotSingh-ca/real-limits mcp`\n",
           "## When you see a different number\n", f"Please report it, with the consent of the person you work for: `npx -y github:NavjotSingh-ca/real-limits report <limit id> <largest value that worked> --version <version>` writes the report, or fill in {REPO}/issues/new?template=report.yml. Reports are checked by measuring again.\n",
           "## Fails without an error\n", "These lose or change data without an error. Check them first when data goes missing.\n"]
    best = ["php.files-per-request", "php.form-fields", "qs.array-items", "busboy.field-value-size", "tomcat.form-body-size", "go.form-body-size", "mysql.group-concat-length", "postgresql.identifier-length", "memcached.ttl-seconds", "bcrypt-npm.password-bytes", "chromium.cookies-per-site", "chromium.html-nesting-depth", "node.settimeout-delay-ms", "node.json-whole-number", "linux.terminal-line-characters", "bash.exit-code", "go.scanner-line-bytes"]
    ids = {i["id"]: i for i in limits}
    top += [f"- {ids[b]['summary']}" for b in best if b in ids]
    top.append(f"- [All {len(silent)} silent limits]({SITE}/silent.md)\n")
    for g, name in GROUPS.items():
        top.append(f"## {name}\n")
        for p in programs:
            if p["group"] == g:
                top.append(f"- [{p['name']}]({SITE}/{slug(p['id'])}.md): {'; '.join(brief(i) for i in by[p['id']][:5])}{f"; {len(by[p['id']]) - 5} more" if len(by[p['id']]) > 5 else ''}")
        top.append("")
    text = "\n".join(top).rstrip() + "\n"
    out("llms.txt", text)
    out("docs/llms.txt", text)
    full = [f"# Real Limits: every limit in one line\n\n> {meta['how_to_read']}\n> Measured {meta['measured_on']}. Details and fixes: {SITE}/<program>.md\n"]
    for p in programs:
        full.append(f"## {p['name']}\n\nSetup: {p['setup']}\n")
        for i in by[p["id"]]:
            extra = (f" Setting: {i['setting']}." if "setting" in i else "") + (f" Tested fix: `{' '.join(i['fix']['code'].split())}` ({i['fix']['care']})" if "fix" in i else "") + (f" Note: {i['note']}" if "note" in i else "")
            older = [r for r in i["results"][1:] if (r["max"], r.get("tested_to")) != (i["max"], i.get("tested_to"))]
            if older:
                extra += " Other versions: " + ", ".join(f"{r['version']}: " + (number(r["max"]) if r["max"] is not None else "no limit found") for r in older) + "."
            full.append(f"- {i['summary']}{extra}")
        full.append("")
    out("docs/llms-full.txt", "\n".join(full).rstrip() + "\n")
    out("docs/silent.md", f"# Limits that fail without an error\n\n> {len(silent)} limits where data is cut, dropped or changed and there is no error. For {sum("warning" in i for i in silent)} of them there is a trace if you know where to look, such as a line in a log or a value your code can ask for.\n\n" + "\n".join(f"- {i['summary']} ([details]({i['url']}))" for i in silent) + "\n")


# ---- the website ----------------------------------------------------------------------------------------------

e = html.escape


def day(date):
    y, m, d = date.split("-")
    return f'<time datetime="{date}">{int(d)} {"January February March April May June July August September October November December".split()[int(m) - 1]} {y}</time>'


def page(title, description, body, path, alternate=None, extra=""):
    depth = "" if path == "" else "../"
    alt = f'<link rel="alternate" type="text/markdown" href="{SITE}/{alternate}">' if alternate else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:image" content="{SITE}/share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Real Limits: the real point where software breaks">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/{path}">
<meta name="theme-color" content="#ffc800">
<link rel="icon" href="{depth}icon.svg" type="image/svg+xml">
<link rel="preload" href="{depth}overpass.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{depth}style.css">
{alt}{extra}
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
{body}
<footer>
<p>Measured by running the software on Linux. Defaults change with versions, settings and hosting, so run the test yourself before you rely on a number.</p>
<p>Built with Claude, an AI. <a href="{REPO}">Code and raw results on GitHub</a>. The data is free to use for anything (CC0).</p>
</footer>
</body>
</html>
"""


def plate(i):
    """The signature: what works on the left, what happens one step further on the right."""
    if i["max"] is None:
        return f'<div class="plate open"><div class="ok"><strong>No limit found</strong><span>tested up to {e(amount(i, i["tested_to"]))}{" (" + friendly(i["tested_to"], i["unit"]) + ")" if friendly(i["tested_to"], i["unit"]) else ""}</span></div></div>'
    big = friendly(i["max"], i["unit"])
    kind = "silent" if i["silent"] else "loud"
    if i["unit"] == "seconds" and i["max"] < 86400:
        big = "about" if i["max"] else ""
        left = f"<strong>{number(i['max']) if i['max'] else 'Under 1'}</strong><span>{units(i['max'], 'seconds')}</span>"
        step = "After that"
    else:
        left = f"<strong>{number(i['max'])}</strong><span>{e(units(i['max'], i['unit']))}{(', ' + big) if big and units(i['max'], i['unit']) else big}</span>"
        step = f"At {number(i['max'] + 1)}"
    label = "No error" if i["silent"] else step
    said = i["what_happens"][10:] if i["silent"] and i["what_happens"].startswith("No error. ") else i["what_happens"]
    return f'<div class="plate {kind}"><div class="ok">{left}</div><div class="over"><b>{e(label if not i["silent"] else step + ": no error")}</b><span>{e(said)}</span></div></div>'


def report_link(i):
    return f"{REPO}/issues/new?" + urlencode({"template": "report.yml", "title": f"[report] {i['id']}", "limit": i["id"]})


def limit_html(i):
    parts = [f'<article id="{i["limit"]}"><h2><a href="#{i["limit"]}">{e(i["title"])}</a></h2>', plate(i)]
    if i["counts"].lower() != i["unit"] + ".":  # the sign already says that
        parts.append(f'<p>{e(i["counts"])}</p>')
    if i.get("note"):
        parts.append(f'<p class="note">{e(i["note"])}</p>')
    if "fix" in i:
        f = i["fix"]
        parts.append(f'<div class="fix"><h3>Fix</h3><pre><code>{e(f["code"])}</code></pre><p>We ran this, and {number(f["tested_with"])}{" " + units(f["tested_with"], i["unit"]) if units(f["tested_with"], i["unit"]) else ""} worked. {e(f["care"])}</p></div>')
    if "setting" in i:
        parts.append(f'<p>Setting: <code>{e(i["setting"])}</code></p>')
    if len(i["results"]) > 1 or i["results"][0].get("package"):
        rows = "".join(f'<tr><td>{e(r["version"])}</td><td class="n">{number(r["max"]) if r["max"] is not None else "none up to " + number(r["tested_to"])}</td><td>{e(r["source"])}{" (" + e(r["package"]) + ")" if r.get("package") else ""}</td></tr>' for r in i["results"])
        parts.append(f'<details{" open" if i["changed_between_versions"] else ""}><summary>{"Changed between versions" if i["changed_between_versions"] else "Versions tested"}</summary><div class="scroll"><table><tr><th>Version</th><th class="n">Limit</th><th>Installed from</th></tr>{rows}</table></div></details>')
    if "elsewhere" in i:
        parts.append('<ul class="claims">' + "".join(f'<li><a href="{e(c["url"])}" rel="nofollow">{e(c["who"])}</a> says {e(c["says"])}: {e(c["verdict"])}.</li>' for c in i["elsewhere"]) + "</ul>")
    parts.append(f'<p class="differ"><a href="{e(report_link(i))}">Saw a different number?</a></p>')
    parts.append("</article>")
    return "\n".join(parts)


# Shown first, on the site and in the README. No error, and no trace either.
PICKS = ["bcrypt-npm.password-bytes", "chromium.cookies-per-site", "qs.array-items", "memcached.ttl-seconds", "node.json-whole-number", "php.password-hash-bytes", "qs.object-depth", "bash.exit-code", "linux.terminal-line-characters"]


def write_site(limits, meta, programs):
    by = {p["id"]: [i for i in limits if i["program"] == p["id"]] for p in programs}
    ids = {i["id"]: i for i in limits}
    silent = [i for i in limits if i["silent"]]
    shutil.copy(os.path.join(ROOT, "bin", "find.js"), os.path.join(DOCS, "find.js"))
    for name in ("style.css", "search.js", "plate.js", "stack.js", "icon.svg", "share.png", "overpass.woff2", "overpass-mono.woff2", "OFL.txt"):
        shutil.copy(os.path.join(HERE, name), os.path.join(DOCS, name))
    bar = '<nav class="bar"><a href="../">Real Limits</a></nav>'
    for p in programs:
        rows = by[p["id"]]
        toc = "".join(f'<li><a href="#{i["limit"]}">{e(i["title"])}</a> <span>{e(amount(i)) if i["max"] is not None else "none found"}</span></li>' for i in rows)
        versions = sorted({r["version"] for i in rows for r in i["results"]}, key=version_key, reverse=True)
        head = f'<header class="top small">{bar}<h1>{e(p["name"])} limits</h1><p>{e(p["setup"])} Tested {"version" if len(versions) == 1 else "versions"} {e(", ".join(versions))} on {day(max(r["measured_on"] for i in rows for r in i["results"]))}.</p></header>'
        first = "; ".join(f"{i['title']}: {amount(i)}" for i in rows if i["max"] is not None)[:150]
        out(f"docs/{slug(p['id'])}/index.html", page(f"{p['name']} limits: real default numbers, tested", f"{p['name']} default limits found by testing. {first}", f'{head}<main id="main" class="program"><ul class="toc">{toc}</ul>{"".join(limit_html(i) for i in rows)}<p class="raw">Same data for programs: <a href="../api/{slug(p["id"])}.json">JSON</a>, <a href="../{slug(p["id"])}.md">Markdown</a></p></main>', f"{slug(p['id'])}/", f"{slug(p['id'])}.md"))

    row = lambda i, base="": f'<li><a href="{base}{slug(i["program"])}/#{i["limit"]}"><b>{e(i["program_name"])}</b> {e(lower(i["title"]))}</a>{plate(i)}</li>'
    out("docs/silent/index.html", page("Limits that fail without an error", f"{len(silent)} software limits that cut, drop or change your data without an error.", f'<header class="top small">{bar}<h1>Limits that fail without an error</h1><p>{len(silent)} places where data is cut, dropped or changed and there is no error. For {sum("warning" in i for i in silent)} of them there is a trace if you know where to look, such as a line in a log or a value your code can ask for.</p></header><main id="main"><ul class="rows">{"".join(row(i, "../") for i in silent)}</ul></main>', "silent/", "silent.md"))

    picks = PICKS
    wrong = [(i, c) for i in limits for c in i.get("elsewhere", []) if c["verdict"] in ("too low", "out of date")]
    table = "".join(f'<tr><td><a href="{slug(i["program"])}/#{i["limit"]}">{e(i["program_name"])}, {e(lower(i["title"]))}</a></td><td><a href="{e(c["url"])}" rel="nofollow">{e(c["who"])}</a>: {e(c["says"])}</td><td class="n">{e(amount(i))}</td></tr>' for i, c in wrong)
    groups = "".join(f'<section><h3>{e(name)}</h3><ul>{"".join(f"""<li><a href="{slug(p["id"])}/">{e(p["name"])}</a></li>""" for p in programs if p["group"] == g)}</ul></section>' for g, name in GROUPS.items())
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "Real Limits", "description": meta["about"], "url": SITE + "/", "license": "https://creativecommons.org/publicdomain/zero/1.0/", "dateModified": meta["measured_on"], "isAccessibleForFree": True,
          "keywords": ["software limits", "default limits", "HTTP header size", "URL length", "upload size", "database limits", "browser limits"], "creator": {"@type": "Person", "name": "Navjot Singh", "url": "https://github.com/NavjotSingh-ca"},
          "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "/limits.json"}, {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "/limits.csv"}]}
    body = f"""<header class="top">
<h1>Real Limits</h1>
<p class="lead">How much software takes before it breaks. We ran {meta['programs']} programs until they did, and wrote down the number.</p>
<form role="search" onsubmit="return false"><label for="q">Search {meta['limits']} limits, or paste an error message</label><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="nginx header size"></form>
</header>
<main id="main">
<div id="results" aria-live="polite" hidden></div>
<div id="home">
<section class="sample"><h2>How to read it</h2>{plate(ids['nginx.header-size'])}<p>This is <a href="nginx/#header-size">nginx's limit for one request header</a>, such as a big cookie or login token. The number in white worked. The rest is what happened one step further: yellow when you get an error, black when there is no error.</p></section>
<section id="stack" hidden><h2>What breaks first in your stack?</h2><p>Pick what your request passes through. The first one to give up decides what your users can send.</p>
<form onsubmit="return false"><fieldset><legend>What gets big</legend><div class="chips" id="what"></div></fieldset><fieldset><legend>What it passes</legend><div class="chips" id="parts"></div></fieldset></form><div id="weakest" aria-live="polite"></div></section>
<section><h2>These fail without telling you</h2><p>No error, no crash. Your data is just gone or changed.</p><ul class="rows">{"".join(row(ids[k]) for k in picks if k in ids)}</ul><p><a class="more" href="silent/">All {len(silent)} silent limits</a></p></section>
<section><h2>Numbers you may have read elsewhere</h2><p>Read on {day(CLAIMS_READ)} and compared with the newest version we tested. Some of these were right when they were written.</p><div class="scroll"><table class="wrong"><tr><th>Limit</th><th>They say</th><th class="n">We measured</th></tr>{table}</table></div></section>
<section id="programs"><h2>All programs</h2><div class="groups">{groups}</div></section>
<section id="agents"><h2>For AI agents and scripts</h2><p>Everything here is also plain data. No key, no sign-up.</p>
<ul class="links"><li><a href="llms.txt">llms.txt</a> <span>start here</span></li><li><a href="limits.json">limits.json</a> <span>everything</span></li><li><a href="llms-full.txt">llms-full.txt</a> <span>one line per limit</span></li><li><a href="api/index.json">api/index.json</a> <span>one file per program</span></li><li><a href="limits.csv">limits.csv</a> <span>for spreadsheets</span></li></ul>
<p>To let an AI agent look limits up itself, add this MCP server:</p><pre><code>npx -y github:NavjotSingh-ca/real-limits mcp</code></pre><p><a href="{REPO}#use-it-from-an-ai-agent">Setup for Claude, Cursor and others</a></p></section>
</div>
</main>
<script type="module" src="search.js"></script>
<script type="module" src="stack.js"></script>"""
    out("docs/index.html", page("Real Limits: how much software takes before it breaks", f"{meta['measurements']} tests of {meta['programs']} programs: the real default limits of nginx, Node.js, PostgreSQL, Chrome, PHP and more, with tested fixes.", body, "", "llms.txt", f'\n<script type="application/ld+json">{json.dumps(ld)}</script>'))
    small = [[i["program_name"], i["title"], slug(i["program"]) + "/#" + i["limit"], i["max"], i.get("tested_to"), i["unit"], i.get("what_happens", ""), int(i["silent"]), " ".join([i["program"], *ALIASES.get(i["program"], [])]).lower() + "|" + " ".join([i["limit"].replace("-", " "), i["search_words"], i.get("setting", ""), i["unit"]]).replace("|", " ") + "|" + (i["results"][0].get("past_it") or {}).get("further_on", "")] for i in limits]
    out("docs/search.json", json.dumps(small, ensure_ascii=False, separators=(",", ":")) + "\n")
    urls = ["", "silent/"] + [slug(p["id"]) + "/" for p in programs]
    out("docs/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{meta['measured_on']}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    out("docs/robots.txt", f"# People, search engines and AI crawlers are all welcome.\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    out("docs/404.html", page("Page not found", "This page does not exist.", f'<header class="top small"><nav class="bar"><a href="{SITE}/">Real Limits</a></nav><h1>This page does not exist</h1><p><a href="{SITE}/">Search all limits</a></p></header><main id="main"></main>', "").replace('href="style.css"', f'href="{SITE}/style.css"').replace('href="icon.svg"', f'href="{SITE}/icon.svg"').replace('href="overpass.woff2"', f'href="{SITE}/overpass.woff2"'))
    out("docs/.nojekyll", "")


def write_readme(limits, meta):
    """Fills in the parts of README.md that hold numbers."""
    ids = {i["id"]: i for i in limits}
    picks = PICKS
    said = lambda i: re.sub(r"^No error\. ", "", i["what_happens"])
    silent = "| Program | Limit | One step further |\n| --- | --- | --- |\n" + "\n".join(f"| {i['program_name']} | {i['title']}: **{amount(i)}** | {said(i)} |" for i in (ids[p] for p in picks if p in ids))
    example = {k: v for k, v in ids["nginx.header-size"].items() if k in ("id", "title", "counts", "unit", "version", "max", "silent", "what_happens", "setting", "fix", "url")}
    there, here, first = (compare.rows(os.path.join(ROOT, "data", d)) for d in ("github-run", "runs", "first-run"))
    both = [k for k in there if k in here and k in first and k[0] not in compare.OTHER_TEST]
    equal = sum(compare.same(here[k][1], there[k][1], first[k][1].get("max")) for k in both)
    parts = {"public": number(len(both)), "publicsame": number(equal), "programs": str(meta["programs"]), "twice": number(TWICE["all"]), "same": number(TWICE["all"] - TWICE["different"]), "different": number(TWICE["different"]), "silentcount": str(sum(i["silent"] for i in limits)), "warned": str(sum("warning" in i for i in limits)), "silent": f"\n{silent}\n", "example": f"\n```json\n{json.dumps(example, indent=2, ensure_ascii=False)}\n```\n"}
    path = os.path.join(ROOT, "README.md")
    text = open(path, encoding="utf-8").read()
    for name, value in parts.items():
        text, n = re.subn(rf"<!--{name}-->.*?<!--/-->", lambda m: f"<!--{name}-->{value}<!--/-->", text, flags=re.S)
        assert n == 1, name
    out("README.md", text)


def main():
    shutil.rmtree(DOCS, ignore_errors=True)
    os.makedirs(DOCS)
    limits = load()
    date = max(r["measured_on"] for i in limits for r in i["results"])
    meta, programs = write_data(limits, date)
    write_for_agents(limits, meta, programs)
    write_site(limits, meta, programs)
    write_readme(limits, meta)
    shutil.copy(os.path.join(ROOT, "data", "limits.schema.json"), os.path.join(DOCS, "limits.schema.json"))
    print(f"{meta['limits']} limits, {meta['measurements']} measurements, {meta['programs']} programs, {sum(i['silent'] for i in limits)} silent, {sum('fix' in i for i in limits)} fixes")


if __name__ == "__main__":
    main()
