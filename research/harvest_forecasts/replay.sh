#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
for script in forecast.py limits.py first.py check.py
do
    python3 -B "$script"
done
