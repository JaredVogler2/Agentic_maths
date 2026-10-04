#!/bin/bash
# PS-L074: re-verify the committed artifacts as committed (about 2.5 min, 1 core). Needs python-flint.
set -euo pipefail
H=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d)
xz -dc "$H/findings/F02_lj5-eps001-certificate/cert_N5_eps0.01.bin.xz" > "$T/c5.bin"
echo "c8ed67c34f2034eef6d69e0a71cb297f9e9b750ba835bd57f1962380a85834b1  $T/c5.bin" | sha256sum -c -
python3 "$H/verification/check_cert.py" 5 3 -9.113852 -6 -3 "$T/c5.bin"
python3 "$H/verification/check_putative.py"
python3 "$H/verification/gauge_soundness_test.py" "$T/c5.bin" -9.113852 3000
rm -rf "$T"
