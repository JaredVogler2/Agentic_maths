#!/bin/sh
# Re-run every verifier for PS-L075 (about 1 minute on one core).  Needs python3, sympy, mpmath, python-flint.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
sh "$HERE/../work/A1_binary_flow_competitors/fetch_data.sh"
cd "$HERE/.."
python3 verification/verify_packing.py work/A2_b2_flow_certificates/certificates/case78_r9-r2.json work/A2_b2_flow_certificates/certificates/case123_r2-1.json work/A2_b2_flow_certificates/certificates/control_case73_r8-r7.json
python3 verification/verify_packing_iv.py work/A2_b2_flow_certificates/certificates/*.json
python3 verification/negative_controls.py | tail -1
python3 verification/check_claim.py
sha256sum -c verification/manifest.sha256
