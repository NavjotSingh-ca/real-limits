// Real questions and error messages, and the limit that should be among the first three answers.
import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";

const ASK = {
  "nginx 400 Request Header Or Cookie Too Large": "nginx.header-size", "nginx url too long 414": "nginx.url-length", "413 Request Entity Too Large nginx": "nginx.body-size", "upstream sent too big header while reading response header from upstream": "nginx.response-header-size",
  "nginx 504 gateway timeout slow backend": "nginx.app-response-wait", "PayloadTooLargeError: request entity too large express": "express.json-body-size", "node random 502 behind load balancer keepalive": "node.keepalive-idle", "stdout maxBuffer length exceeded": "node.exec-output-bytes",
  "max url length chrome": "chromium.page-url-length", "how many cookies per domain in chrome": "chromium.cookies-per-site", "localStorage quota firefox": "firefox.localstorage-characters", "canvas is blank when too large chrome": "chromium.canvas-square-side", "setTimeout fires immediately": "node.settimeout-delay-ms",
  "too many SQL variables": "sqlite.query-parameters", "postgres column names cut off": "postgresql.identifier-length", "bind message has 70000 parameter formats postgres number of parameters must be between 0 and 65535": "postgresql.query-parameters", "index row size 2712 exceeds btree version 4 maximum 2704": "postgresql.indexed-text-length", "pg_notify payload string too long": "postgresql.notify-payload", "remaining connection slots are reserved": "postgresql.connections",
  "GROUP_CONCAT truncated": "mysql.group-concat-length", "Specified key was too long; max key length is 3072 bytes": "mysql.indexed-varchar-utf8mb4", "mysql packet too large max_allowed_packet": "mysql.query-size", "memcached item expires immediately": "memcached.ttl-seconds", "mongodb nesting depth": "mongodb.nesting-depth", "BSONObj size is invalid 16MB document": "mongodb.document-size", "redis max value size": "redis.value-size",
  "rabbitmq message size": "rabbitmq.message-size", "nats maximum payload": "nats.message-size", "s3 key too long": "minio.object-key-length", "etcdserver: request is too large": "etcd.value-size", "presigned url expiry s3": "minio.presigned-url-seconds",
  "bcrypt 72 bytes": "bcrypt-npm.password-bytes", "argument list too long": "linux.all-arguments-bytes", "File name too long": "linux.filename-bytes", "pasted token cut off in terminal": "linux.terminal-line-characters", "exit code 256 becomes 0": "bash.exit-code", "subprocess hangs pipe": "linux.pipe-buffer-bytes",
  "php uploads only 20 files": "php.files-per-request", "php $_POST missing fields": "php.form-fields", "php upload_max_filesize": "php.upload-file-size", "query string array becomes object qs": "qs.array-items", "Next.js server action Body exceeded 1 MB limit": "nextjs.server-action-body-size", "django RequestDataTooBig": "django.body-size", "Kestrel Request body too large": "kestrel.body-size",
  "bufio.Scanner: token too long": "go.scanner-line-bytes", "Exceeds the limit (4300 digits) for integer string conversion": "python.int-text-digits", "maximum recursion depth exceeded python": "python.recursion-depth", "code too large java": "java.array-literal-ints", "requests python default timeout": "requests.wait-for-response", "curl maximum redirects followed": "curl.redirects",
  "Result window is too large, from + size must be less than or equal to: [10000]": "opensearch.result-window", "elasticsearch more than 10000 results": "opensearch.result-window", "Limit of total fields [1000] has been exceeded": "opensearch.fields-per-index", "immense term bytes can be at most 32766 in length": "opensearch.keyword-size",
  "metadata.annotations: Too long: must have at most 262144 bytes": "kubernetes.kubectl-apply-size", "k8s configmap size limit": "kubernetes.configmap-size", "kubernetes port name must be no more than 15 characters": "kubernetes.port-name-length", "helm secret too long": "kubernetes.secret-size", "provided port is not in the valid range. The range of valid ports is 30000-32767": "kubernetes.node-port",
  "RESOURCE_EXHAUSTED: Received message larger than max (4194305 vs. 4194304)": "grpc-python.request-message-size", "grpc 4mb limit node": "grpc-node.request-message-size", "smtp 552 message size exceeds fixed limit": "postfix.message-size", "axum body limit": "axum.body-size", "rocket 400 bad request long text": "rocket.text-body-size", "nestjs request entity too large": "nestjs.json-body-size",
  "tomcat Request header is too large": "tomcat.header-size", "gunicorn request line too large": "gunicorn.url-length", "caddy header size": "caddy.header-size", "websocket max payload size exceeded ws": "ws.message-size", "socket.io disconnects on large message": "socket.io.message-size", "certificate CN too long 64": "openssl.common-name-characters",
};
const cli = new URL("../bin/real-limits.mjs", import.meta.url).pathname;

for (const [question, id] of Object.entries(ASK)) {
  test(question, () => {
    const found = JSON.parse(execFileSync("node", [cli, "--json", ...question.split(" ")], { encoding: "utf8", maxBuffer: 1e8 })).limits.slice(0, 3).map((l) => l.id);
    assert.ok(found.includes(id), `wanted ${id}, got ${found.join(", ")}`);
  });
}

// These must be right at the first place: agents often read only one answer.
const FIRST = {
  "nginx 413": /^nginx\.body-size/, "413 Request Entity Too Large": /^nginx\.body-size/, "nginx 502": /^nginx\.response-header/, "502 bad gateway": /^nginx\.response-header/, "express 413": /^express\.(json|raw)/, "node 431": /^node\.header/, "nginx 414": /^nginx\.url-length/,
  "413 Request Entity Too Large nginx": /^nginx\.body-size/, "431 cookies": /^(caddy|node|bun)\.header-size/, "ERR_CONNECTION_RESET upload 5 MB express": /^express\.(json|raw)-body-size/, "OSError: [Errno 36] File name too long": /^linux\.filename-bytes/, "Argument list too long": /^linux\..*argument/,
  "java.lang.IllegalArgumentException: Request header is too large": /^tomcat\.header/, "Error: request entity too large at readStream (/app/node_modules/raw-body/index.js:163:17)": /^express\.(json|raw)/, "node18 max header size": /^node\.header/, "requests hangs forever": /^requests\.wait/, "maximum number of cookies per domain": /^chromium\.cookies-per-site/,
  "psycopg2.errors.StringDataRightTruncation: value too long for type character varying(255)": /^postgresql\.varchar/, "prisma P2035 too many bind variables in prepared statement, expected maximum of 32767, received 32768": /^postgresql\.query-parameters/, "Row size too large 65535 mysql": /^mysql\.varchar-latin1/, "Nginx returns 502 after login when setting a big cookie": /^nginx\.response-header-size/,
};
const ask = (question) => JSON.parse(execFileSync("node", [cli, "--json", ...question.split(" ")], { encoding: "utf8", maxBuffer: 1e8 }));
for (const [question, id] of Object.entries(FIRST)) test(`first: ${question}`, () => assert.match(ask(question).limits[0]?.id ?? "nothing", id));

test("no wrong matches for hosting platforms and open files", () => {
  for (const [question, says] of Object.entries({ "payload too large lambda": /AWS Lambda/, "cloudflare 413 upload 100MB": /Cloudflare/, "too many open files": /ulimit/ })) {
    const r = ask(question);
    assert.match(r.not_in_this_data, says);
    assert.equal(r.limits.length, 0);
  }
  assert.equal(ask("cloudflare in front of nginx 413").limits[0].id, "nginx.body-size");
});
