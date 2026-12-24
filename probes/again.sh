#!/bin/bash
# Measures every number that is not the published one a second time, into <folder>/again:
#
#   probes/again.sh <folder with the first results> [names as for run.sh]
set -u
cd "$(dirname "$0")"
out=$1; shift
changed=$(python3 compare.py "$out" --changed)
[ -z "$changed" ] && echo "Nothing has changed." && exit 0
echo "Once more: $changed"
tests=(); for t in "$@"; do [ "$t" != fixes ] && tests+=("$t"); done
ONLY=$changed RUNS_DIR=$out/again ./run.sh "${tests[@]}"
