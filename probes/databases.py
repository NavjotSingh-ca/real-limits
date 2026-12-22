"""PostgreSQL, MySQL, MariaDB, SQLite, Redis, Memcached and MongoDB, with default settings."""

import os
import random
import re
import shutil
import signal
import socket
import string
import subprocess
import sys
import time

from core import Version, MM, WORK, Fail, Recorder, conda, forge, run, ubuntu, wait_until

ALPHABET = string.ascii_letters + string.digits + "-_"
UB, CF = "ubuntu-24.04", "conda-forge"
STARTED = []


def noise(n):
    """Text that does not compress, so storage limits show their real size."""
    return "".join(random.choices(ALPHABET, k=n))


def popen(cmd, name, user=None, **kw):
    if user:
        cmd = ["setpriv", f"--reuid={user}", f"--regid={user}", "--clear-groups", *cmd]
    p = subprocess.Popen(cmd, stdout=open(f"{WORK}/{name}.log", "ab"), stderr=subprocess.STDOUT, start_new_session=True, **kw)
    STARTED.append(p)
    return p


def stop_all():
    for p in STARTED:
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    for p in STARTED:
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
    STARTED.clear()


def port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    n = s.getsockname()[1]
    s.close()
    return n


# ---- PostgreSQL --------------------------------------------------------------------------------

def postgres(rec, version, source, bin_dir):
    import psycopg

    data, p = f"{WORK}/pg{version}", port()
    os.makedirs(data)
    shutil.chown(data, "postgres", "postgres")
    env = {**os.environ, "LC_ALL": "C.UTF-8"}
    r = run(["setpriv", "--reuid=postgres", "--regid=postgres", "--clear-groups", f"{bin_dir}/initdb", "-D", data, "-A", "trust", "-U", "postgres", "-E", "UTF8"], env=env)
    if r.returncode:
        raise RuntimeError(r.stderr)
    popen([f"{bin_dir}/postgres", "-D", data, "-p", str(p), "-k", data, "-c", "listen_addresses=127.0.0.1"], f"pg{version}", "postgres", env=env)
    dsn = f"host=127.0.0.1 port={p} user=postgres dbname=postgres"
    if not wait_until(lambda: psycopg.connect(dsn).close() or True, 60):
        raise RuntimeError(open(f"{WORK}/pg{version}.log").read()[-800:])
    c = psycopg.connect(dsn, autocommit=True)
    c.execute("create role app login")
    m = lambda name, probe, **how: rec.measure(f"postgresql.{name}", version, source, probe, **how)

    def sql(q, args=None):
        nonlocal c
        try:
            return c.execute(q, args)
        except psycopg.OperationalError as e:
            if c.closed or c.broken:
                wait_until(lambda: psycopg.connect(dsn).close() or True, 60)
                c = psycopg.connect(dsn, autocommit=True)
                raise Fail(f"connection lost: {e}", "crash")
            raise Fail(e)
        except psycopg.Error as e:
            raise Fail(str(e).split("\n")[0])

    def name_probe(create, find, drop):
        def probe(n):
            want = "a" * n
            sql(create.format(want))
            try:
                got = sql(find).fetchone()[0]
            finally:
                sql(drop.format(want))
            return got == want, f"no error: the name was cut to {len(got)} bytes", "silent"
        return probe

    m("identifier-length", name_probe('create table "{}" (x int)', "select relname from pg_class where relname like 'aaa%' or relname = 'a' or relname='aa' order by oid desc limit 1", 'drop table "{}"'), ceiling=2000)
    m("database-name-length", name_probe('create database "{}"', "select datname from pg_database where datname like 'a%' order by oid desc limit 1", 'drop database "{}"'), ceiling=300)

    def temp(create, after=None):
        def probe(n):
            sql("drop table if exists lim cascade")
            sql(create(n))
            if after:
                return after(n)
            return True
        return probe

    m("columns-per-table", temp(lambda n: "create table lim (" + ",".join(f"c{i} int" for i in range(n)) + ")"), ceiling=5000)
    m("columns-per-select", lambda n: sql("select " + ",".join(["1"] * n)) and True, ceiling=5000)
    m("filled-bigint-columns", temp(lambda n: "create table lim (" + ",".join(f"c{i} bigint" for i in range(n)) + ")",
                                    lambda n: sql("insert into lim values (" + ",".join(["1"] * n) + ")") and True), ceiling=1600)
    m("varchar-declared", temp(lambda n: f"create table lim (x varchar({n}))"), ceiling=1 << 30)

    def indexed(n):
        sql("drop table if exists lim")
        sql("create table lim (x text unique)")
        v = noise(n)
        sql("insert into lim values (%s)", (v,))
        return True
    m("indexed-text-length", indexed, ceiling=100000)
    m("text-value-size", temp(lambda n: "create table lim (x text)", lambda n: sql(f"insert into lim select repeat('a', {n})") and True), start=1 << 20, ceiling=(1 << 30) + 100, repeat=1, wrap_check=False)

    def bind(n):
        from psycopg import pq
        g = c.pgconn
        r = g.exec_params(("select " + "+".join(["1"] * 1) + " where 1 in (" + ",".join(f"${i + 1}::int" for i in range(n)) + ")").encode(), [b"1"] * n)
        if r.status != pq.ExecStatus.TUPLES_OK:
            raise Fail(r.error_message.decode() or g.error_message.decode())
        return True

    def bind_safe(n):
        try:
            return bind(n)
        except psycopg.Error as e:
            raise Fail(e)
    m("query-parameters", bind_safe, ceiling=200000)
    m("function-arguments", lambda n: sql(f"create or replace function lim_f({','.join(['int'] * n)}) returns int language sql as 'select 1'") and sql(f"drop function lim_f({','.join(['int'] * n)})") and True, ceiling=2000)
    m("index-columns", temp(lambda n: "create table lim (" + ",".join(f"c{i} int" for i in range(n)) + ")", lambda n: sql("create index on lim (" + ",".join(f"c{i}" for i in range(n)) + ")") and True), ceiling=1000)

    def enum(n):
        sql("drop type if exists lim_e")
        sql(f"create type lim_e as enum ('{'a' * n}')")
        return True
    m("enum-label-length", enum, ceiling=1000)
    m("numeric-precision", temp(lambda n: f"create table lim (x numeric({n}))"), ceiling=100000)
    m("array-dimensions", lambda n: sql(f"select '{'{' * n}1{'}' * n}'::int[]") and True, ceiling=100)
    m("notify-payload", lambda n: sql(f"notify lim, '{'a' * n}'") and True, ceiling=100000)
    m("json-nesting", lambda n: sql(f"select (repeat('[', {n}) || '1' || repeat(']', {n}))::jsonb") and True, ceiling=1 << 20)
    m("search-word-length", lambda n: sql(f"select array_to_tsvector(array[repeat('a', {n})])") and True, ceiling=100000)
    m("application-name-length", lambda n: (sql(f"set application_name = '{'a' * n}'") and False) or (len(sql("show application_name").fetchone()[0]) == n, "no error: the name was cut", "silent"), ceiling=1000)
    m("timestamp-year", lambda n: sql(f"select '{n:04d}-01-01'::timestamp") and True, ceiling=10_000_000)

    def connections(user):
        def probe(n):
            held = []
            try:
                for _ in range(n):
                    try:
                        held.append(psycopg.connect(dsn.replace("user=postgres", f"user={user}")))
                    except psycopg.Error as e:
                        raise Fail(str(e).split("FATAL:")[-1].strip().split("\n")[0])
                return True
            finally:
                for h in held:
                    h.close()
                wait_until(lambda: sql("select count(*) from pg_stat_activity where usename=%s and pid<>pg_backend_pid()", (user,)).fetchone()[0] == 0, 10)
        return probe
    c2, c = c, psycopg.connect(dsn, autocommit=True)
    c2.close()
    base = 1  # our own admin connection takes one slot too
    r = rec.measure("postgresql.connections", version, source, lambda n: connections("app")(n - base) if n > base else True, ceiling=1000, wrap_check=False)
    c.close()


# ---- MySQL and MariaDB ---------------------------------------------------------------------------

def mysql(rec, key, version, source, mysqld, init, extra=()):
    import pymysql

    data, p = f"{WORK}/{key}{version}", port()
    os.makedirs(data)
    shutil.chown(data, "mysql", "mysql")
    r = run([*init, f"--datadir={data}/d"], timeout=300)
    if r.returncode:
        raise RuntimeError((r.stdout + r.stderr)[-900:])
    popen([mysqld, "--no-defaults", f"--datadir={data}/d", f"--port={p}", f"--socket={data}/s", "--bind-address=127.0.0.1", "--user=mysql", f"--pid-file={data}/pid", *extra], f"{key}{version}")
    conn = lambda **kw: pymysql.connect(**{"unix_socket": f"{data}/s", "user": "root", "password": "", "charset": "utf8mb4", "autocommit": True, "max_allowed_packet": 1 << 30, **kw})
    if not wait_until(lambda: conn().close() or True, 90):
        raise RuntimeError(open(f"{WORK}/{key}{version}.log").read()[-900:])
    c = conn()
    m = lambda name, probe, **how: rec.measure(f"{key}.{name}", version, source, probe, **how)

    def sql(q, args=None):
        nonlocal c
        try:
            with c.cursor() as cur:
                cur.execute(q, args)
                rows = cur.fetchall()
                if cur.warning_count and not q.lower().startswith(("drop", "show")):
                    cur.execute("show warnings")
                    sql.warnings = cur.fetchall()
                else:
                    sql.warnings = ()
                return rows
        except (pymysql.err.OperationalError, pymysql.err.InterfaceError) as e:
            if e.args and e.args[0] in (0, 2006, 2013, 1153):
                wait_until(lambda: conn().close() or True, 60)
                c = conn()
                c.select_db("lim")
                raise Fail(f"{e.args[-1] or 'connection lost'}", "error" if e.args[0] == 1153 else "disconnect")
            raise Fail(e.args[-1])
        except pymysql.err.MySQLError as e:
            raise Fail(e.args[-1])

    sql("create database lim character set utf8mb4")
    sql("use lim")

    def table(cols, after=None):
        def probe(n):
            sql("drop table if exists t")
            sql(f"create table t ({cols(n)}) engine=innodb")
            return after(n) if after else True
        return probe

    m("identifier-length", lambda n: (sql(f"create table `{'a' * n}` (x int)"), sql(f"drop table `{'a' * n}`")) and True, ceiling=1000)
    def alias(n):
        with c.cursor() as cur:
            try:
                cur.execute(f"select 1 as `{'a' * n}`")
            except pymysql.err.MySQLError as e:
                raise Fail(e.args[-1])
            got = len(cur.description[0][0])
        return got == n, f"no error: the name was cut to {got} characters", "silent"
    m("column-alias-length", alias, ceiling=2000)
    m("columns-per-table", table(lambda n: ",".join(f"c{i} int" for i in range(n))), ceiling=5000)
    m("varchar-utf8mb4-declared", table(lambda n: f"x varchar({n}) character set utf8mb4"), ceiling=100000)
    m("varchar-latin1-declared", table(lambda n: f"x varchar({n}) character set latin1"), ceiling=100000)
    m("indexed-varchar-utf8mb4", table(lambda n: f"x varchar({n}) character set utf8mb4 not null, unique key (x)"), ceiling=16000)
    m("text-column-size", table(lambda n: "x text character set latin1", lambda n: (sql("insert into t values (repeat('a', %s))", (n,)), sql("select length(x) from t")[0][0] == n)[1] or (False, "no error: the value was cut", "silent")), ceiling=1 << 20)
    m("index-columns", table(lambda n: ",".join(f"c{i} int" for i in range(n)) + ",key k (" + ",".join(f"c{i}" for i in range(n)) + ")"), ceiling=200)
    m("indexes-per-table", table(lambda n: ",".join(f"c{i} int" for i in range(n)) + "," + ",".join(f"key k{i} (c{i})" for i in range(n))), ceiling=500)
    m("tables-per-join", lambda n: sql("select 1 from " + " join ".join(f"(select 1 as x) t{i}" if False else f"information_schema.engines t{i}" for i in range(n)) + " limit 0") is not None, ceiling=200)
    m("group-concat-length", lambda n: (len(sql(f"select group_concat(x separator '') from (select repeat('a', {n}) as x) q")[0][0]) == n, f"no error: the result was cut ({(sql.warnings or (('', '', 'no warning'),))[0][2]})", "silent"), ceiling=1 << 24)
    m("query-size", lambda n: sql("select length('" + "a" * (n - len("select length('')")) + "')") and True, start=100, ceiling=300 << 20, repeat=1, wrap_check=False)
    m("column-comment-length", table(lambda n: f"x int comment '{'a' * n}'"), ceiling=10000)
    m("table-comment-length", lambda n: (sql("drop table if exists t"), sql(f"create table t (x int) comment '{'a' * n}'")) and True, ceiling=10000)
    m("user-name-length", lambda n: (sql(f"create user '{'a' * n}'@'localhost'"), sql(f"drop user '{'a' * n}'@'localhost'")) and True, ceiling=500)
    if key == "mysql":  # MariaDB hits a different wall first: the size of the whole table definition
        m("enum-members", table(lambda n: "x enum(" + ",".join(f"'{i}'" for i in range(n)) + ")"), ceiling=100000, repeat=1)
    m("json-nesting", lambda n: sql("select json_valid(%s)", ("[" * n + "1" + "]" * n,))[0][0] == 1 or (False, "json_valid() says the document is not valid"), ceiling=100000)
    m("prepared-placeholders", lambda n: (sql("prepare s from %s", ("select 1 in (" + ",".join("?" * n) + ")",)), sql("deallocate prepare s")) and True, ceiling=200000)
    m("decimal-digits", table(lambda n: f"x decimal({n},0)"), ceiling=1000)

    sql("create user app@localhost identified by ''")

    def connections(n):
        held = []
        try:
            for _ in range(n):
                try:
                    held.append(conn(user="app"))
                except pymysql.err.MySQLError as e:
                    raise Fail(e.args[-1])
            return True
        finally:
            for h in held:
                h.close()
            wait_until(lambda: sql("select count(*) from information_schema.processlist where user='app'")[0][0] == 0, 10)
    m("connections", lambda n: connections(n - 1) if n > 1 else True, ceiling=1000, wrap_check=False)
    c.close()


# ---- SQLite --------------------------------------------------------------------------------------

def sqlite(rec, version, source, binary):
    m = lambda name, probe, **how: rec.measure(f"sqlite.{name}", version, source, probe, **how)

    def sql(q, timeout=120):
        r = run([binary, "-batch", ":memory:"], input=q, timeout=timeout)
        err = (r.stderr or "").strip()
        if r.returncode < 0:
            raise Fail(f"sqlite3 was killed by signal {-r.returncode}", "crash")
        if r.returncode or err:
            lines = [l for l in err.split("\n") if "rror" in l] or err.split("\n")
            raise Fail(lines[0][:200])
        return r.stdout.strip()

    m("columns-per-table", lambda n: sql("create table t(" + ",".join(f"c{i}" for i in range(n)) + ");") or True, ceiling=100000)
    m("query-parameters", lambda n: sql(f"select ?{n};") or True, ceiling=1 << 20)
    m("query-size", lambda n: sql("select length('" + "a" * (n - 18) + "');") and True, start=100, ceiling=1 << 26, repeat=1, wrap_check=False)
    m("expression-depth", lambda n: sql("select " + "+".join(["1"] * n) + ";") and True, ceiling=100000)
    m("union-all-terms", lambda n: sql(" union all ".join(["select 1"] * n) + ";") and True, ceiling=100000)
    m("function-arguments", lambda n: sql("select max(" + ",".join(["1"] * n) + ");") and True, start=2, ceiling=10000)
    m("like-pattern-length", lambda n: sql(f"select 'a' like printf('%.*c', {n}, 'a');") and True, ceiling=1 << 20)
    m("attached-databases", lambda n: sql("".join(f"attach ':memory:' as d{i};" for i in range(n))) or True, ceiling=1000)
    m("value-size", lambda n: sql(f"select length(zeroblob({n}));") and True, ceiling=(1 << 31) - 1, wrap_check=False)
    m("tables-per-join", lambda n: sql("create table t(x);select 1 from " + ",".join(f"t t{i}" for i in range(n)) + ";") or True, ceiling=1000)
    m("json-nesting", lambda n: sql(f"select json_valid('{'[' * n}1{']' * n}');") == "1" or (False, "json_valid() says the document is not valid"), ceiling=1 << 17)
    m("identifier-length", lambda n: sql(f"create table \"{'a' * n}\"(x);") or True, ceiling=500000)
    m("trigger-recursion", lambda n: sql(f"pragma recursive_triggers=on;create table t(x);create trigger g after insert on t when new.x<{n} begin insert into t values(new.x+1);end;insert into t values(1);select count(*) from t;") and True, ceiling=100000)


# ---- Redis ---------------------------------------------------------------------------------------

def redis_server(rec, version, source, binary):
    p = port()
    popen([binary, "--port", str(p), "--save", "", "--appendonly", "no", "--dir", WORK], f"redis{version}")
    m = lambda name, probe, **how: rec.measure(f"redis.{name}", version, source, probe, **how)

    def dial():
        s = socket.create_connection(("127.0.0.1", p), timeout=120)
        return s, s.makefile("rb")

    def ask(parts, raw=None):
        s, f = dial()
        try:
            try:
                if raw is None:
                    s.sendall(b"*%d\r\n" % len(parts))
                    for x in parts:
                        s.sendall(b"$%d\r\n" % len(x))
                        s.sendall(x)
                        s.sendall(b"\r\n")
                else:
                    s.sendall(raw)
            except OSError:
                pass
            try:
                line = f.readline().rstrip(b"\r\n")
            except OSError:
                line = b""
            if not line:
                raise Fail("connection closed with no answer", "disconnect")
            if line.startswith(b"-"):
                raise Fail(line[1:].decode())
            return line
        finally:
            s.close()

    if not wait_until(lambda: ask([b"PING"]) == b"+PONG", 30):
        raise RuntimeError("redis did not start")

    big = lambda n: memoryview(bytes(n))
    m("value-size", lambda n: ask([b"SET", b"k", big(n)]) and True, start=1 << 20, ceiling=(1 << 29) + (1 << 24), repeat=1, wrap_check=False)
    m("append-total-size", lambda n: (ask([b"DEL", b"k"]), ask([b"SETRANGE", b"k", str(n - 1).encode(), b"a"])) and True, start=1 << 20, ceiling=1 << 31, repeat=1, wrap_check=False)
    m("key-size", lambda n: (ask([b"SET", big(n), b"1"]), ask([b"FLUSHALL"])) and True, start=1 << 20, ceiling=(1 << 29) + (1 << 24), repeat=1, wrap_check=False)
    m("inline-command-size", lambda n: ask(None, b"ECHO " + b"a" * (n - 7) + b"\r\n") and True, start=20, ceiling=1 << 22)
    m("arguments-per-command", lambda n: ask([b"DEL"] + [b"k"] * (n - 1)) and True, start=2, ceiling=1 << 22, repeat=1, wrap_check=False)
    m("databases", lambda n: ask([b"SELECT", str(n - 1).encode()]) and True, ceiling=1000)


# ---- Memcached -----------------------------------------------------------------------------------

def memcached(rec, version, source):
    p = port()
    popen(["memcached", "-u", "root", "-p", str(p), "-l", "127.0.0.1"], "memcached")
    m = lambda name, probe, **how: rec.measure(f"memcached.{name}", version, source, probe, **how)

    def talk(data, until=b"\r\n"):
        s = socket.create_connection(("127.0.0.1", p), timeout=30)
        try:
            s.sendall(data)
            got = b""
            while not got.endswith(until):
                more = s.recv(1 << 20)
                if not more:
                    break
                got += more
            return got
        finally:
            s.close()

    wait_until(lambda: talk(b"version\r\n"), 20)

    def store(key, value, ttl=0):
        a = talk(b"set " + key + b" 0 %d %d\r\n" % (ttl, len(value)) + value + b"\r\n")
        if not a.startswith(b"STORED"):
            raise Fail(a.decode(errors="replace").strip() or "connection closed", "error" if a else "disconnect")
        return True

    def ttl(n):
        store(b"t", b"v", n)
        if talk(b"get t\r\n", b"END\r\n") != b"VALUE t 0 1\r\nv\r\nEND\r\n":
            raise Fail("answers STORED, but the item is already gone when you read it", "silent")
        return True

    m("key-length", lambda n: store(b"k" * n, b"v"), ceiling=5000)
    m("value-size", lambda n: store(b"k", b"v" * n), ceiling=1 << 23)
    m("ttl-seconds", ttl, ceiling=1 << 30, wrap_check=False)


# ---- MongoDB -------------------------------------------------------------------------------------

def mongodb(rec, version, source, binary):
    import bson
    import pymongo
    from pymongo.errors import PyMongoError

    p, d = port(), f"{WORK}/mongo"
    os.makedirs(d)
    popen([binary, "--dbpath", d, "--port", str(p), "--bind_ip", "127.0.0.1"], "mongo")
    cl = pymongo.MongoClient("127.0.0.1", p, serverSelectionTimeoutMS=60000)
    cl.admin.command("ping")
    db = cl.lim
    m = lambda name, probe, **how: rec.measure(f"mongodb.{name}", version, source, probe, **how)

    def guard(f):
        def probe(n):
            try:
                f(n)
                return True
            except (PyMongoError, bson.errors.BSONError) as e:
                raise Fail(str(e).split(", full error")[0])
        return probe

    def nested(n):
        doc = {}
        for _ in range(n):
            doc = {"a": doc}
        return doc

    def fresh(name="c"):
        db.drop_collection(name)
        return db[name]

    base = len(bson.encode({"_id": 1, "x": ""}))
    m("document-size", guard(lambda n: fresh().insert_one({"_id": 1, "x": "a" * (n - base)})), start=100, ceiling=1 << 26, repeat=1, wrap_check=False)
    m("nesting-depth", guard(lambda n: fresh().insert_one(nested(n))), ceiling=5000)
    m("compound-index-fields", guard(lambda n: fresh().create_index([(f"f{i}", 1) for i in range(n)], name="i")), ceiling=200)
    m("indexes-per-collection", guard(lambda n: fresh().create_indexes([pymongo.IndexModel([(f"f{i}", 1)]) for i in range(n - 1)]) if n > 1 else None), ceiling=200)
    m("collection-name-length", guard(lambda n: (db.create_collection("c" * n), db.drop_collection("c" * n))), ceiling=1000)
    m("database-name-length", guard(lambda n: (cl["d" * n].c.insert_one({}), cl.drop_database("d" * n))), ceiling=300)
    # Pipeline stages are left out on purpose: this package is a debug build, where MongoDB allows 200 instead of 1,000.
    m("regex-length", guard(lambda n: list(db.c.find({"x": {"$regex": "a" * n}}).limit(1))), ceiling=1 << 20)

    def batch(n):
        r = cl.lim.command({"insert": "b", "documents": [{"_id": i} for i in range(n)], "ordered": False})
        db.drop_collection("b")
    m("batch-documents", guard(batch), ceiling=300000, repeat=1, wrap_check=False)
    cl.close()


def main():
    rec = Recorder("databases")
    only = sys.argv[1:]
    jobs = [
        ("postgresql", lambda: postgres(rec, ubuntu("postgresql-16"), UB, "/usr/lib/postgresql/16/bin")),
        ("postgresql", lambda: postgres(rec, forge("pg18", "postgresql"), CF, f"{MM}/pg18/bin")),
        ("postgresql", lambda: postgres(rec, forge("pg19", "postgresql"), CF, f"{MM}/pg19/bin")),
        ("mysql", lambda: mysql(rec, "mysql", ubuntu("mysql-server-8.0"), UB, "/usr/sbin/mysqld", ["/usr/sbin/mysqld", "--no-defaults", "--initialize-insecure", "--user=mysql"], ["--mysqlx=OFF"])),
        ("mysql", lambda: mysql(rec, "mysql", forge("mysql9", "mysql-server"), CF, conda("mysql9", "mysqld"), [conda("mysql9", "mysqld"), "--no-defaults", "--initialize-insecure", "--user=mysql"], ["--mysqlx=OFF"])),
        ("mariadb", lambda: mariadb(rec)),
        ("sqlite", lambda: sqlite(rec, ubuntu("sqlite3"), UB, "/usr/bin/sqlite3")),
        ("sqlite", lambda: sqlite(rec, forge("sqlite", "sqlite"), CF, conda("sqlite", "sqlite3"))),
        ("redis", lambda: redis_server(rec, ubuntu("redis-server"), UB, "/usr/bin/redis-server")),
        ("redis", lambda: redis_server(rec, forge("redis8", "redis-server"), CF, conda("redis8", "redis-server"))),
        ("memcached", lambda: memcached(rec, ubuntu("memcached"), UB)),
        ("mongodb", lambda: mongodb(rec, forge("mongo9", "mongodb"), CF, conda("mongo9", "mongod"))),
    ]
    for key, job in jobs:
        if only and key not in only:
            continue
        try:
            job()
        except Exception as error:
            rec.errors.append({"id": key, "error": str(error)})
            print("FAILED", key, str(error)[-900:], flush=True)
            if os.environ.get("TRACE"):
                raise
        finally:
            stop_all()
    rec.save()


def mariadb(rec):
    root = "/opt/mariadb"  # unpacked next to MySQL, which owns the same package names
    if not os.path.exists(root):
        for d in os.listdir("/tmp/debs"):
            run(["dpkg-deb", "-x", f"/tmp/debs/{d}", root])
    basedir = f"{root}/usr"
    init = ["env", f"PATH={basedir}/bin:{basedir}/sbin:{os.environ['PATH']}", f"{basedir}/bin/mariadb-install-db", "--no-defaults", f"--basedir={basedir}", "--auth-root-authentication-method=normal", "--user=mysql", "--skip-test-db"]
    said = run([f"{basedir}/sbin/mariadbd", "--version"]).stdout  # it is only unpacked, so the package list does not know it
    version = Version(re.search(r"Ver ([\d.]+)", said).group(1))
    version.package = "1:" + version + re.search(r"-MariaDB(-\S+)", said).group(1)
    mysql(rec, "mariadb", version, UB, f"{basedir}/sbin/mariadbd", init, [f"--basedir={basedir}", f"--lc-messages-dir={basedir}/share/mysql"])


if __name__ == "__main__":
    main()
