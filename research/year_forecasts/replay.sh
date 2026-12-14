#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1
python3 -B wheat/extract.py
for script in shares pairs sensitivity absolute precision holdout check
do
    python3 -B "$script.py"
done
