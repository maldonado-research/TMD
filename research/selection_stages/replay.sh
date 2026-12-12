#!/bin/sh
# Recompute from the included tables without changing the archived outputs.
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
check_stdout() {
    saved=$1
    shift
    python3 -B "$@" > "$tmp/observed"
    diff -u "$saved" "$tmp/observed"
}
check_stdout arabidopsis/results.json arabidopsis/score_field.py
check_stdout arabidopsis/forecasts.tsv arabidopsis/score_field.py --forecasts
python3 -B arabidopsis/check_field.py
check_stdout harvest/results.json harvest/bounds.py
check_stdout harvest/linkage.json harvest/linkage.py
check_stdout moths/results.json moths/score_moths.py
python3 -B moths/verify_moths.py
check_stdout finches/results.json finches/score_finches.py
(cd finches && python3 -B verify_finches.py)
check_stdout sweden/results.json sweden/rank.py
python3 -B sweden/check.py
(cd linanthus && python3 -B replay.py --check)
(cd foxes && python3 -B analyze_fox.py && python3 -B -m unittest test_fox)
echo 'Selection study replay passed.'
