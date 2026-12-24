"""Chromium and Firefox, headless, with a fresh profile."""

import glob
import json
import os
import sys
import threading
import time
from urllib.parse import parse_qs, urlsplit

from core import MM, WORK, Fail, Recorder
from wire import HOST, Origin

LOCK = threading.Lock()
HANGING = {"now": 0, "most": 0}
ARRIVED = []


def chromium():
    """The browser that Playwright installed."""
    found = sorted(glob.glob(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers") + "/chromium-*/chrome-linux*/chrome"))
    return os.environ.get("CHROMIUM") or found[-1]


class Site(Origin):
    @staticmethod
    def _answer(conn, target, low, headers, body):
        u = urlsplit(target if len(target) < 5000 else target[:5000])
        q, extra, status, kind = parse_qs(u.query), "", "200 OK", "application/json"
        parts = u.path.split("/")
        out = json.dumps({"url": len(target), "cookie": low.get("cookie", "") if len(low.get("cookie", "")) < 200000 else "", "x": len(low.get("x-test", "")), "body": body})
        if parts[1] == "page":
            out, kind = "<!doctype html><title>t</title><body></body>", "text/html"
        elif parts[1] == "set":
            extra = f"Set-Cookie: c={'a' * (int(parts[2]) - 1)}; Path=/\r\n"
        elif parts[1] == "beacon":
            ARRIVED.append(body)
        elif parts[1] == "resp-header":
            extra = f"X-Big: {'a' * int(parts[2])}\r\n"
        elif parts[1] == "redirect":
            n = int(parts[2])
            if n:
                status, extra = "302 Found", f"Location: /redirect/{n - 1}\r\n"
            else:
                out = '{"done": true}'
        elif parts[1] == "hang":
            with LOCK:
                HANGING["now"] += 1
                HANGING["most"] = max(HANGING["most"], HANGING["now"])
            time.sleep(2)
            with LOCK:
                HANGING["now"] -= 1
        data = out.encode()
        conn.sendall(f"HTTP/1.1 {status}\r\nContent-Type: {kind}\r\nCache-Control: no-store\r\n{extra}Content-Length: {len(data)}\r\n\r\n".encode() + data)


SITE = Site()
BASE = f"http://{HOST}:{SITE.port}"


class Chromium:
    key, source = "chromium", "playwright"

    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        # Playwright switches off two protections that real users have. Leave them on.
        self.b = self.pw.chromium.launch(executable_path=chromium(), args=["--no-sandbox", "--headless=new"], ignore_default_args=["--disable-ipc-flooding-protection", "--disable-back-forward-cache"])
        self.version = self.b.version
        self.ctx = None
        self.fresh()

    def fresh(self):
        if self.ctx:
            self.ctx.close()
        self.ctx = self.b.new_context()
        self.page = self.ctx.new_page()
        self.page.set_default_timeout(90000)
        self.page.goto(BASE + "/page")

    def js(self, source, arg=None):
        try:
            return self.page.evaluate(source, arg)
        except Exception as e:
            text = str(e).split("\n")[0].replace("Page.evaluate: ", "")
            if "crashed" in text or "closed" in text:
                self.fresh()
                raise Fail(text, "crash")
            raise Fail(text)

    def goto(self, url):
        try:
            r = self.page.goto(url)
            return r.json() if r else None
        except Exception as e:
            text = str(e).split("\n")[0].split(" at http")[0]
            self.fresh()
            raise Fail(text[:200])

    def cookies(self):
        return {c["name"]: c.get("expires") for c in self.ctx.cookies()}

    def close(self):
        self.b.close()
        self.pw.stop()


class Firefox:
    key, source = "firefox", "conda-forge"

    def __init__(self):
        from selenium import webdriver
        from selenium.webdriver.firefox.service import Service
        self.wd = webdriver
        o = webdriver.FirefoxOptions()
        o.add_argument("-headless")
        o.set_preference("devtools.jsonview.enabled", False)
        o.binary_location = f"{MM}/firefox/bin/firefox"
        os.environ["HOME"] = WORK
        self.d = webdriver.Firefox(options=o, service=Service(f"{MM}/firefox/bin/geckodriver", log_output=f"{WORK}/gecko.log"))
        self.d.set_script_timeout(120)
        self.d.set_page_load_timeout(60)
        self.version = self.d.capabilities["browserVersion"]
        self.fresh()

    def fresh(self):
        self.d.get(BASE + "/page")
        self.d.delete_all_cookies()
        self.d.execute_script("localStorage.clear(); sessionStorage.clear()")
        self.d.get(BASE + "/page")

    def js(self, source, arg=None):
        # A <script> in the page, not the driver's sandbox, so page limits apply.
        r = self.d.execute_async_script(
            """const done = arguments[arguments.length - 1];
               try { Promise.resolve(window.eval('(' + arguments[0] + ')')(arguments[1])).then(v => done({ v }), e => done({ e: String(e) })); }
               catch (e) { done({ e: String(e) }); }""", source, arg)
        if "e" in r:
            raise Fail(r["e"])
        return r.get("v")

    def goto(self, url):
        try:
            self.d.get(url)
            return json.loads(self.d.execute_script("return document.body.textContent.match(/\\{.*\\}/s)?.[0] ?? document.querySelector('pre')?.textContent"))
        except Exception as e:
            text = str(e).split("\n")[0]
            self.d.get(BASE + "/page")
            raise Fail(text[:200])

    def cookies(self):
        return {c["name"]: c.get("expiry") for c in self.d.get_cookies()}

    def close(self):
        self.d.quit()


def measure(rec, b):
    m = lambda name, probe, **how: rec.measure(f"{b.key}.{name}", b.version, b.source, probe, **how)

    def once(name, f):
        """For limits that show themselves in one go: f() returns (max, kind, detail) or (None, tested_to)."""
        if not rec.wanted(f"{b.key}.{name}"):
            return
        try:
            b.fresh()
            r = f()
            rec.add(f"{b.key}.{name}", b.version, b.source, {"max": r[0], "over": {"kind": r[1], "detail": r[2]}} if len(r) == 3 else {"max": None, "tested_to": r[1]})
        except Exception as e:
            rec.errors.append({"id": f"{b.key}.{name}", "error": str(e)})
            print(b.key, name, "ERROR", str(e)[:300], flush=True)

    # Cookies
    def set_cookie(n):
        b.js("() => { document.cookie = 'c=; max-age=0; path=/'; }")
        b.js("async (n) => { await fetch('/set/' + n) }", n)
        got = b.js("async () => (await (await fetch('/echo')).json()).cookie")
        size = max((len(p.strip()) - 1 for p in got.split(";") if p.strip().startswith("c=")), default=0)
        return size == n, "no error: the cookie was not saved", "silent"
    m("cookie-size", set_cookie, start=2, ceiling=100000)

    def cookie_path(n):
        b.fresh()
        r = b.js("""async (n) => { const p = '/' + 'a'.repeat(n - 1); document.cookie = 'p=1; path=' + p;
            const has = async (u) => (await (await fetch(u)).json()).cookie.includes('p=1'); return [await has('/echo'), await has(p + '/x')]; }""", n)
        if r == [True, True]:
            return False, "no error: the path was ignored, so the cookie went to the whole site", "silent"
        return r == [False, True], f"no error: the cookie was not saved {r}", "silent"
    m("cookie-path-length", cookie_path, start=2, ceiling=4000)

    def cookie_count(n):
        b.fresh()
        # Counted from what the server receives, which is what matters.
        kept = b.js("async (n) => { for (let i = 0; i < n; i++) document.cookie = 'k' + i + '=1; path=/'; await new Promise(r => setTimeout(r, 200)); return (await (await fetch('/echo')).json()).cookie.split('; ').length; }", n)
        return kept == n, f"no error: only {kept} of {n} cookies were kept", "silent"
    m("cookies-per-site", cookie_count, ceiling=2000)

    def cookie_age(n):
        b.fresh()
        b.js("(n) => { document.cookie = 'age=1; path=/; max-age=' + n * 86400; }", n)
        left = (b.cookies().get("age", 0) - time.time()) / 86400
        return abs(left - n) < 0.5, f"no error: it was shortened to {left:.0f} days", "silent"
    m("cookie-lifetime-days", cookie_age, ceiling=5000)

    # Storage
    for store in ("localStorage", "sessionStorage"):
        m(f"{store.lower()}-characters", lambda n, store=store: b.js("([s, n]) => { const w = window[s]; w.clear(); w.setItem('k', 'a'.repeat(n - 1)); const ok = w.getItem('k').length === n - 1; w.clear(); return ok; }", [store, n]), start=2, ceiling=1 << 26)

    # Network
    def fetched(source, check):
        def probe(n):
            r = b.js(source, n)
            return check(r, n)
        return probe
    m("fetch-url-length", fetched("async (n) => (await (await fetch('/' + 'a'.repeat(n - location.origin.length - 1))).json()).url", lambda r, n: r == n - len(BASE)), start=100, ceiling=1 << 25)
    m("page-url-length", lambda n: (b.goto(BASE + "/" + "a" * (n - len(BASE) - 1)) or {}).get("url") == n - len(BASE), start=100, ceiling=1 << 23)
    b.fresh()
    m("fetch-request-header-size", fetched("async (n) => (await (await fetch('/echo', { headers: { 'X-Test': 'a'.repeat(n) } })).json()).x", lambda r, n: r == n), ceiling=1 << 25)
    m("fetch-response-header-size", fetched("async (n) => (await fetch('/resp-header/' + n)).headers.get('x-big').length", lambda r, n: r == n), ceiling=1 << 23)
    m("fetch-redirects", fetched("async (n) => (await (await fetch('/redirect/' + n)).json()).done", lambda r, n: r is True), ceiling=200)
    m("page-redirects", lambda n: (b.goto(f"{BASE}/redirect/{n}") or {}).get("done") is True, ceiling=200)
    b.fresh()

    def beacon(n):
        ARRIVED.clear()
        if not b.js("(n) => navigator.sendBeacon('/beacon', 'a'.repeat(n))", n):
            return False, "sendBeacon() returns false and sends nothing"
        for _ in range(100):
            if ARRIVED:
                break
            time.sleep(0.05)
        return ARRIVED[:1] == [n], f"no error: returned true, but the server got {ARRIVED[:1] or 'nothing'}", "silent"
    m("send-beacon-size", beacon, ceiling=1 << 24)
    m("fetch-keepalive-body-size", fetched("async (n) => (await (await fetch('/echo', { method: 'POST', keepalive: true, body: 'a'.repeat(n) })).json()).body", lambda r, n: r == n), ceiling=1 << 24)

    def parallel():
        HANGING.update(now=0, most=0)
        b.js("async () => { await Promise.all(Array.from({ length: 30 }, (_, i) => fetch('/hang?' + i))); }")
        return HANGING["most"], "timeout", "no error: further requests wait in a queue"
    once("connections-per-host", parallel)

    def sockets():
        import asyncio
        import websockets
        port = {}

        def serve():
            async def main():
                async with websockets.serve(lambda ws: ws.wait_closed(), HOST, 0, max_size=None) as s:
                    port["p"] = s.sockets[0].getsockname()[1]
                    await asyncio.Future()
            asyncio.run(main())
        threading.Thread(target=serve, daemon=True).start()
        while "p" not in port:
            time.sleep(0.05)
        got = b.js("""async (p) => { const all = []; for (let i = 0; i < 1200; i++) { try { all.push(new WebSocket('ws://127.0.0.1:' + p)); } catch (e) { break; } }
            let last = -1; for (let i = 0; i < 40; i++) { await new Promise(r => setTimeout(r, 500)); const n = all.filter(w => w.readyState === 1).length; if (n === last && n > 0) break; last = n; }
            const n = all.filter(w => w.readyState === 1).length; const closed = all.filter(w => w.readyState === 3).length; all.forEach(w => w.close()); return [n, closed, all.length]; }""", port["p"])
        if got[0] == 1200:
            return None, 1200
        return got[0], "error" if got[1] else "timeout", f"{got[1]} of {got[2]} sockets failed to open" if got[1] else "further sockets wait"
    once("websockets-per-host", sockets)

    def timing():
        got = b.js("async () => { for (let i = 0; i < 400; i++) await (await fetch('/echo?' + i)).text(); await new Promise(r => setTimeout(r, 500)); return performance.getEntriesByType('resource').length; }")
        return got, "silent", "no error: later requests are not recorded"
    once("resource-timing-entries", timing)

    # Page and history
    once("history-entries", lambda: (b.js("async () => { for (let i = 0; i < 90; i++) { history.pushState(i, '', '#' + i); await new Promise(r => setTimeout(r, 60)); } return history.length; }"), "silent", "no error: the oldest entry is forgotten"))

    b.fresh()
    def dom(n):
        r = b.js("(n) => { const d = document.createElement('div'); d.innerHTML = '<div>'.repeat(n); let k = 0, e = d; while (e = e.firstElementChild) k++; return k; }", n)
        return r == n, f"no error: only {r} levels were nested, the rest became siblings", "silent"
    m("html-nesting-depth", dom, ceiling=100000)

    def iframes():
        got = b.js("(n) => { let ok = 0; for (let i = 0; i < n; i++) { const f = document.createElement('iframe'); document.body.append(f); if (f.contentWindow) ok++; } return ok; }", 1300)
        return (None, 1300) if got == 1300 else (got, "silent", "no error: the iframe has no window")
    once("iframes-per-page", iframes)
    def tallest():
        got = b.js("() => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;height:1000000000px'; document.body.append(d); const h = d.getBoundingClientRect().height; d.remove(); return Math.floor(h); }")
        return got, "silent", "no error: anything taller is drawn at this height"
    if b.key == "chromium":
        once("element-height-px", tallest)
    else:
        m("element-height-px", fetched("(n) => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;height:' + n + 'px'; document.body.append(d); const h = d.getBoundingClientRect().height; d.remove(); return h; }",
                                       lambda r, n: (abs(r - n) <= 2, f"no error: it is drawn {r:.0f}px tall", "silent")), ceiling=1 << 30)
    m("z-index", fetched("(n) => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;z-index:' + n; document.body.append(d); const z = +getComputedStyle(d).zIndex; d.remove(); return z; }",
                         lambda r, n: (r == n, f"no error: it becomes {r}", "silent")), start=1 << 20, ceiling=1 << 40)

    canvas = """([w, h]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); if (!x) return 'no context'; x.fillStyle = 'rgb(9,9,9)'; x.fillRect(w - 1, h - 1, 1, 1);
        const v = x.getImageData(w - 1, h - 1, 1, 1).data[0]; c.width = c.height = 1; return v === 9 ? 'ok' : 'blank'; }"""
    m("canvas-width", lambda n: (b.js(canvas, [n, 1]) == "ok", "no error: the canvas stays blank", "silent"), ceiling=1 << 18)
    m("canvas-height", lambda n: (b.js(canvas, [1, n]) == "ok", "no error: the canvas stays blank", "silent"), ceiling=1 << 18)
    m("canvas-square-side", lambda n: (b.js(canvas, [n, n]) == "ok", "no error: the canvas stays blank", "silent"), start=1024, ceiling=24000, repeat=1, wrap_check=False)

    # JavaScript
    m("settimeout-delay-ms", fetched("(n) => new Promise(r => { let fired = false; const t = setTimeout(() => { fired = true; }, n); setTimeout(() => { clearTimeout(t); r(fired); }, 60); })",
                                     lambda r, n: (r is False, "no error: it fires immediately", "silent")), start=100000, ceiling=1 << 40)
    m("string-length", fetched("(n) => 'a'.repeat(n).length", lambda r, n: r == n), start=1 << 20, ceiling=1 << 32)
    m("get-random-values-bytes", fetched("(n) => crypto.getRandomValues(new Uint8Array(n)).length", lambda r, n: r == n), ceiling=1 << 20)
    m("spread-arguments", fetched("(n) => Math.max(...new Array(n).fill(1))", lambda r, n: r == 1), ceiling=1 << 22)
    m("bigint-bits", fetched("(n) => (1n << BigInt(n - 1)) > 0n", lambda r, n: r is True), start=1024, ceiling=1 << 33, repeat=1, wrap_check=False)
    once("call-depth", lambda: (b.js("() => { let n = 0; const f = () => { n++; f(); }; try { f(); } catch (e) {} return n; }"), "error", b.js("() => { const f = () => f(); try { f(); } catch (e) { return String(e); } }")))
    once("map-entries", lambda: tuple(b.js("() => { const m = new Map(); let i = 0; try { for (; i < 40000000; i++) m.set(i, 0); } catch (e) { return [i, 'error', String(e)]; } return [null, i]; }")))
    m("json-parse-nesting", fetched("(n) => { JSON.parse('['.repeat(n) + ']'.repeat(n)); return true; }", lambda r, n: r is True), ceiling=1 << 22, repeat=1, wrap_check=False)

    # Last, because it uses up the browser's allowance for a while.
    def rate():
        got = b.js("""async () => { let ok = 0; for (let i = 0; i < 1500; i++) { try { history.pushState(i, '', '#r' + i); if (location.hash === '#r' + i) ok++; else break; } catch (e) { return [ok, String(e)]; } } return [ok, '']; }""")
        if got[0] >= 1500:
            return None, 1500
        return got[0], "error" if got[1] else "silent", got[1] or "no error in the script: the call does nothing"
    once("pushstate-calls-in-a-burst", rate)



if __name__ == "__main__":
    rec = Recorder("browsers")
    for kind in (Chromium, Firefox):
        if sys.argv[1:] and kind.key not in sys.argv[1:]:
            continue
        try:
            b = kind()
        except Exception as error:
            print("START FAILED", kind.key, str(error)[-700:])
            rec.errors.append({"id": kind.key, "error": str(error)})
            continue
        try:
            measure(rec, b)
        except Exception as error:
            print("STOPPED", kind.key, str(error)[-700:])
            rec.errors.append({"id": kind.key, "error": str(error)})
        finally:
            b.close()
    rec.save()
