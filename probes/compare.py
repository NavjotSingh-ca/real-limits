#!/usr/bin/env python3
"""Compares a new set of results with the published ones.

    python3 probes/compare.py out              prints what is the same, different, new and missing
    python3 probes/compare.py out --changed    prints only the limits with another number, to measure those once more
    python3 probes/compare.py out --add        also adds versions that were not measured before to data/runs

out/again/ holds the second measurement of the numbers that had changed. A changed number that did not come out the
same twice is listed, but not added. A number for a version that is already published is never changed by this.
A person decides about those.
"""

import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMES = ("keepalive-idle", "slow-request-headers", "app-response-wait", "wait-for-response", "login-seconds", "idle-seconds")
# The published number comes from a better test than the first runs had, so there is nothing to compare with.
OTHER_TEST = ("haproxy.keepalive-idle", "haproxy.slow-request-headers", "haproxy.app-response-wait")
# These depend on free stack space or on chance, so they are never exactly the same twice.
LOOSE = ("call-depth", "spread-arguments", "recursion-depth", "all-arguments-bytes")
FILE, VERSION, SOURCE = re.compile(r"[a-z_]{1,40}\.json"), re.compile(r"(?:[a-z]+ )?\d[\w.+~:-]{0,60}"), re.compile(r"[\w. -]{1,40}")


def rows(folder):
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        name = os.path.basename(path)
        if name in ("fixes.json", "crosscheck.json"):
            continue
        for r in json.load(open(path, encoding="utf-8"))["results"]:
            out[r["id"], r["version"], r["source"]] = (name, r)
    return out


def usable(name, r):
    """New results come from a computer that installed hundreds of packages from the internet, so check their form."""
    size = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x < 1 << 63
    return bool(FILE.fullmatch(name) and VERSION.fullmatch(str(r["version"])) and SOURCE.fullmatch(str(r["source"]))
                and (size(r.get("tested_to")) if r.get("max") is None else size(r["max"]) and isinstance(r.get("over"), dict) and isinstance(r["over"].get("detail"), str) and r["over"].get("kind") in ("error", "silent", "disconnect", "crash", "timeout")))


def show(r):
    return f"none up to {r['tested_to']:,}" if r.get("max") is None else f"{r['max']:,}"


def code(text, most=90):
    """Text from a program, so that GitHub shows it as it is and nobody's name in it sends a notification."""
    text = " ".join(re.sub(r"[`|]", "'", str(text)).split())[:most]
    return f"`{text}`" if text else ""


def same(a, b, other=None):
    """`other` is the published first run: anything between the two published runs counts as the same."""
    x, y, key = a.get("max"), b.get("max"), a["id"].split(".")[-1]
    if x is None or y is None:
        return x is y
    low, high = min(x, other if other is not None else x), max(x, other if other is not None else x)
    room = 1.6 if key in TIMES else high * 0.5 if key in LOOSE else (high - low) * 0.5 + (0.1 * high if a.get("fuzzy") or b.get("fuzzy") else 0)
    if key == "slow-request-headers" and a["id"].startswith("node."):
        room = 30  # Node looks every 30 seconds
    return low - room <= y <= high + room


def order(version):
    return [int(x) for x in re.findall(r"\d+", version)]


def main():
    folder = sys.argv[1]
    new, again, old, first = rows(folder), rows(os.path.join(folder, "again")), rows(os.path.join(ROOT, "data", "runs")), rows(os.path.join(ROOT, "data", "first-run"))
    odd = [k for k, (name, r) in new.items() if not usable(name, r)]
    new, again = {k: v for k, v in new.items() if k not in odd}, {k: v for k, v in again.items() if usable(*v)}
    newest = {}
    for (i, v, s), (_, r) in old.items():
        newest.setdefault((i, s), []).append(r)
    equal, different, versions, unsure = [], [], [], []
    for key, (name, r) in new.items():
        if key in old:
            before, other = old[key][1], first[key][1].get("max") if key in first and key[0] not in OTHER_TEST else None
        else:
            others = newest.get((key[0], key[2]), [])
            before, other = max(others, key=lambda o: order(o["version"])) if others else None, None
        if before and same(before, r, other):
            (equal if key in old else versions).append((key, before, r, name))
        elif key in again and not same(r, again[key][1]):
            unsure.append((key, before, r, again[key][1]))
        else:
            (different if key in old else versions).append((key, before, r, name))
    changed = [v for v in versions if v[1] is None or not same(v[1], v[2])]
    if "--changed" in sys.argv:
        print(",".join(sorted({k[0] for k, *_ in [*different, *changed]})))
        return
    print(f"**{len(new):,} numbers measured.** Compared with the published ones: {len(equal):,} the same, {len(different):,} different. {len(versions):,} are for versions that were not measured before, and {len(changed):,} of those have another limit than the version before.\n")
    if changed:
        print("### Another limit in a new version\n\n| Limit | Version | Limit before | Limit now | What happens now |\n| --- | --- | --- | --- | --- |")
        for (i, v, s), a, b, _ in changed:
            print(f"| `{i}` | {v} ({s}) | {show(a) + ' in ' + a['version'] if a else 'not measured'} | {show(b)} | {code(b.get('over', {}).get('detail', ''))} |")
        print()
    if different:
        print("### Different for the same version\n\nThese are not changed. If one is there month after month, measure it by hand.\n\n| Limit | Version | Published | Now | What happened now |\n| --- | --- | --- | --- | --- |")
        for (i, v, s), a, b, _ in different:
            print(f"| `{i}` | {v} ({s}) | {show(a)} | {show(b)} | {code(b.get('over', {}).get('detail', ''))} |")
        print()
    if unsure:
        print("### Measured twice, with two answers\n\nThese are not added.\n\n| Limit | Version | Published | First | Second |\n| --- | --- | --- | --- | --- |")
        for (i, v, s), a, b, c in unsure:
            print(f"| `{i}` | {v} ({s}) | {show(a) if a else 'not measured'} | {show(b)} | {show(c)} |")
        print()
    here = {(i, s) for i, _, s in new}
    missing = sorted({i for i, _, s in old if (i, s) not in here})
    if missing:
        print(f"### Not measured this time\n\n{', '.join(f'`{i}`' for i in missing[:80])}{f' and {len(missing) - 80} more' if len(missing) > 80 else ''}\n")
    if odd:
        print(f"### Left out\n\n{len(odd)} results did not have the form of a result.\n")
    if "--add" in sys.argv:
        for name in {v[3] for v in versions}:
            path = os.path.join(ROOT, "data", "runs", name)
            data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"machine": "", "results": []}
            data["results"] = sorted(data["results"] + [v[2] for v in versions if v[3] == name], key=lambda r: (r["id"], r["source"], r["version"]))
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1, ensure_ascii=False)
                f.write("\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"total={len(new)}\nsame={len(equal)}\ndifferent={len(different)}\nversions={len(versions)}\nchanged={len(changed)}\nunsure={len(unsure)}\nmissing={len(missing)}\n")


if __name__ == "__main__":
    main()
