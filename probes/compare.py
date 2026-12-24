#!/usr/bin/env python3
"""Compares a new set of results with the published ones.

    python3 probes/compare.py out            prints what is the same, different, new and missing
    python3 probes/compare.py out --add      also adds versions that were not measured before to data/runs

A number for a version that is already published is never changed by this. A person decides about those.
"""

import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMES = ("keepalive-idle", "slow-request-headers", "app-response-wait", "wait-for-response", "login-seconds", "idle-seconds")
# The published number comes from a better test than the first runs had, so there is nothing to compare with.
OTHER_TEST = ("haproxy.keepalive-idle", "haproxy.slow-request-headers", "haproxy.app-response-wait")
# These depend on free stack space or on chance, so they are never exactly the same twice.
LOOSE = ("call-depth", "spread-arguments", "recursion-depth", "all-arguments-bytes")


def rows(folder):
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        name = os.path.basename(path)
        if name in ("fixes.json", "crosscheck.json"):
            continue
        for r in json.load(open(path, encoding="utf-8"))["results"]:
            out[r["id"], r["version"], r["source"]] = (name, r)
    return out


def show(r):
    return f"none up to {r['tested_to']:,}" if r.get("max") is None else f"{r['max']:,}"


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


def main():
    new, old, first = rows(sys.argv[1]), rows(os.path.join(ROOT, "data", "runs")), rows(os.path.join(ROOT, "data", "first-run"))
    newest = {}
    for (i, v, s), (_, r) in old.items():
        newest.setdefault((i, s), []).append(r)
    equal, different, versions = [], [], []
    for key, (name, r) in new.items():
        if key in old:
            before = old[key][1]
            (equal if same(before, r, first[key][1].get("max") if key in first else None) else different).append((key, before, r))
        else:
            others = newest.get((key[0], key[2]), [])
            closest = max(others, key=lambda o: [int(x) for x in "".join(c if c.isdigit() else " " for c in o["version"]).split()]) if others else None
            versions.append((key, closest, r, name))
    changed = [v for v in versions if v[1] is None or not same(v[1], v[2])]
    print(f"**{len(new):,} numbers measured.** Compared with the published ones: {len(equal):,} the same, {len(different):,} different. {len(versions):,} are for versions that were not measured before, and {len(changed):,} of those have another limit than the version before.\n")
    if different:
        print("### Different for the same version\n\n| Limit | Version | Published | Now | What happened now |\n| --- | --- | --- | --- | --- |")
        for (i, v, s), a, b in different:
            print(f"| `{i}` | {v} ({s}) | {show(a)} | {show(b)} | {b.get('over', {}).get('detail', '')[:90].replace('|', '/')} |")
        print()
    if changed:
        print("### Another limit in a new version\n\n| Limit | Version | Limit before | Limit now |\n| --- | --- | --- | --- |")
        for (i, v, s), a, b, _ in changed:
            print(f"| `{i}` | {v} ({s}) | {show(a) + ' in ' + a['version'] if a else 'not measured'} | {show(b)} |")
        print()
    here = {(i, s) for i, _, s in new}
    missing = sorted({i for i, _, s in old if (i, s) not in here})
    if missing:
        print(f"### Not measured this time\n\n{', '.join(f'`{i}`' for i in missing[:80])}{f' and {len(missing) - 80} more' if len(missing) > 80 else ''}\n")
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
            f.write(f"total={len(new)}\nsame={len(equal)}\ndifferent={len(different)}\nversions={len(versions)}\nmissing={len(missing)}\n")


if __name__ == "__main__":
    main()
