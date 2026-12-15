#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
sha256sum -c frozen.sha256 test.sha256
for file in predict score iowa misses tolerance check
do
    python3 -B "$file.py"
done
