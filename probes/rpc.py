"""gRPC in Python and Node.js: the largest message each side accepts, and the largest metadata."""

import json
import sys

from core import Recorder, conda, optional
from http_apps import PY, pip_version
from runtimes import program

# The other side has its own limit switched off, so only one limit is tested at a time.
PYTHON = """import sys, grpc
from concurrent import futures
n, what = int(sys.argv[1]), %r
BIG = [('grpc.max_receive_message_length', -1), ('grpc.max_send_message_length', -1), ('grpc.max_metadata_size', 1 << 26), ('grpc.absolute_max_metadata_size', 1 << 26)]
class H(grpc.GenericRpcHandler):
    def service(self, d):
        def f(q, c):
            if what == 'answer': return b'a' * n
            if what == 'metadata': return str(len(dict(c.invocation_metadata()).get('x', ''))).encode()
            return str(len(q)).encode()
        return grpc.unary_unary_rpc_method_handler(f)
s = grpc.server(futures.ThreadPoolExecutor(2), handlers=[H()], options=[] if what != 'answer' else BIG)
p = s.add_insecure_port('127.0.0.1:0'); s.start()
c = grpc.insecure_channel(f'127.0.0.1:{p}', options=[] if what == 'answer' else BIG).unary_unary('/t/t')
try:
    r = c(b'a' * n if what == 'request' else b'', metadata=[('x', 'a' * n)] if what == 'metadata' else None, timeout=60)
    got = len(r) if what == 'answer' else int(r)
    print('OK' if got == n else f'SILENT the other side got {got} of {n}')
except grpc.RpcError as e:
    print('FAIL', e.code().name + ':', e.details())
s.stop(0)
"""
NODE = """import { createRequire } from 'node:module';
const g = createRequire('/opt/js/')('@grpc/grpc-js'), n = +process.argv[2], what = %r;
const BIG = { 'grpc.max_receive_message_length': -1, 'grpc.max_send_message_length': -1, 'grpc.max_metadata_size': 1 << 26 }, raw = (b) => b;
const def = { t: { path: '/t/t', requestStream: false, responseStream: false, requestSerialize: raw, requestDeserialize: raw, responseSerialize: raw, responseDeserialize: raw } };
const s = new g.Server(what === 'answer' ? BIG : {});
s.addService(def, { t: (c, cb) => cb(null, what === 'answer' ? Buffer.alloc(n, 97) : Buffer.from(String(what === 'metadata' ? String(c.metadata.get('x')[0] ?? '').length : c.request.length))) });
s.bindAsync('127.0.0.1:0', g.ServerCredentials.createInsecure(), (e, port) => {
  const c = new g.Client(`127.0.0.1:${port}`, g.credentials.createInsecure(), what === 'answer' ? {} : BIG), m = new g.Metadata();
  if (what === 'metadata') m.set('x', 'a'.repeat(n));
  c.makeUnaryRequest('/t/t', raw, raw, what === 'request' ? Buffer.alloc(n, 97) : Buffer.alloc(0), m, { deadline: Date.now() + 60000 }, (e, r) => {
    const got = e ? 0 : what === 'answer' ? r.length : +r;
    console.log(e ? `FAIL ${g.status[e.code]}: ${e.details}` : got === n ? 'OK' : `SILENT the other side got ${got} of ${n}`);
    process.exit();
  });
});
"""
LIMITS = [("request-message-size", "request", dict(ceiling=1 << 27, repeat=1)), ("answer-message-size", "answer", dict(ceiling=1 << 27, repeat=1)), ("metadata-size", "metadata", dict(ceiling=1 << 23))]


def main():
    rec = Recorder("rpc")
    only = sys.argv[1:]
    js = optional()(lambda: json.load(open("/opt/js/node_modules/@grpc/grpc-js/package.json"))["version"])()
    for key, version, source, cmd, text, suffix in (("grpc-python", pip_version("grpcio"), "pypi", [PY], PYTHON, ".py"), ("grpc-node", js, "npm", [conda("node24", "node")], NODE, ".mjs")):
        if only and key not in only:
            continue
        for name, what, how in LIMITS:
            rec.measure(f"{key}.{name}", version, source, program(cmd, text.replace("%r", repr(what), 1), suffix, f"run-{key}-{what}"), **how)
    rec.save()


if __name__ == "__main__":
    main()
