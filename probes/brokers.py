"""Message brokers and storage: RabbitMQ, NATS, Mosquitto, etcd and MinIO (the S3 API)."""

import base64
import json
import os
import socket
import struct
import sys
import time
import urllib.error
import urllib.request

from core import MM, WORK, Fail, Recorder, conda, forge, run, ubuntu, wait_until
from databases import CF, UB, popen, port, stop_all


def rabbitmq(rec, version, source, binary, path=""):
    import pika
    p, d = port(), f"{WORK}/rabbit{version}"
    os.makedirs(d)
    env = {**os.environ, "HOME": d, "RABBITMQ_NODENAME": f"r{p}@localhost", "RABBITMQ_NODE_PORT": str(p), "RABBITMQ_NODE_IP_ADDRESS": "127.0.0.1", "RABBITMQ_MNESIA_BASE": d, "RABBITMQ_LOG_BASE": d,
           "RABBITMQ_DIST_PORT": str(port()), "ERL_EPMD_PORT": str(port()), "RABBITMQ_ENABLED_PLUGINS_FILE": f"{d}/plugins", "RABBITMQ_PID_FILE": f"{d}/pid", "PATH": path + os.environ["PATH"]}
    popen([binary], f"rabbit{version}", env=env)
    params = pika.ConnectionParameters("127.0.0.1", p, heartbeat=0, blocked_connection_timeout=60)
    if not wait_until(lambda: pika.BlockingConnection(params).close() or True, 120, 1):
        raise RuntimeError(open(f"{WORK}/rabbit{version}.log").read()[-900:])
    m = lambda name, probe, **how: rec.measure(f"rabbitmq.{name}", version, source, probe, **how)

    def channel(f):
        def probe(n):
            c = pika.BlockingConnection(params)
            try:
                f(c.channel(), n)
                return True
            except Exception as e:
                text = str(e) or repr(e)
                raise Fail(getattr(e, "reply_text", None) or text)
            finally:
                try:
                    c.close()
                except Exception:
                    pass
        return probe

    def publish(ch, n):
        q = ch.queue_declare("", exclusive=True).method.queue
        ch.confirm_delivery()
        ch.basic_publish("", q, bytes(n), mandatory=True)
        if not wait_until(lambda: ch.queue_declare(q, passive=True).method.message_count == 1, 20, 0.05):
            raise Fail("the message did not arrive", "silent")
    m("message-size", channel(publish), start=1024, ceiling=1 << 28, repeat=1, wrap_check=False)

    # The name's length travels in one byte, so this limit belongs to the AMQP protocol itself.
    m("queue-name-length", channel(lambda ch, n: ch.queue_declare("q" * n, exclusive=True)), ceiling=2000)
    m("max-priority", channel(lambda ch, n: ch.queue_declare("", durable=False, exclusive=True, arguments={"x-max-priority": n})), ceiling=5000)

    def channels(n):
        c = pika.BlockingConnection(params)
        try:
            for _ in range(n):
                c.channel()
            return True
        except Exception as e:
            raise Fail(str(e) or repr(e))
        finally:
            try:
                c.close()
            except Exception:
                pass
    m("channels-per-connection", channels, ceiling=5000, repeat=1, wrap_check=False)


def nats(rec, version, source, binary):
    p = port()
    popen([binary, "-a", "127.0.0.1", "-p", str(p)], f"nats{version}")
    m = lambda name, probe, **how: rec.measure(f"nats.{name}", version, source, probe, **how)

    def talk(data):
        s = socket.create_connection(("127.0.0.1", p), timeout=20)
        try:
            f = s.makefile("rb")
            f.readline()
            s.sendall(b'CONNECT {"verbose":false,"pedantic":false}\r\n')
            try:
                s.sendall(data + b"\r\nPING\r\n")
            except OSError:
                pass
            while True:
                line = f.readline()
                if line.startswith(b"-ERR"):
                    raise Fail(line.decode().strip())
                if not line:
                    raise Fail("connection closed", "disconnect")
                if line.startswith(b"PONG"):
                    return True
        except ConnectionResetError:
            raise Fail("connection reset", "disconnect")
        finally:
            s.close()
    wait_until(lambda: talk(b"PING"), 20)
    m("message-size", lambda n: talk(b"PUB a %d\r\n" % n + bytes(n)), ceiling=1 << 26)
    m("subject-length", lambda n: talk(b"PUB " + b"a" * n + b" 1\r\nx"), ceiling=1 << 20)


def mosquitto(rec, version, source, binary):
    import paho.mqtt.client as mqtt
    p = port()
    conf = f"{WORK}/mosq{version}.conf"
    open(conf, "w").write(f"listener {p} 127.0.0.1\nallow_anonymous true\npersistence false\n")
    popen([binary, "-c", conf], f"mosq{version}")
    m = lambda name, probe, **how: rec.measure(f"mosquitto.{name}", version, source, probe, **how)

    def session(topic, payload=b"x", client_id=""):
        got, lost = [], []
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
        c.on_message = lambda *a: got.append(len(a[2].payload))
        c.on_disconnect = lambda *a: lost.append(str(a[3]))
        c.max_inflight_messages_set(0)
        ready = []
        c.on_connect = lambda *a: ready.append(str(a[3]))
        c.on_subscribe = lambda *a: ready.append("sub")
        try:
            c.connect("127.0.0.1", p, keepalive=600)
            c.loop_start()
            if not wait_until(lambda: ready or lost, 10, 0.005) or lost:
                raise Fail("the broker closed the connection", "disconnect")
            if ready[0] != "Success":
                raise Fail(f"connection refused: {ready[0]}")
            c.subscribe(topic, 1)
            wait_until(lambda: "sub" in ready or lost, 10, 0.005)
            c.publish(topic, payload, 1)
            wait_until(lambda: got or lost, 60, 0.005)
            if got:
                return got[0] == len(payload)
            raise Fail("the broker closes the connection" if lost else "the message never arrives", "disconnect" if lost else "silent")
        except (ValueError, struct.error) as e:
            raise Fail(e)
        finally:
            c.disconnect()
            c.loop_stop()
    wait_until(lambda: session("a"), 20)
    m("topic-length", lambda n: session("a" * n), ceiling=100000)
    m("topic-levels", lambda n: session("/".join(["a"] * n)), ceiling=5000)
    m("client-id-length", lambda n: session("a", client_id="c" * n), ceiling=100000)
    m("message-size", lambda n: session("a", bytes(n)), start=1024, ceiling=(1 << 28) + 10, repeat=1, wrap_check=False)


def etcd(rec, version, source, binary):
    p, q = port(), port()
    u, v = f"http://127.0.0.1:{p}", f"http://127.0.0.1:{q}"
    popen([binary, "--data-dir", f"{WORK}/etcd{version}", "--listen-client-urls", u, "--advertise-client-urls", u, "--listen-peer-urls", v, "--initial-advertise-peer-urls", v, "--initial-cluster", f"default={v}"], f"etcd{version}")
    m = lambda name, probe, **how: rec.measure(f"etcd.{name}", version, source, probe, **how)
    b = lambda x: base64.b64encode(x).decode()

    def call(path, body):
        try:
            with urllib.request.urlopen(urllib.request.Request(u + path, json.dumps(body).encode()), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise Fail(json.load(e).get("message", str(e)))
        except OSError as e:
            raise Fail(e, "disconnect")
    if not wait_until(lambda: call("/v3/kv/put", {"key": b(b"a"), "value": b(b"b")}), 40):
        raise RuntimeError("etcd did not start")
    m("value-size", lambda n: call("/v3/kv/put", {"key": b(b"a"), "value": b(bytes(n))}) and True, ceiling=1 << 25)
    m("operations-per-transaction", lambda n: call("/v3/kv/txn", {"success": [{"requestPut": {"key": b(b"k%d" % i), "value": b(b"x")}} for i in range(n)]}) and True, ceiling=5000)


def minio(rec, version, source, binary):
    import boto3
    from botocore.config import Config
    from botocore.exceptions import BotoCoreError, ClientError
    p = port()
    popen([binary, "server", f"{WORK}/minio", "--address", f"127.0.0.1:{p}"], "minio", env={**os.environ, "MINIO_ROOT_USER": "testtest", "MINIO_ROOT_PASSWORD": "testtest", "MINIO_UPDATE": "off", "MINIO_BROWSER": "off", "HOME": WORK, "MINIO_CI_CD": "1"})
    s3 = boto3.client("s3", endpoint_url=f"http://127.0.0.1:{p}", aws_access_key_id="testtest", aws_secret_access_key="testtest", region_name="us-east-1", config=Config(signature_version="s3v4", retries={"max_attempts": 1}, s3={"addressing_style": "path"}))
    if not wait_until(lambda: s3.create_bucket(Bucket="lim"), 40, 0.5):
        raise RuntimeError(open(f"{WORK}/minio.log").read()[-800:])
    m = lambda name, probe, **how: rec.measure(f"minio.{name}", version, source, probe, **how)

    def guard(f):
        def probe(n):
            try:
                return f(n) is not False
            except ClientError as e:
                raise Fail(f"{e.response['Error'].get('Code')}: {e.response['Error'].get('Message')}")
            except BotoCoreError as e:
                raise Fail(e)
        return probe
    parts = lambda n: "/".join(["a" * 200] * (n // 201) + (["a" * (n % 201)] if n % 201 else ["a"][: 0]))

    def key(n):
        k = ("a" * 100 + "/") * (n // 101)
        k = (k + "b" * (n - len(k))) if n > len(k) else k[:-1] + "b"
        s3.put_object(Bucket="lim", Key=k, Body=b"x")
        s3.delete_object(Bucket="lim", Key=k)
    m("object-key-length", guard(key), ceiling=10000)
    m("bucket-name-length", guard(lambda n: (s3.create_bucket(Bucket="b" * n), s3.delete_bucket(Bucket="b" * n))), start=3, ceiling=1000)
    m("metadata-size", guard(lambda n: s3.put_object(Bucket="lim", Key="m", Body=b"x", Metadata={"a": "b" * (n - 1)})), start=2, ceiling=100000)
    m("tags-per-object", guard(lambda n: s3.put_object_tagging(Bucket="lim", Key="m", Tagging={"TagSet": [{"Key": f"k{i}", "Value": "v"} for i in range(n)]})), ceiling=1000)
    m("tag-key-length", guard(lambda n: s3.put_object_tagging(Bucket="lim", Key="m", Tagging={"TagSet": [{"Key": "k" * n, "Value": "v"}]})), ceiling=5000)
    m("tag-value-length", guard(lambda n: s3.put_object_tagging(Bucket="lim", Key="m", Tagging={"TagSet": [{"Key": "k", "Value": "v" * n}]})), ceiling=5000)
    up = s3.create_multipart_upload(Bucket="lim", Key="mp")["UploadId"]
    m("multipart-part-number", guard(lambda n: s3.upload_part(Bucket="lim", Key="mp", UploadId=up, PartNumber=n, Body=b"x")), ceiling=1 << 20)
    m("delete-objects-per-request", guard(lambda n: s3.delete_objects(Bucket="lim", Delete={"Objects": [{"Key": f"d{i}"} for i in range(n)]})), ceiling=20000)

    def presign(n):
        s3.put_object(Bucket="lim", Key="m", Body=b"x")
        url = s3.generate_presigned_url("get_object", Params={"Bucket": "lim", "Key": "m"}, ExpiresIn=n)
        try:
            urllib.request.urlopen(url, timeout=20).read()
            return True
        except urllib.error.HTTPError as e:
            import re
            raise Fail(re.sub(r"<[^>]+>", " ", e.read().decode())[:200])
    m("presigned-url-seconds", presign, start=60, ceiling=1 << 26)

    if rec.wanted("minio.list-objects-page"):
        for i in range(1100):
            s3.put_object(Bucket="lim", Key=f"list/{i}", Body=b"")
    m("list-objects-page", lambda n: ((got := s3.list_objects_v2(Bucket="lim", Prefix="list/", MaxKeys=n)["KeyCount"]) == n, f"no error: the page has only {got}", "silent"), ceiling=1100)


def main():
    rec = Recorder("brokers")
    only = sys.argv[1:]
    jobs = [
        ("rabbitmq", lambda: rabbitmq(rec, ubuntu("rabbitmq-server"), UB, "/usr/lib/rabbitmq/bin/rabbitmq-server")),
        ("rabbitmq", lambda: rabbitmq(rec, forge("rabbit", "rabbitmq-server"), CF, conda("rabbit", "rabbitmq-server"), f"{MM}/rabbit/bin:")),
        ("nats", lambda: nats(rec, ubuntu("nats-server"), UB, "/usr/sbin/nats-server")),
        ("nats", lambda: nats(rec, forge("nats", "nats-server"), CF, conda("nats", "nats-server"))),
        ("mosquitto", lambda: mosquitto(rec, ubuntu("mosquitto"), UB, "/usr/sbin/mosquitto")),
        ("mosquitto", lambda: mosquitto(rec, forge("mosquitto", "mosquitto"), CF, f"{MM}/mosquitto/sbin/mosquitto")),
        ("etcd", lambda: etcd(rec, ubuntu("etcd-server"), UB, "/usr/bin/etcd")),
        ("etcd", lambda: etcd(rec, forge("etcd", "etcd"), CF, conda("etcd", "etcd"))),
        ("minio", lambda: minio(rec, "-".join(forge("minio", "minio-server").split(".")[:3]), CF, conda("minio", "minio"))),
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


if __name__ == "__main__":
    main()
