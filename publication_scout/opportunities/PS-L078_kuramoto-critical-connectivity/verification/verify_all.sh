#!/bin/bash
set -e
cd "$(dirname "$0")"
sha256sum -c manifest.sha256
python3 run_controls.py
python3 run_template_controls.py
