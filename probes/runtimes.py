"""Limits inside programming languages: JavaScript runtimes, Python, PHP, Go, Java and Ruby."""

import json
import os
import sys

from core import MM, WORK, Fail, Recorder, conda, forge, optional, run, said_version, ubuntu, write

UB, CF = "ubuntu-24.04", "conda-forge"


def program(cmd, source, suffix, name):
    """Runs a small program with n as its argument. It prints OK, or says what went wrong."""
    path = write(f"rt/{name}{suffix}", source)

    def probe(n):
        r = run([*cmd, path, str(n)], timeout=180, cwd=WORK)
        out = r.stdout.strip().split("\n")[-1] if r.stdout.strip() else ""
        if out == "OK":
            return True
        if out.startswith("SILENT "):
            raise Fail("no error: " + out[7:], "silent")
        if out.startswith("FAIL "):
            raise Fail(out[5:])
        if r.returncode < 0 or r.returncode in (134, 139):
            raise Fail(f"the process crashed: {(r.stderr.strip().splitlines() or ['no message'])[0]}", "crash")
        lines = [l for l in r.stderr.strip().split("\n") if l.strip()]
        raise Fail(next((l for l in lines if "rror" in l), lines[-1] if lines else f"exit code {r.returncode}"))
    return probe


JS = {
    "string-length": ("'a'.repeat(n).length === n && ok()", dict(start=1 << 20, ceiling=1 << 32)),
    "spread-arguments": ("Math.max(...new Array(n).fill(1)) === 1 && ok()", dict(ceiling=1 << 22)),
    "settimeout-delay-ms": ("let f = false; const t = setTimeout(() => { f = true; }, n); setTimeout(() => { clearTimeout(t); f ? silent('it fires immediately') : ok(); }, 40)", dict(start=100000, ceiling=1 << 40)),
    "exec-output-bytes": ("const { exec } = await import('node:child_process'); exec(`head -c ${n} /dev/zero | tr '\\\\0' a`, (e, out) => e ? fail(e.message) : out.length === n ? ok() : silent('cut to ' + out.length))", dict(ceiling=1 << 26, repeat=1)),
    "json-parse-nesting": ("JSON.parse('['.repeat(n) + '1' + ']'.repeat(n)); ok()", dict(ceiling=1 << 22, repeat=1, wrap_check=False)),
    "bigint-bits": ("(1n << BigInt(n - 1)) > 0n && ok()", dict(start=1024, ceiling=1 << 33, repeat=1, wrap_check=False)),
    "get-random-values-bytes": ("crypto.getRandomValues(new Uint8Array(n)); ok()", dict(ceiling=1 << 20)),
}
JS_HEAD = """const n = Number(process.argv[2]);
const ok = () => console.log('OK'), fail = (m) => console.log('FAIL ' + String(m).split('\\n')[0]), silent = (m) => console.log('SILENT ' + m);
try { %s } catch (e) { fail(e); }
"""


def javascript(rec, key, version, cmd):
    for name, (body, how) in JS.items():
        rec.measure(f"{key}.{name}", version, CF, program(cmd, JS_HEAD % body, ".mjs", f"{key}-{name}"), **how)

    def once(name, source):
        if not rec.wanted(f"{key}.{name}"):
            return
        r = run([*cmd, write(f"rt/{key}-{name}.mjs", source)], timeout=180, cwd=WORK)
        try:
            top, detail = json.loads(r.stdout.strip().split("\n")[-1])
        except Exception:
            print(key, name, "ERROR", r.stdout[-200:], r.stderr[-300:])
            return
        rec.add(f"{key}.{name}", version, CF, {"max": top, "over": {"kind": "error", "detail": detail}} if detail else {"max": None, "tested_to": top})
    once("call-depth", "let n = 0; const f = () => { n++; f(); }; let m; try { f(); } catch (e) { m = String(e); } console.log(JSON.stringify([n, m]));")
    once("map-entries", "const m = new Map(); let i = 0, e = ''; try { for (; i < 40000000; i++) m.set(i, 0); } catch (x) { e = String(x); } console.log(JSON.stringify([i, e]));")


PY = {
    "int-text-digits": ("int('9' * n); ok()", dict(ceiling=100000)),
    "csv-field-size": ("import csv; next(csv.reader(['a' * n])); ok()", dict(ceiling=1 << 22)),
    "json-nesting": ("import json; json.loads('[' * n + '1' + ']' * n); ok()", dict(ceiling=1 << 20, repeat=1)),
    "source-nested-brackets": ("compile('(' * n + '1' + ')' * n, 'x', 'eval'); ok()", dict(ceiling=5000)),
    "source-nested-loops": ("compile('\\n'.join(' ' * i + 'for x in y:' for i in range(n)) + '\\n' + ' ' * n + 'pass', 'x', 'exec'); ok()", dict(ceiling=500)),
    "source-indent-levels": ("compile('\\n'.join(' ' * i + 'if x:' for i in range(n)) + '\\n' + ' ' * n + 'pass', 'x', 'exec'); ok()", dict(ceiling=1000)),
    "datetime-year": ("import datetime; datetime.date(n, 1, 1); ok()", dict(ceiling=100000)),
    "function-arguments": ("eval('f(' + ','.join(['1'] * n) + ')', {'f': lambda *a: len(a)}) == n and ok()", dict(ceiling=100000)),
}
PY_HEAD = """import sys
n = int(sys.argv[1])
def ok(): print('OK')
try:
    %s
except BaseException as e:
    print('FAIL ' + type(e).__name__ + ': ' + str(e).split('\\n')[0])
"""


def python(rec, version, source, binary):
    for name, (body, how) in PY.items():
        rec.measure(f"python.{name}", version, source, program([binary], PY_HEAD % body, ".py", f"py{version}-{name}"), **how)
    src = "import sys\ndef f(n):\n    return 0 if n == 1 else f(n - 1)\nn = int(sys.argv[1])\ntry:\n    f(n); print('OK')\nexcept RecursionError as e:\n    print('FAIL RecursionError:', e)\n"
    rec.measure("python.recursion-depth", version, source, program([binary], src, ".py", f"py{version}-rec"), ceiling=100000)


PHP = {
    "json-decode-depth": ("$r = json_decode(str_repeat('[', $n) . '1' . str_repeat(']', $n)); $r === null ? silent('json_decode() returns null (' . json_last_error_msg() . ')') : ok();", dict(ceiling=1 << 20)),
    "json-encode-depth": ("$a = 1; for ($i = 0; $i < $n; $i++) $a = [$a]; $r = json_encode($a); $r === false ? silent('json_encode() returns false (' . json_last_error_msg() . ')') : ok();", dict(ceiling=1 << 20)),
    "memory-one-string-bytes": ("$s = str_repeat('a', $n); strlen($s) === $n ? ok() : fail('short');", dict(start=1 << 20, ceiling=1 << 30)),
}
PHP_HEAD = """<?php ini_set('display_errors', 'stderr'); $n = (int) $argv[1];
function ok() { echo "OK\\n"; } function fail($m) { echo "FAIL $m\\n"; } function silent($m) { echo "SILENT $m\\n"; }
try { %s } catch (Throwable $e) { fail(get_class($e) . ': ' . $e->getMessage()); }
"""


def php(rec, version, source, binary):
    for name, (body, how) in PHP.items():
        rec.measure(f"php.{name}", version, source, program([binary, "-n"], PHP_HEAD % body, ".php", f"php{version}-{name}"), **how)


GO = r"""package main

import ("bufio"; "encoding/json"; "fmt"; "os"; "strconv"; "strings")

func main() {
	n, _ := strconv.Atoi(os.Args[2])
	switch os.Args[1] {
	case "json-nesting":
		var v any
		if err := json.Unmarshal([]byte(strings.Repeat("[", n)+"1"+strings.Repeat("]", n)), &v); err != nil { fmt.Println("FAIL", err); return }
	case "scanner-line-bytes":
		s := bufio.NewScanner(strings.NewReader(strings.Repeat("a", n) + "\n"))
		if !s.Scan() || len(s.Text()) != n { fmt.Println("SILENT Scan() returns false. The reason is only in s.Err():", s.Err()); return }
	}
	fmt.Println("OK")
}
"""


def go(rec, version):
    path = write("rt/go/main.go", GO)
    out = f"{WORK}/rt/gorun"
    r = run([conda("go", "go"), "build", "-o", out, path], env={**os.environ, "HOME": WORK, "GO111MODULE": "off", "CGO_ENABLED": "0"}, timeout=300)
    if r.returncode:
        raise RuntimeError(r.stderr)

    def probe(kind):
        def p(n):
            line = run([out, kind, str(n)]).stdout.strip()
            if line == "OK":
                return True
            word, _, rest = line.partition(" ")
            raise Fail(("no error: " if word == "SILENT" else "") + rest, "silent" if word == "SILENT" else "error")
        return p
    rec.measure("go.json-nesting", version, CF, probe("json-nesting"), ceiling=1 << 22)
    rec.measure("go.scanner-line-bytes", version, CF, probe("scanner-line-bytes"), ceiling=1 << 22)


def java(rec, version):
    javac, home = conda("jdk", "javac"), f"{WORK}/rt/java"
    os.makedirs(home, exist_ok=True)

    def compiles(body):
        def probe(n):
            path = write("rt/java/A.java", "class A { %s }" % body(n))
            r = run([javac, "-d", home, path], timeout=180)
            if r.returncode:
                raise Fail(next((l.split("error: ")[-1] for l in r.stderr.split("\n") if "error:" in l), r.stderr[:200]))
            return True
        return probe
    rec.measure("java.string-literal-bytes", version, CF, compiles(lambda n: f'static String s = "{"a" * n}";'), ceiling=1 << 20)
    rec.measure("java.method-parameters", version, CF, compiles(lambda n: "static void f(" + ",".join(f"int a{i}" for i in range(n)) + ") {}"), ceiling=2000)
    rec.measure("java.array-dimensions", version, CF, compiles(lambda n: f"static int{'[]' * n} a;"), ceiling=2000)
    rec.measure("java.array-literal-ints", version, CF, compiles(lambda n: "static int[] a = {" + ",".join(["1"] * n) + "};"), ceiling=1 << 18)
    rec.measure("java.enum-constants", version, CF, compiles(lambda n: "enum E {" + ",".join(f"C{i}" for i in range(n)) + "}"), ceiling=1 << 17, repeat=1)
    rec.measure("java.fields-per-class", version, CF, compiles(lambda n: "static int " + ",".join(f"f{i}" for i in range(n)) + ";"), ceiling=1 << 18, repeat=1)


def ruby(rec, version):
    head = "n = ARGV[0].to_i\nbegin\n  %s\n  puts 'OK'\nrescue Exception => e\n  puts \"FAIL #{e.class}: #{e.message.lines.first}\"\nend\n"
    for name, body, how in (("json-nesting", "require 'json'; JSON.parse('[' * n + '1' + ']' * n)", dict(ceiling=100000)),
                            ("json-generate-nesting", "require 'json'; a = 1; n.times { a = [a] }; JSON.generate(a)", dict(ceiling=100000)),
                            ("recursion-depth", "define_singleton_method(:f) { |k| k == 1 ? 0 : f(k - 1) }; f(n)", dict(ceiling=1 << 20))):
        rec.measure(f"ruby.{name}", version, CF, program([conda("ruby", "ruby")], head % body, ".rb", f"ruby-{name}"), **how)


def bcrypt(rec):
    """Is the last character of an n-byte password checked at all? bcrypt only reads the first 72 bytes."""
    note = "no error: the rest of the password is ignored, so a different password also logs in"
    node = conda("node24", "node")
    js = "const n = +process.argv[2]; import { createRequire } from 'node:module'; const b = createRequire('/opt/js/')('%s'); const p = 'a'.repeat(n - 1); try { console.log(b.compareSync(p + 'Y', b.hashSync(p + 'X', 4)) ? 'SILENT " + note[10:] + "' : 'OK'); } catch (e) { console.log('FAIL ' + e.message); }"
    v = lambda p: json.load(open(f"/opt/js/node_modules/{p}/package.json"))["version"]
    for lib in ("bcrypt", "bcryptjs"):
        rec.measure(f"{lib}-npm.password-bytes", v(lib), "npm", program([node], js % lib, ".mjs", f"bc-{lib}"), ceiling=2000)
    py = "import sys, bcrypt\nn = int(sys.argv[1]); p = b'a' * (n - 1)\ntry:\n    print('SILENT " + note[10:] + "' if bcrypt.checkpw(p + b'Y', bcrypt.hashpw(p + b'X', bcrypt.gensalt(4))) else 'OK')\nexcept Exception as e:\n    print('FAIL', type(e).__name__ + ':', e)\n"
    pv = run(["/opt/py/bin/python", "-c", "import bcrypt; print(bcrypt.__version__)"]).stdout.strip()
    rec.measure("bcrypt-pypi.password-bytes", pv, "pypi", program(["/opt/py/bin/python"], py, ".py", "bc-py"), ceiling=2000)
    ph = "<?php $n = (int) $argv[1]; $p = str_repeat('a', $n - 1); try { echo password_verify($p . 'Y', password_hash($p . 'X', PASSWORD_BCRYPT, ['cost' => 4])) ? 'SILENT " + note[10:] + "' : 'OK'; } catch (Throwable $e) { echo 'FAIL ' . $e->getMessage(); }"
    for ver, src, binary in ((ubuntu("php8.3-cli"), UB, "/usr/bin/php8.3"), (forge("php", "php"), CF, conda("php", "php"))):
        rec.measure("php.password-hash-bytes", ver, src, program([binary, "-n"], ph, ".php", f"bc-php{ver}"), ceiling=2000)


if __name__ == "__main__":
    rec = Recorder("runtimes")
    ver = said_version
    javascript, python, php, go, java, ruby, bcrypt = (optional(None)(f) for f in (javascript, python, php, go, java, ruby, bcrypt))
    for env in ("node18", "node20", "node24", "node26"):
        javascript(rec, "node", ver(conda(env, "node"), "--version"), [conda(env, "node")])
    javascript(rec, "bun", ver(conda("bun", "bun"), "--version"), [conda("bun", "bun")])
    javascript(rec, "deno", forge("deno", "deno"), [conda("deno", "deno"), "run", "-A"])
    python(rec, ubuntu("python3.12"), UB, "/usr/bin/python3.12")
    python(rec, ver(conda("py310", "python"), "-c", "import platform; print(platform.python_version())"), CF, conda("py310", "python"))
    python(rec, forge("py315", "python"), CF, conda("py315", "python"))
    php(rec, ubuntu("php8.3-cli"), UB, "/usr/bin/php8.3")
    php(rec, forge("php", "php"), CF, conda("php", "php"))
    go(rec, forge("go", "go"))
    java(rec, forge("jdk", "openjdk"))
    ruby(rec, forge("ruby", "ruby"))
    bcrypt(rec)
    rec.save()
