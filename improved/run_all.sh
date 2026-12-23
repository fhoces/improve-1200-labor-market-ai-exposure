#!/bin/sh
# Runs the whole chain. About half a minute after the downloads (three minutes).
set -e
cd "$(dirname "$0")"
python3 code/00_fetch.py
python3 code/01_measures.py
python3 code/02_controls.py
python3 code/03_estimate.py
python3 code/03_estimate.py --scores workbook
python3 code/04_checks.py
python3 code/05_sensitivity.py
python3 code/06_diagnostics.py
python3 code/07_second_check.py
