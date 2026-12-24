"""Kubernetes (the API server and kubectl) and OpenSearch, with default settings."""

import base64
import json
import os
import re
import subprocess
import sys

import requests

from core import MM, WORK, Fail, Recorder, conda, optional, run, wait_until, write
from databases import CF, popen, port, stop_all

requests.packages.urllib3.disable_warnings()


def noise(n):
    return "a" * n


# ---- Kubernetes --------------------------------------------------------------------------------

def start_kubernetes():
    """etcd and kube-apiserver are enough: every limit here is checked when an object is saved."""
    d, e, p = f"{WORK}/k8s", port(), port()
    os.makedirs(d)
    popen([conda("etcd", "etcd"), "--data-dir", f"{d}/etcd", "--listen-client-urls", f"http://127.0.0.1:{e}", "--advertise-client-urls", f"http://127.0.0.1:{e}", "--listen-peer-urls", f"http://127.0.0.1:{port()}"], "k8s-etcd")
    run(["openssl", "genrsa", "-out", f"{d}/sa.key", "2048"])
    write("k8s/tokens.csv", 'secret,admin,1,"system:masters"\n')
    popen([conda("k8s", "kube-apiserver"), f"--etcd-servers=http://127.0.0.1:{e}", f"--secure-port={p}", f"--cert-dir={d}/certs", f"--token-auth-file={d}/tokens.csv", "--service-account-issuer=https://localhost",
           f"--service-account-key-file={d}/sa.key", f"--service-account-signing-key-file={d}/sa.key", "--service-cluster-ip-range=10.0.0.0/16", "--authorization-mode=RBAC", "--bind-address=127.0.0.1", "--disable-admission-plugins=ServiceAccount"], "k8s-api")
    web = requests.Session()
    web.trust_env = False  # no proxy and no other certificates from the environment
    web.verify, web.headers["Authorization"] = False, "Bearer secret"
    base = f"https://127.0.0.1:{p}"
    if not wait_until(lambda: web.get(f"{base}/readyz", timeout=3).status_code == 200, 90, 1):
        raise RuntimeError(open(f"{WORK}/k8s-api.log").read()[-900:])
    wait_until(lambda: web.get(f"{base}/api/v1/namespaces/default", timeout=3).status_code == 200, 60, 1)
    return web, base


def kubectl_apply(web, base, *flags):
    """kubectl apply of a ConfigMap with n bytes in it."""
    kube = write("k8s/config", json.dumps({"apiVersion": "v1", "kind": "Config", "current-context": "x", "contexts": [{"name": "x", "context": {"cluster": "x", "user": "x"}}], "users": [{"name": "x", "user": {"token": "secret"}}], "clusters": [{"name": "x", "cluster": {"server": base, "insecure-skip-tls-verify": True}}]}))

    def probe(n):
        f = write("k8s/thing.json", json.dumps({"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "applied", "namespace": "default"}, "data": {"a": noise(n)}}))
        r = run([conda("k8s", "kubectl"), f"--kubeconfig={kube}", "apply", *flags, "-f", f], timeout=120)
        web.delete(f"{base}/api/v1/namespaces/default/configmaps/applied")
        if r.returncode:
            raise Fail(re.sub(r"^.*?is invalid: ", "", r.stderr.strip().split("\n")[-1]))
        return True
    return probe


def kubernetes(rec, version):
    web, base = start_kubernetes()
    m = lambda name, probe, **how: rec.measure(f"kubernetes.{name}", version, CF, probe, **how)
    core = f"{base}/api/v1"
    count = [0]

    def create(url, thing):
        """Saves an object, then removes it again."""
        r = web.post(url, json=thing, timeout=60)
        if r.status_code >= 300:
            text = r.json().get("message", r.text) if "json" in r.headers.get("content-type", "") else r.text
            raise Fail(re.sub(r"a{20,}", "aaa…", re.sub(r"^.*? is invalid: ", "", text.replace("\n", " ")))[:300])
        if "dryRun" not in url:
            web.delete(f"{url}/{r.json()['metadata']['name']}", json={"gracePeriodSeconds": 0}, timeout=60)
        return True

    def named():
        count[0] += 1
        return f"x{count[0]}"

    ns = f"{core}/namespaces/default"
    config = lambda **k: {"kind": "ConfigMap", "apiVersion": "v1", "metadata": {"name": named(), **k.pop("meta", {})}, **k}
    m("configmap-size", lambda n: create(f"{ns}/configmaps", config(data={"a": noise(n)})), ceiling=1 << 23, repeat=1)
    m("secret-size", lambda n: create(f"{ns}/secrets", {"kind": "Secret", "metadata": {"name": named()}, "data": {"a": base64.b64encode(b"a" * n).decode()}}), ceiling=1 << 23, repeat=1)
    m("annotations-size", lambda n: create(f"{ns}/configmaps", config(meta={"annotations": {"a": noise(n - 1)}})), start=2, ceiling=1 << 22, repeat=1)
    m("label-value-length", lambda n: create(f"{ns}/configmaps", config(meta={"labels": {"a": noise(n)}})), ceiling=5000)
    m("label-name-length", lambda n: create(f"{ns}/configmaps", config(meta={"labels": {noise(n): "a"}})), ceiling=5000)
    m("object-name-length", lambda n: create(f"{ns}/configmaps", {"metadata": {"name": noise(n)}}), ceiling=5000)
    m("configmap-key-length", lambda n: create(f"{ns}/configmaps", config(data={noise(n): "a"})), ceiling=5000)
    m("namespace-name-length", lambda n: create(f"{core}/namespaces?dryRun=All", {"metadata": {"name": noise(n)}}), ceiling=5000)  # nothing here would clean up real ones
    m("service-name-length", lambda n: create(f"{ns}/services", {"metadata": {"name": noise(n)}, "spec": {"ports": [{"port": 80}]}}), ceiling=5000)
    m("node-port", lambda n: create(f"{ns}/services", {"metadata": {"name": named()}, "spec": {"type": "NodePort", "ports": [{"port": 80, "nodePort": n}]}}), start=30000, ceiling=70000, wrap_check=False)

    def pod(name="c", port_name="p", **spec):
        return {"metadata": {"name": named()}, "spec": {"containers": [{"name": name, "image": "x", "ports": [{"containerPort": 80, "name": port_name}]}], **spec}}
    m("container-name-length", lambda n: create(f"{ns}/pods", pod(noise(n))), ceiling=5000)
    m("port-name-length", lambda n: create(f"{ns}/pods", pod(port_name=noise(n))), ceiling=5000)
    m("pod-hostname-length", lambda n: create(f"{ns}/pods", pod(hostname=noise(n))), ceiling=5000)
    template = lambda: {"spec": {"restartPolicy": "Never", "containers": [{"name": "c", "image": "x"}]}}
    m("cronjob-name-length", lambda n: create(f"{base}/apis/batch/v1/namespaces/default/cronjobs", {"metadata": {"name": noise(n)}, "spec": {"schedule": "0 0 * * *", "jobTemplate": {"spec": {"template": template()}}}}), ceiling=5000)

    # The largest object of a type you define yourself: what etcd accepts, since there is no other check.
    web.post(f"{base}/apis/apiextensions.k8s.io/v1/customresourcedefinitions", json={"metadata": {"name": "things.example.com"}, "spec": {"group": "example.com", "scope": "Namespaced", "names": {"plural": "things", "singular": "thing", "kind": "Thing"},
             "versions": [{"name": "v1", "served": True, "storage": True, "schema": {"openAPIV3Schema": {"type": "object", "properties": {"spec": {"type": "object", "x-kubernetes-preserve-unknown-fields": True}}}}}]}})
    things = f"{base}/apis/example.com/v1/namespaces/default/things"
    wait_until(lambda: web.get(things, timeout=3).status_code == 200, 30, 1)
    m("custom-resource-size", lambda n: create(things, {"apiVersion": "example.com/v1", "kind": "Thing", "metadata": {"name": named()}, "spec": {"a": noise(n)}}), ceiling=1 << 23, repeat=1)

    # kubectl apply keeps a copy of the whole object in an annotation.
    m("kubectl-apply-size", kubectl_apply(web, base), ceiling=1 << 23, repeat=1)


# ---- OpenSearch --------------------------------------------------------------------------------

def start_opensearch():
    home, d, p = f"{MM}/os/libexec/opensearch", f"{WORK}/opensearch", port()
    os.makedirs(f"{d}/config")
    subprocess.run(["cp", "-r", f"{home}/config/.", f"{d}/config/"], check=True)
    write("opensearch/config/opensearch.yml", f"path.data: {d}/data\npath.logs: {d}/logs\nhttp.port: {p}\ntransport.port: {port()}\ndiscovery.type: single-node\ncluster.routing.allocation.disk.threshold_enabled: false\n")
    os.makedirs(f"{d}/logs")
    os.makedirs(f"{home}/plugins", exist_ok=True)  # the package leaves this empty folder out
    options = open(f"{d}/config/jvm.options").read()
    write("opensearch/config/jvm.options", options.replace("logs/", f"{d}/logs/"))  # its own folder is not writable here
    subprocess.run(["chown", "-R", "nobody", d], check=True)
    env = {**os.environ, "OPENSEARCH_PATH_CONF": f"{d}/config", "OPENSEARCH_JAVA_OPTS": "-Xms1500m -Xmx1500m", "OPENSEARCH_JAVA_HOME": f"{MM}/os/lib/jvm", "HOME": d}
    popen([f"{home}/bin/opensearch"], "opensearch", user=65534, env=env)
    base = f"http://127.0.0.1:{p}"
    if not wait_until(lambda: requests.get(base, timeout=3).status_code == 200, 120, 1):
        raise RuntimeError(open(f"{WORK}/opensearch.log").read()[-1500:])

    def call(method, path, body=None, raw=None):
        r = requests.request(method, base + path, json=body, data=raw, headers={"Content-Type": "application/json"} if raw else {}, timeout=120)
        if r.status_code >= 300:
            try:
                error = r.json()["error"]
                cause = error if isinstance(error, str) else error
                while isinstance(cause, dict) and isinstance(cause.get("caused_by"), dict):
                    cause = cause["caused_by"]
                if isinstance(error, dict) and error.get("root_cause") and cause is error:
                    cause = error["root_cause"][0]
                text = cause if isinstance(cause, str) else f"{cause['type']}: {cause['reason']}"
            except (ValueError, KeyError):
                text = f"HTTP {r.status_code}"
            raise Fail(text[:400])
        return r.json()

    def index(settings=None, mappings=None, name="lim"):
        requests.delete(f"{base}/{name}")
        call("PUT", f"/{name}", {"settings": {"number_of_replicas": 0, **(settings or {})}, "mappings": mappings or {}})
        return True
    return base, call, index


KINDS = {"properties": {"k": {"type": "keyword"}, "n": {"type": "integer"}, "t": {"type": "text"}, "o": {"type": "nested", "properties": {"n": {"type": "integer"}}}}}


def tests(call, index, settings=None):
    """name: test. `settings` are index settings, to test that a raised limit works."""
    def nest(n):
        inner = {"type": "integer"}
        for _ in range(n - 1):
            inner = {"properties": {"a": inner}}
        return index(settings, {"properties": {"a": inner}})
    put = lambda doc: call("POST", "/lim/_doc?refresh=true", doc) and True
    find = lambda body: call("POST", "/lim/_search", body) and True
    return {
        "fields-per-index": lambda n: index(settings, {"properties": {f"f{i}": {"type": "integer"} for i in range(n)}}),
        "field-nesting": nest,
        "nested-fields-per-index": lambda n: index(settings, {"properties": {f"f{i}": {"type": "nested"} for i in range(n)}}),
        "nested-objects-per-document": lambda n: put({"o": [{"n": 1}] * n}),
        "result-window": lambda n: find({"from": 0, "size": n}),
        "terms-per-query": lambda n: find({"query": {"terms": {"n": list(range(n))}}}),
        "bool-clauses": lambda n: find({"query": {"bool": {"should": [{"term": {"n": i}} for i in range(n)]}}}),
        "inner-hits-window": lambda n: find({"query": {"nested": {"path": "o", "query": {"match_all": {}}, "inner_hits": {"size": n}}}}),
        "regex-length": lambda n: find({"query": {"regexp": {"k": "a" * n}}}),
        "aggregation-buckets": lambda n: find({"size": 0, "aggs": {"h": {"histogram": {"field": "n", "interval": 1, "min_doc_count": 0, "extended_bounds": {"min": 1, "max": n}}}}}),
        "keyword-size": lambda n: put({"k": "a" * n}),
    }


def opensearch(rec, version):
    base, call, index = start_opensearch()
    t = tests(call, index)
    m = lambda name, probe=None, **how: rec.measure(f"opensearch.{name}", version, CF, probe or t[name], **how)

    m("index-name-length", lambda n: index(name="a" * n), ceiling=5000)
    requests.delete(f"{base}/a*")
    m("fields-per-index", ceiling=20000, repeat=1)
    m("field-nesting", ceiling=500)
    m("nested-fields-per-index", ceiling=2000)
    m("shards-per-node", lambda n: index({"number_of_shards": n}), ceiling=3000, repeat=0, wrap_check=False)
    index(mappings=KINDS)
    m("keyword-size", ceiling=1 << 20)
    m("document-id-length", lambda n: call("PUT", "/lim/_doc/" + "a" * n, {}) and True, ceiling=5000)
    m("nested-objects-per-document", ceiling=100000, repeat=1)
    call("POST", "/lim/_doc?refresh=true", {"n": 1, "t": "hello"})
    m("result-window", ceiling=1 << 20)
    m("terms-per-query", ceiling=1 << 20, repeat=1)
    m("bool-clauses", ceiling=1 << 17, repeat=1)
    m("inner-hits-window", ceiling=5000)
    m("regex-length", ceiling=100000)
    m("aggregation-buckets", ceiling=1 << 20, repeat=1)
    m("request-body-size", lambda n: call("POST", "/lim/_search", raw=b'{"size":0}' + b" " * (n - 10)) and True, start=11, ceiling=1 << 28, repeat=1, wrap_check=False)
    m("url-length", lambda n: call("GET", "/lim/_search?q=" + "a" * (n - 15)) and True, start=16, ceiling=1 << 20)


def main():
    rec = Recorder("platforms")
    only = sys.argv[1:]
    ask = optional(subprocess.CompletedProcess([], 1, "", ""))(run)
    k = ask([conda("k8s", "kube-apiserver"), "--version"]).stdout.split("v")[-1].strip()
    o = ask([f"{MM}/os/libexec/opensearch/bin/opensearch", "--version"], env={**os.environ, "OPENSEARCH_JAVA_HOME": f"{MM}/os/lib/jvm"}).stdout
    for key, job in (("kubernetes", lambda: kubernetes(rec, k)), ("opensearch", lambda: opensearch(rec, re.search(r"Version: ([\d.]+)", o).group(1)))):
        if only and key not in only:
            continue
        try:
            job()
        except Exception as error:
            rec.errors.append({"id": key, "error": str(error)})
            print("FAILED", key, str(error)[-1500:], flush=True)
            if os.environ.get("TRACE"):
                raise
        finally:
            stop_all()
    rec.save()


if __name__ == "__main__":
    main()
