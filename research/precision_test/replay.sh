#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c frozen.sha256 test.sha256
python3 -B predict.py
python3 -B score.py
python3 -B followup.py
python3 -B check.py
