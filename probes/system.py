"""Linux, the shell, git and everyday command line tools."""

import os
import pty
import re
import shutil
import socket
import subprocess
import sys
import termios
import time

from core import MM, WORK, Fail, Recorder, conda, forge, run, ubuntu, write
from http_proxies import seconds_until_closed, time_result
from databases import popen, port, stop_all

UB, CF = "ubuntu-24.04", "conda-forge"


def main():
    rec = Recorder("system")
    kernel = os.uname().release.split("-")[0]
    m = lambda name, probe, **how: rec.measure(f"linux.{name}", f"kernel {kernel}", "this machine", probe, **how)
    box = f"{WORK}/box"
    os.makedirs(box)

    def os_error(f):
        def probe(n):
            try:
                return f(n)
            except OSError as e:
                raise Fail(e.strerror or e)
        return probe

    def filename(n):
        p = f"{box}/{'a' * n}"
        open(p, "w").close()
        os.unlink(p)
        return True
    m("filename-bytes", os_error(filename), ceiling=5000)

    def path(n):  # an existing file reached through a long path of "./"
        base = f"{box}/f"
        open(base, "w").close()
        fill = n - len(base)
        p = box + "/" + "." * 0 + ("/" * (fill % 2)) + "./" * (fill // 2) + "f"
        assert len(p) == n
        os.stat(p)
        return True
    m("path-bytes", os_error(path), start=len(box) + 2, ceiling=20000)

    def links(n):
        d = f"{box}/links"
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        open(f"{d}/0", "w").close()
        for i in range(1, n + 1):
            os.symlink(f"{d}/{i - 1}", f"{d}/{i}")
        os.stat(f"{d}/{n}")
        return True
    m("symlinks-in-a-row", os_error(links), ceiling=500)

    def one_arg(n):
        subprocess.run(["/bin/true", "a" * n], env={}, check=True)
        return True
    m("one-argument-bytes", os_error(one_arg), ceiling=1 << 23)

    def all_args(n):  # total length of many 1,000 character arguments
        k, rest = divmod(n, 1000)
        subprocess.run(["/bin/true"] + ["a" * 1000] * k + (["a" * rest] if rest else []), env={}, check=True)
        return True
    m("all-arguments-bytes", os_error(all_args), ceiling=1 << 25)

    def socket_path(n):
        d = "/tmp/s"
        os.makedirs(d, exist_ok=True)
        p = d + "/" + "a" * (n - len(d) - 1)
        s = socket.socket(socket.AF_UNIX)
        try:
            s.bind(p)
        finally:
            s.close()
            if os.path.exists(p):
                os.unlink(p)
        return True
    m("unix-socket-path-bytes", os_error(socket_path), start=10, ceiling=1000)

    def pipe(n):
        r, w = os.pipe()
        os.set_blocking(w, False)
        try:
            done = 0
            while done < n:
                done += os.write(w, bytes(min(4096, n - done)))
            return True
        except BlockingIOError:
            raise Fail("the writer waits until someone reads", "timeout")
        finally:
            os.close(r)
            os.close(w)
    m("pipe-buffer-bytes", pipe, ceiling=1 << 22)

    def terminal(n):
        a, b = pty.openpty()
        try:
            attr = termios.tcgetattr(b)
            attr[3] &= ~termios.ECHO
            termios.tcsetattr(b, termios.TCSANOW, attr)
            os.set_blocking(a, False)
            data, end = b"a" * n + b"\n", time.time() + 2
            while data and time.time() < end:
                try:
                    data = data[os.write(a, data[:1000]):]
                except BlockingIOError:
                    time.sleep(0.01)
            os.set_blocking(b, False)
            time.sleep(0.02)
            got = b""
            try:
                while True:
                    got += os.read(b, 1 << 16)
            except BlockingIOError:
                pass
            return len(got) == n + 1, f"no error: the program receives only {len(got.strip())} characters", "silent"
        finally:
            os.close(a)
            os.close(b)
    m("terminal-line-characters", terminal, ceiling=100000)

    def thread_name(n):
        with open("/proc/self/comm") as f:
            old = f.read().strip()
        try:
            open("/proc/self/comm", "w").write("a" * n)
            got = open("/proc/self/comm").read().strip()
        finally:
            open("/proc/self/comm", "w").write(old)
        return len(got) == n, f"no error: the name was cut to {len(got)} characters", "silent"
    m("process-name-characters", thread_name, ceiling=200)

    def hostname(n):
        r = run(["unshare", "-u", "hostname", "a" * n])
        if r.returncode:
            raise Fail(r.stderr.strip())
        return True
    m("hostname-characters", hostname, ceiling=1000)

    helper = write("box/show", "#!/usr/bin/python3\nimport sys\nprint(len(sys.argv[1]))\n", 0o755)

    def shebang(n):  # length of the whole first line, "#!" included, newline not
        first = "#!/usr/bin/python3 "
        arg = "-Wignore::" + "a" * (n - len(first) - 10)
        p = write("box/script", f"{first}{arg}\nimport sys\nprint(len(sys.warnoptions[0]))\n", 0o755)
        r = run([p])
        if r.returncode:
            raise Fail(r.stderr.strip().split("\n")[0])
        got = int(r.stdout)
        return got == len(arg) - 2, "no error: the line was cut, so the program gets a shorter argument", "silent"
    m("shebang-line-characters", os_error(shebang), start=40, ceiling=5000)

    def user(n):
        d = f"{WORK}/users"
        os.makedirs(d + "/etc", exist_ok=True)
        for f in ("passwd", "shadow", "group", "gshadow"):
            open(f"{d}/etc/{f}", "w").close()
        r = run(["useradd", "-P", d, "-M", "a" * n])
        if r.returncode:
            raise Fail(r.stderr.strip().split("\n")[-1])
        return True
    m("user-name-characters", user, ceiling=500)

    # Shells
    for sh, pkg in (("bash", "bash"), ("dash", "dash"), ("zsh", "zsh")):
        v = run(["dpkg-query", "-W", "-f=${Version}", pkg]).stdout.split("-")[0].split(":")[-1]

        def code(n, sh=sh):
            r = subprocess.run([sh, "-c", f"exit {n}"], capture_output=True, text=True)
            if r.stderr:
                raise Fail(r.stderr.strip())
            return r.returncode == n, f"no error: exit {n} becomes exit code {r.returncode}", "silent"
        rec.measure(f"{sh}.exit-code", v, UB, code, ceiling=5000)

    # awk: Ubuntu and Debian ship mawk by default
    v = run(["dpkg-query", "-W", "-f=${Version}", "mawk"]).stdout.split("-")[0]

    def mawk(n):
        r = run(["mawk", "-v", f"n={n}", 'BEGIN { s = "a"; while (length(s) < n) s = s s; x = sprintf("%s", substr(s, 1, n)); print length(x) }'])
        if r.returncode or r.stderr:
            raise Fail((r.stderr.strip() or f"exit code {r.returncode}").split("\n")[0])
        return int(r.stdout) == n, f"no error: only {r.stdout.strip()} characters", "silent"
    rec.measure("mawk.sprintf-characters", v, UB, mawk, ceiling=1 << 20)

    # git
    for ver, src, git in ((ubuntu("git"), UB, "/usr/bin/git"), (forge("git", "git"), CF, conda("git", "git"))):
        d = f"{WORK}/repo{ver}"
        env = {**os.environ, "HOME": WORK, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b"}
        run([git, "init", "-q", d], env=env)
        run([git, "-C", d, "commit", "-q", "--allow-empty", "-m", "x"], env=env)

        def branch(n):
            r = run([git, "-C", d, "branch", "a" * n], env=env)
            if r.returncode:
                raise Fail(r.stderr.strip().split("\n")[0])
            run([git, "-C", d, "branch", "-D", "a" * n], env=env)
            return True
        rec.measure("git.branch-name-characters", ver, src, branch, ceiling=2000)

    # curl: the address itself, read from a file so the shell's own limits don't matter
    from http_clients import BASE
    for ver, src, curl in ((ubuntu("curl"), UB, "/usr/bin/curl"), (forge("curl", "curl"), CF, conda("curl", "curl"))):
        def url(n):
            p = write("box/curl.conf", f'url = "{BASE}/{"a" * (n - len(BASE) - 1)}"\n')
            r = run([curl, "-sS", "-K", p], timeout=20)
            if r.returncode:
                raise Fail(r.stderr.strip().split("\n")[-1])
            return r.stdout == "hello"
        rec.measure("curl.url-length", ver, src, url, start=100, ceiling=1 << 24, repeat=1)

    # OpenSSL
    v = run(["openssl", "version"]).stdout.split()[1]

    def common_name(n):
        r = run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "/dev/null", "-subj", "/CN=" + "a" * n, "-out", "/dev/null"])
        if r.returncode:
            raise Fail(next((l for l in r.stderr.split("\n") if "too long" in l or "rror" in l), r.stderr[-200:]))
        return True
    rec.measure("openssl.common-name-characters", v, UB, common_name, ceiling=1000)

    # DNS names, as dig checks them before sending
    v = re.search(r"([\d.]+)", run(["dig", "-v"]).stderr).group(1)

    def dig(name):
        r = run(["dig", "+tries=1", "+time=1", "@127.0.0.1", "-p", "9", name])
        text = r.stdout + r.stderr
        bad = re.search(r"dig: (.*)", text)
        if bad and "legal" in bad.group(1):
            raise Fail(re.sub(r"'.*'", "the name", bad.group(1)))
        return True
    rec.measure("dns.label-characters", f"dig {v}", UB, lambda n: dig("a" * n + ".example"), ceiling=500)

    def long_name(n):
        labels, left = [], n
        while left > 0:
            size = min(63, left)
            if left - size == 1:
                size -= 1
            labels.append("a" * size)
            left -= size + 1
        name = ".".join(labels)
        assert len(name) == n, (len(name), n)
        return dig(name)
    rec.measure("dns.name-characters", f"dig {v}", UB, long_name, ceiling=1000)

    # npm's own rule for package names
    js = "import { createRequire } from 'node:module'; const v = createRequire('/opt/mm/root/envs/node24/lib/node_modules/npm/')('validate-npm-package-name')('a'.repeat(+process.argv[2])); console.log(v.validForNewPackages ? 'OK' : 'FAIL ' + (v.errors ?? v.warnings)[0]);"
    from runtimes import program
    npm = run([conda("node24", "node"), "/opt/mm/root/envs/node24/lib/node_modules/npm/bin/npm-cli.js", "--version"]).stdout.strip()
    rec.measure("npm.package-name-characters", npm, CF, program([conda("node24", "node")], js, ".mjs", "npmname"), ceiling=2000)

    # Whole numbers in JSON
    js = "import { readFileSync } from 'node:fs'; const n = BigInt(process.argv[2]); const bad = [n, n - 1n].find((k) => BigInt(JSON.parse(String(k))) !== k); bad ? console.log('SILENT ' + bad + ' becomes ' + JSON.parse(String(bad))) : console.log('OK');"
    for env in ("node18", "node26"):
        v = run([conda(env, "node"), "--version"]).stdout.strip().lstrip("v")
        rec.measure("node.json-whole-number", v, CF, program([conda(env, "node")], js, ".mjs", "jsonint"), start=1 << 50, ceiling=1 << 60)

    # OpenSSH: how long a client may take to log in
    if rec.wanted("sshd.login-seconds"):
        p, d = port(), f"{WORK}/ssh"
        os.makedirs(d)
        os.makedirs("/run/sshd", exist_ok=True)
        run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", f"{d}/k"])
        popen(["/usr/sbin/sshd", "-D", "-f", "/dev/null", "-h", f"{d}/k", "-p", str(p), "-o", "ListenAddress=127.0.0.1", "-o", f"PidFile={d}/pid"], "sshd")
        time.sleep(1)
        v = run(["dpkg-query", "-W", "-f=${Version}", "openssh-server"]).stdout.split("-")[0].split(":")[-1]
        sock = socket.create_connection(("127.0.0.1", p))
        sock.recv(200)
        sock.sendall(b"SSH-2.0-test\r\n")
        start = time.time()
        sock.settimeout(300)
        while True:
            data = sock.recv(65536)
            if not data:
                break
        rec.add("sshd.login-seconds", v, UB, time_result(time.time() - start, "the server closes the connection", 300, "disconnect"))
        stop_all()
    rec.save()


if __name__ == "__main__":
    main()
