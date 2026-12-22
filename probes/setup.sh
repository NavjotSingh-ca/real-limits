#!/bin/bash
# Installs everything the tests run. Use a throwaway Ubuntu 24.04 container and run it as root:
#
#   docker run -it --rm -v "$PWD:/real-limits" ubuntu:24.04 bash /real-limits/probes/setup.sh
#
# Collected from the commands that set up the test machine, and not yet run in one go. If a step fails, please open an issue.
# These are the exact versions behind the published numbers. It needs about 30 GB. Ubuntu may have replaced its
# packages with newer patch versions since; data/limits.json has the package version each number came from.
set -eu
export DEBIAN_FRONTEND=noninteractive
HERE=$(cd "$(dirname "$0")" && pwd)

apt-get update -qq
apt-get install -y -qq -o Dpkg::Options::=--force-confold nginx apache2 haproxy caddy lighttpd varnish squid h2o trafficserver tomcat10 jetty9 postgresql mysql-server sqlite3 redis-server memcached \
  rabbitmq-server mosquitto nats-server etcd-server php8.3-cli puma ruby-rack uwsgi-core uwsgi-plugin-python3 openssh-server zsh dash mawk git curl wget openssl bind9-dnsutils default-jdk-headless \
  python3-venv zstd bzip2 xz-utils ca-certificates liburing2 libpmem1 libaio1t64

# MariaDB has the same package names as MySQL, so it is only unpacked.
mkdir -p /opt/mariadb /tmp/mariadb && cd /tmp/mariadb
apt-get download mariadb-server mariadb-server-core mariadb-client mariadb-client-core
for f in *.deb; do dpkg -x "$f" /opt/mariadb; done

# Newer versions, each in its own conda environment.
mkdir -p /opt/mm && cd /opt/mm
curl -fsSL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar xj bin/micromamba
export MAMBA_ROOT_PREFIX=/opt/mm/root
while read -r name specs; do /opt/mm/bin/micromamba create -y -q -n "$name" -c conda-forge $specs; done <<'LIST'
nginx nginx=1.31.11
caddy caddy=2.11.9
traefik traefik=3.8.3
lighttpd lighttpd=1.4.84
pg18 postgresql=18.7
pg19 postgresql=19.0
mysql9 mysql-server=9.7.4 mysql-client
sqlite sqlite=3.55.0
redis8 redis-server=8.12.2
mongo9 mongodb=9.0.9
node18 nodejs=18.20.5
node20 nodejs=20.20.2
node24 nodejs=24.24.0
node26 nodejs=26.15.1
bun bun=1.4.5
deno deno=2.9.8
go go=1.27.5
jdk openjdk=27.0.1.1
ruby ruby=4.0.10
php php=8.6.1
py310 python=3.10 pip
py315 python=3.15.3 pip
dn dotnet-sdk=11.0.100 dotnet-aspnetcore=11.0.0 dotnet=11.0.100
firefox firefox=162.0 geckodriver
git git=2.56.1
curl curl=8.24.0
etcd etcd=3.7.5
nats nats-server=2.15.4
rabbit rabbitmq-server=4.4.2
mosquitto mosquitto=2.0.20
minio minio-server=2025.10.15.17.29.55
LIST
NODE=/opt/mm/root/envs/node24/bin
export PATH="$NODE:$PATH"

# Libraries for Node.js.
mkdir -p /opt/js && cd /opt/js && echo '{"private":true}' > package.json
npm install --no-audit --no-fund express@5.3.0 fastify@5.12.10 koa@3.3.1 koa-bodyparser@4.4.1 @hapi/hapi@21.4.15 multer@2.5.0 busboy@1.6.0 formidable@3.5.4 qs@6.17.2 semver@7.8.6 ws@8.23.4 \
  socket.io@4.8.4 socket.io-client@4.8.4 axios@1.22.0 got@16.3.2 node-fetch@3.3.2 superagent@10.4.2 bcrypt@6.0.0 bcryptjs@3.0.3
mkdir -p /opt/next && cp -r "$HERE"/apps/next/. /opt/next && cd /opt/next && npm install --no-audit --no-fund && NEXT_TELEMETRY_DISABLED=1 npx next build

# Libraries for Python.
python3 -m venv /opt/py
/opt/py/bin/pip install -q aiohttp==3.14.5 bcrypt==5.1.0 boto3==1.45.6 bottle==0.13.5 cheroot==11.1.2 daphne==4.2.3 Django==6.1.4 fastapi==0.168.4 granian==2.8.10 gunicorn==27.0.1 httpx==0.29.0 \
  pika==1.5.2 paho-mqtt==2.2.0 nats-py==2.17.0 playwright==1.66.1 "psycopg[binary]==3.3.10" pymemcache==4.0.0 pymongo==4.20.3 PyMySQL==1.2.4 python-multipart==0.0.37 Quart==0.23.1 redis==8.2.1 \
  requests==2.34.2 selenium==4.55.0 tornado==6.6.2 "uvicorn[standard]==0.58.0" waitress==3.0.2
/opt/py/bin/playwright install --with-deps chromium
echo "Chromium is at: $(ls -d ~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome) (set CHROMIUM to this path)"

# The ASP.NET Core app is compiled once.
export DOTNET_ROOT=/opt/mm/root/envs/dn/lib/dotnet DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1
mkdir -p /tmp/kestrel && cp "$HERE"/apps/kestrel/* /tmp/kestrel && cd /tmp/kestrel && /opt/mm/root/envs/dn/bin/dotnet publish -c Release -o out
