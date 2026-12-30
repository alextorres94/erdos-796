#!/bin/bash
# certify_cube.sh CUBE.cnf LOG : kissat --unsat with binary DRAT proof, drat-trim (backward), one log line
[ -f "$1" ] || exit 0   # cube already taken by another worker
set -u
c=$1; log=$2; D=$(cd "$(dirname "$0")/.." && pwd); p=${c%.cnf}.drat
s=$(date +%s); r=$($D/tools/kissat/build/kissat -q --unsat "$c" "$p" | grep '^s '); e=$(date +%s)
sz=$(du -k "$p" | cut -f1)
out=$($D/tools/drat-trim/drat-trim "$c" "$p" -t 200000 2>&1); rc=$?; e2=$(date +%s)
out=$(echo "$out" | tr "\r" "\n"); k="$(echo "$out" | grep -E '^s ' | head -1) rc=$rc"
echo "$(basename $c) sha=$(sha256sum "$c" | cut -c1-16) [$r] solve=$((e-s))s proofKB=$sz [drat-trim $k] check=$((e2-e))s" >> "$log"
rm -f "$p"
