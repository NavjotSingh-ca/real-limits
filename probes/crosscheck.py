"""A second opinion on the web server numbers.

The main run sends each request in one go. Real clients on slow networks send small pieces, and some servers
only check their limit when a new piece arrives. This sends the same requests in 1,000 byte pieces, right at
the edge, and lists every number that comes out differently.
"""

import json
import os
import sys

import http_apps
import http_proxies as hp
import wire
from core import RUNS, _call, find_max

known = {}
for f in ("http_proxies", "http_apps"):
    for r in json.load(open(os.path.join(RUNS, f + ".json")))["results"]:
        known[r["id"], r["version"]] = r
wire.PIECE = 1000
out = {}
for key, version, source, command in hp.catalogue() + http_apps.catalogue():
    if sys.argv[1:] and key not in sys.argv[1:]:
        continue
    try:
        s = hp.Server(key, version, source, command)
    except Exception as e:
        print("START FAILED", key, str(e)[-200:])
        continue
    for name, make, start in (("url-length", hp.url_probe, 1), ("header-size", hp.header_probe, 1), ("headers-total", hp.total_probe, 100), ("header-count", hp.count_probe, 2)):
        r = known.get((f"{key}.{name}", version))
        if not r or r.get("max") is None:
            continue
        probe = make(s)
        same = _call(probe, r["max"])[0] and not _call(probe, r["max"] + 1)[0]
        if same:
            print("same ", key, version, name, r["max"], flush=True)
            continue
        try:
            got = find_max(probe, start=start, ceiling=1 << 21 if name != "header-count" else 20000, repeat=1, wrap_check=False)["max"]
        except RuntimeError as e:
            got = str(e)
        print("DIFFERENT", key, version, name, "one go:", r["max"], "in pieces:", got, flush=True)
        out[f"{key}.{name}|{version}"] = {"one_go": r["max"], "in_pieces": got}
    s.stop()
path = os.path.join(RUNS, "crosscheck.json")
if sys.argv[1:] and os.path.exists(path):  # only some servers were asked for: keep the others
    out = {**{k: v for k, v in json.load(open(path)).items() if k.split(".")[0] not in sys.argv[1:]}, **out}
json.dump(out, open(path, "w"), indent=1)
