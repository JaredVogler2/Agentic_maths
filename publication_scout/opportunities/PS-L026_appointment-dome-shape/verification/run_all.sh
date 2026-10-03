#!/usr/bin/env bash
# Re-run all PS-L026 checks from the committed artifacts (does not regenerate the certificates).
set -euo pipefail
cd "$(dirname "$0")"
python3 check_values.py
python3 check_optima.py
python3 negative_controls_certify.py
python3 summarize_certs.py
