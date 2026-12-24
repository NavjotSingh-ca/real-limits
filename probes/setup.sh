#!/bin/bash
# Installs everything the tests run. Use a throwaway Ubuntu 24.04 container and run it as root:
#
#   docker run -it --rm --privileged --ulimit stack=8388608 -v "$PWD:/real-limits" ubuntu:24.04 bash
#   /real-limits/probes/setup.sh
#
# Without anything else it installs the versions behind the published numbers. LATEST=1 installs the newest ones.
# It needs about 30 GB. GitHub runs this same script every month: .github/workflows/measure.yml
set -eu
export DEBIAN_FRONTEND=noninteractive
HERE=$(cd "$(dirname "$0")" && pwd)
LATEST=${LATEST:-}
say() { echo; echo "== $(date +%T) $*"; }
retry() { for i in 1 2 3 4; do "$@" && return; sleep $((i * 10)); done; return 1; }
# The monthly run (LATEST=1) has nobody looking. One program that can't be installed must not stop the others then:
# it is left out, and the report says that it was not measured.
try() { "$@" || { [ -n "$LATEST" ] && echo "NOT INSTALLED: $*" >&2; }; }

say "Ubuntu packages"
printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d && chmod +x /usr/sbin/policy-rc.d  # nothing starts by itself
retry apt-get update -qq
retry apt-get install -y -qq -o Dpkg::Options::=--force-confold nginx apache2 haproxy caddy lighttpd varnish squid h2o trafficserver tomcat10 jetty9 postgresql mysql-server sqlite3 redis-server memcached \
  rabbitmq-server mosquitto nats-server etcd-server postfix php8.3-cli puma ruby-rack uwsgi-core uwsgi-plugin-python3 openssh-server zsh dash mawk git curl wget openssl bind9-dnsutils default-jdk-headless \
  python3-venv zstd bzip2 xz-utils ca-certificates liburing2 libpmem1 libaio1t64 procps iproute2 gawk libgtk-3-0t64 libx11-xcb1 libasound2t64 libxt6t64 > /dev/null

# MariaDB has the same package names as MySQL, so it is only unpacked.
mkdir -p /opt/mariadb /tmp/mariadb && chmod 777 /tmp/mariadb && cd /tmp/mariadb
retry apt-get download -qq mariadb-server mariadb-server-core mariadb-client mariadb-client-core
for f in *.deb; do dpkg -x "$f" /opt/mariadb; done

say "Newer versions, each in its own conda environment"
mkdir -p /opt/mm && cd /opt/mm
retry sh -c 'curl -fsSL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar xj bin/micromamba'
export MAMBA_ROOT_PREFIX=/opt/mm/root
# name, the version behind the published numbers, and what to install for LATEST=1
while IFS='|' read -r name fixed newest; do
  specs=$fixed; [ -n "$LATEST" ] && specs=$newest
  try retry /opt/mm/bin/micromamba create -y -q -n $name -c conda-forge $specs < /dev/null
done <<'LIST'
nginx|nginx=1.31.11|nginx
caddy|caddy=2.11.9|caddy
traefik|traefik=3.8.3|traefik
lighttpd|lighttpd=1.4.84|lighttpd
pg18|postgresql=18.7|postgresql=18
pg19|postgresql=19.0|postgresql
mysql9|mysql-server=9.7.4 mysql-client|mysql-server mysql-client
sqlite|sqlite=3.55.0|sqlite
redis8|redis-server=8.12.2|redis-server
mongo9|mongodb=9.0.9|mongodb
node18|nodejs=18.20.5|nodejs=18
node20|nodejs=20.20.2|nodejs=20
node24|nodejs=24.24.0|nodejs=24
node26|nodejs=26.15.1|nodejs
bun|bun=1.4.5|bun
deno|deno=2.9.8|deno
go|go=1.27.5|go
jdk|openjdk=27.0.1.1|openjdk
ruby|ruby=4.0.10|ruby
php|php=8.6.1|php
py310|python=3.10.22 pip|python=3.10 pip
py313|python=3.13|python=3.13
py315|python=3.15.3 pip|python pip
rust|rust=1.100.1 c-compiler|rust c-compiler
dn|dotnet-sdk=11.0.100 dotnet-aspnetcore=11.0.0 dotnet=11.0.100|dotnet-sdk dotnet-aspnetcore dotnet
firefox|firefox=162.0 geckodriver|firefox geckodriver
git|git=2.56.1|git
curl|curl=8.24.0|curl
etcd|etcd=3.7.5|etcd
nats|nats-server=2.15.4|nats-server
rabbit|rabbitmq-server=4.4.2|rabbitmq-server
mosquitto|mosquitto=2.0.20|mosquitto
minio|minio-server=2025.10.15.17.29.55|minio-server
k8s|kubernetes-server=1.38.0 kubernetes-client=1.38.0|kubernetes-server kubernetes-client
os|opensearch=3.10.1|opensearch
LIST
/opt/mm/bin/micromamba clean -a -y -q || true
export PATH="/opt/mm/root/envs/node24/bin:$PATH"

# With LATEST=1 the version behind each name is left out.
libraries() { if [ -n "$LATEST" ]; then for x in "$@"; do echo "$x" | sed -E 's/(.)@[0-9].*$/\1@latest/; s/==.*$//'; done; else printf '%s\n' "$@"; fi; }

say "Libraries for Node.js"
mkdir -p /opt/js && cd /opt/js && echo '{"private":true}' > package.json
node_libraries() { retry npm install --no-audit --no-fund --loglevel=error "$@" || { [ -n "$LATEST" ] && for x in "$@"; do try npm install --no-audit --no-fund --loglevel=error --legacy-peer-deps "$x"; done; }; }
node_libraries $(libraries express@5.3.0 fastify@5.12.10 koa@3.3.1 koa-bodyparser@4.4.1 @hapi/hapi@21.4.15 multer@2.5.0 busboy@1.6.0 formidable@3.5.4 qs@6.17.2 semver@7.8.6 ws@8.23.4 \
  socket.io@4.8.4 socket.io-client@4.8.4 axios@1.22.0 got@16.3.2 node-fetch@3.3.2 superagent@10.4.2 bcrypt@6.0.0 bcryptjs@3.0.3 hono@5.0.4 @hono/node-server@2.1.13 \
  @nestjs/core@12.7.4 @nestjs/common@12.7.4 @nestjs/platform-express@12.7.4 @grpc/grpc-js@1.14.7) reflect-metadata rxjs
mkdir -p /opt/next && cp -r "$HERE"/apps/next/. /opt/next && cd /opt/next
[ -z "$LATEST" ] || sed -i -E 's/("(next|react|react-dom)": *)"[^"]*"/\1"latest"/g' package.json
next_app() { retry npm install --no-audit --no-fund --loglevel=error && NEXT_TELEMETRY_DISABLED=1 npx next build > /dev/null; }
try next_app

say "Libraries for Python"
/opt/mm/root/envs/py313/bin/python -m venv /opt/py  # one of the libraries needs 3.13
python_libraries() { retry /opt/py/bin/pip install -q "$@" || { [ -n "$LATEST" ] && for x in "$@"; do try /opt/py/bin/pip install -q "$x"; done; }; }
python_libraries $(libraries aiohttp==3.14.5 bcrypt==5.1.0 boto3==1.45.6 bottle==0.13.5 cheroot==11.1.2 daphne==4.2.3 Django==6.1.4 fastapi==0.168.4 granian==2.8.10 grpcio==1.86.1 gunicorn==27.0.1 httpx==0.29.0 \
  hypercorn==0.18.0 pika==1.5.2 paho-mqtt==2.2.0 nats-py==2.17.0 playwright==1.66.1 psycopg==3.3.10 psycopg-binary==3.3.10 pymemcache==4.0.0 pymongo==4.20.3 PyMySQL==1.2.4 python-multipart==0.0.37 Quart==0.23.1 redis==8.2.1 \
  requests==2.34.2 selenium==4.55.0 tornado==6.6.2 uvicorn==0.58.0 waitress==3.0.2) "uvicorn[standard]" cryptography
export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
try retry /opt/py/bin/playwright install --with-deps chromium > /dev/null

say "Apps that have to be compiled"
export DOTNET_ROOT=/opt/mm/root/envs/dn/lib/dotnet DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1
mkdir -p /tmp/kestrel && cp "$HERE"/apps/kestrel/* /tmp/kestrel && cd /tmp/kestrel && try retry "$DOTNET_ROOT/dotnet" publish -c Release -o out > /dev/null
mkdir -p /opt/rust-app && cp -r "$HERE"/apps/rust/. /opt/rust-app && cd /opt/rust-app
export CARGO_HOME=/opt/cargo PATH="/opt/mm/root/envs/rust/bin:$PATH"
[ -z "$LATEST" ] || rm -f Cargo.lock
try retry cargo build --release --quiet
say "Ready"
