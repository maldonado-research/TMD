#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
for script in analysis.py siblings.py iberian.py sensitivity.py integer_check.py check.py
do
    python3 -B "$script"
done
