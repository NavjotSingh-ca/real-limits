#!/bin/bash
# Runs every test, about three hours in all. Results go to data/runs/ after each measurement, so you can stop and carry on:
#
#   probes/run.sh                     everything
#   RESUME=1 probes/run.sh            carry on where a run stopped
#   ONLY=nginx. probes/run.sh http_proxies
#                                     only limits with "nginx." in the id
set -u
cd "$(dirname "$0")"
for name in ${@:-http_proxies http_apps http_clients databases browsers runtimes frameworks brokers platforms rpc mail system fixes crosscheck}; do
  echo "== $name"
  /opt/py/bin/python -W ignore "$name.py"
done
