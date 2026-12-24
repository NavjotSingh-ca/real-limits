"""Finds the exact point where a program stops accepting something.

A probe is a function: probe(n) -> (ok, detail) or (ok, detail, kind).
  ok      True if size n worked and nothing was lost or changed.
  detail  What was seen, in the program's own words where possible.
  kind    How it failed: "error", "silent", "disconnect", "crash" or "timeout".
"""

import glob
import json
import os
import platform
import re
import subprocess
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.environ.get("RUNS_DIR") or os.path.join(ROOT, "data", "runs")
WORK = tempfile.mkdtemp(prefix="reallimits-")
os.chmod(WORK, 0o755)


class Fail(Exception):
    """Raised inside a probe to report how it failed."""

    def __init__(self, detail, kind="error"):
        super().__init__(detail)
        self.detail, self.kind = str(detail), kind


def _call(probe, n):
    try:
        out = probe(n)
    except Fail as f:
        return False, f.detail, f.kind
    except subprocess.TimeoutExpired as t:
        return False, f"no answer after {t.timeout:.0f} seconds", "timeout"
    if out is None or out is True:
        return True, "", ""
    if out is False:
        return False, "", "error"
    ok, detail, *kind = out
    return bool(ok), str(detail), (kind[0] if kind else ("" if ok else "error"))


def find_max(probe, start=1, ceiling=1 << 20, repeat=2, wrap_check=True):
    """The largest n that works. Returns a dict; `max` is None if nothing failed up to the ceiling."""
    calls = 0

    def test(n):
        nonlocal calls
        calls += 1
        return _call(probe, n)

    ok, detail, _ = test(start)
    if not ok:
        raise RuntimeError(f"already fails at {start}: {detail[:300]}")
    good, bad = start, None
    step = max(1, start)
    while bad is None:
        if good >= ceiling:
            break
        n = min(ceiling, good + step)
        step *= 2
        ok, detail, kind = test(n)
        if ok:
            good = n
        else:
            bad = n
    if bad is None:
        return {"max": None, "tested_to": ceiling, "calls": calls}
    while bad - good > 1:
        mid = (good + bad) // 2
        ok, _, _ = test(mid)
        if ok:
            good = mid
        else:
            bad = mid
    # Both sides of the edge, again, so one lucky or unlucky call can't decide the number.
    for _ in range(repeat):
        ok, detail, _ = test(good)
        if not ok:
            raise RuntimeError(f"unstable: {good} worked, then failed: {detail[:200]}")
        ok, detail, kind = test(bad)
        if ok:
            raise RuntimeError(f"unstable: {bad} failed, then worked")
    out = {"max": good, "over": {"kind": kind or "error", "detail": tidy(detail)}, "calls": calls}
    if wrap_check:
        # A limit should not go away again further up.
        for n in sorted({bad + good // 7 + 1, good * 2 + 3}):
            if n > ceiling:
                continue
            ok, detail, kind = test(n)
            if ok:
                out["note"] = f"Not a clean edge: {n} works again."
            elif (kind or "error") != out["over"]["kind"]:
                # What happens one step over is not always what happens far over.
                out["far_over"] = {"at": n, "kind": kind or "error", "detail": tidy(detail)}
        out["calls"] = calls
    return out


def tidy(text, limit=240):
    text = " ".join(str(text).replace("\x00", "").replace(WORK, "…").split())
    text = re.sub(r"/tmp/reallimits-[a-z0-9_]+", "…", text)
    text = re.sub(r"(.)\1{20,}", r"\1\1\1…", text)  # our own filler
    return text if len(text) <= limit else text[: limit - 1] + "…"


class Recorder:
    """Collects the results of one probe file and saves them to data/runs/<name>.json."""

    def __init__(self, name):
        self.name, self.rows, self.errors, self.old = name, [], [], None
        self.only = [s for s in os.environ.get("ONLY", "").split(",") if s]
        self.path = os.path.join(RUNS, name + ".json")

    def wanted(self, limit_id):
        return not self.only or any(s in limit_id for s in self.only)

    def done(self, limit_id, version, source):
        """RESUME=1 skips what the results file already has, to carry on after a run was cut short."""
        if not os.environ.get("RESUME") or not os.path.exists(self.path):
            return False
        return any((r["id"], r["version"], r["source"]) == (limit_id, version, source) for r in json.load(open(self.path))["results"])

    def add(self, limit_id, version, source, result):
        if not re.fullmatch(r"(?:[a-z]+ )?\d[\w.+~:-]{0,60}", version):  # it is not installed, so whatever was seen is not a limit
            self.errors.append({"id": limit_id, "error": f"no version: {version!r}"})
            return
        row = {"id": limit_id, "version": version, "source": source, **result}
        if getattr(version, "package", None):
            row["package"] = version.package
        self.rows = [r for r in self.rows if (r["id"], r["version"], r["source"]) != (limit_id, version, source)]
        self.rows.append(row)
        over = row.get("over", {})
        shown = row["max"] if row.get("max") is not None else f">= {row.get('tested_to')}"
        print(f"{limit_id:44} {version:18} {shown!s:>14}  {over.get('kind', ''):10} {over.get('detail', '')[:90]}", flush=True)
        self.save(quiet=True)

    def measure(self, limit_id, version, source, probe, **how):
        if not self.wanted(limit_id) or self.done(limit_id, version, source):
            return None
        if version in ("", "missing"):
            self.errors.append({"id": limit_id, "error": "not installed"})
            return None
        started = time.time()
        try:
            try:
                result = find_max(probe, **how)
            except RuntimeError as error:
                if "unstable" not in str(error):
                    raise
                # The edge moves between runs. Count a size as working only if it works 8 times out of 8.
                def strict(n):
                    for _ in range(8):
                        out = _call(probe, n)
                        if not out[0]:
                            raise Fail(out[1], out[2])
                    return True
                result = find_max(strict, **{**how, "repeat": 0, "wrap_check": False})
                result["fuzzy"] = True
        except Exception as error:  # A broken probe must not hide the others.
            self.errors.append({"id": limit_id, "version": version, "error": str(error)})
            print(f"{limit_id:44} {version:18} ERROR {error}", flush=True)
            if os.environ.get("TRACE"):
                traceback.print_exc()
            return None
        result["seconds"] = round(time.time() - started, 1)
        self.add(limit_id, version, source, result)
        return result

    def save(self, quiet=False):
        """Writes after every result, so a run that is cut short loses nothing. FRESH=1 forgets older results first."""
        os.makedirs(RUNS, exist_ok=True)
        if self.old is None:
            keep = os.path.exists(self.path) and not os.environ.get("FRESH")
            self.old = json.load(open(self.path))["results"] if keep else []
        key = lambda r: (r["id"], r["version"], r["source"])
        new = {key(r) for r in self.rows}
        rows = [r for r in self.old if key(r) not in new] + self.rows
        for r in self.rows:
            r.setdefault("measured_on", time.strftime("%Y-%m-%d"))
        with open(self.path + ".tmp", "w") as f:
            json.dump({"machine": f"{platform.system()} {platform.release()} {platform.machine()}",
                       "results": sorted(rows, key=lambda r: (r["id"], r["source"], r["version"]))}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        os.replace(self.path + ".tmp", self.path)
        if not quiet:
            print(f"saved {len(rows)} results, {len(self.errors)} errors -> {os.path.relpath(self.path, ROOT)}")


# ---- versions --------------------------------------------------------------------------------

class Version(str):
    """A version that remembers the exact package it came from. Ubuntu's own patches can change a limit."""
    package = None


def optional(otherwise="missing"):
    """The monthly run (LATEST=1) installs whatever is newest, with nobody looking. A program that is not there then must not stop the others."""
    def wrap(f):
        def inner(*args, **kw):
            try:
                return f(*args, **kw)
            except Exception as error:
                if not os.environ.get("LATEST"):
                    raise
                print(f"NOT THERE: {f.__name__} {args}: {str(error)[:300]}", flush=True)
                return otherwise
        return inner
    return wrap


@optional()
def said_version(*cmd):
    """The version a program gives itself."""
    return Version(run(list(cmd)).stdout.split("\n")[0].strip().lstrip("v"))


@optional()
def ubuntu(package):
    full = subprocess.run(["dpkg-query", "-W", "-f=${Version}", package], capture_output=True, text=True, check=True).stdout
    v = Version(re.match(r"(?:\d+:)?([\d.]+)", full).group(1))
    v.package = full
    return v


@optional()
def forge(env, package):
    """The version of a conda-forge package in one of the environments."""
    for path in glob.glob(f"{MM}/{env}/conda-meta/{package}-*.json"):
        meta = json.load(open(path))
        if meta["name"] == package:
            return Version(meta["version"])
    raise RuntimeError(f"{package} is not installed in {env}")


# ---- processes -------------------------------------------------------------------------------

MM = "/opt/mm/root/envs"


def conda(env, program):
    return f"{MM}/{env}/bin/{program}"


def run(cmd, **kw):
    kw.setdefault("timeout", 120)
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def write(name, text, mode=0o644):
    path = os.path.join(WORK, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)
    return path


def wait_until(ready, seconds=30, every=0.1):
    end = time.time() + seconds
    while time.time() < end:
        try:
            if ready():
                return True
        except Exception:
            pass
        time.sleep(every)
    return False
