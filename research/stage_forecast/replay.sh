#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
for script in analysis.py transfer_test.py diagnostics.py geography.py history.py check.py
do
    python3 -B "$script"
done
