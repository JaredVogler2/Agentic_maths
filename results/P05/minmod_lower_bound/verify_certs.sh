#!/usr/bin/env bash
# Check every certificate in certs/ and certs51/ with the independent P05 verifiers (Python definition mode and C),
# with --min-modulus set to the certificate's declared min_modulus; also check that this modulus is used.
set -euo pipefail
cd "$(dirname "$0")"
ROOT=../../..
CBIN=$(mktemp -d)/p05v
gcc -O2 -o "$CBIN" "$ROOT/verifiers/p05_verify.c"
fail=0; count=0
for f in certs/*.json certs51/*.json; do
  M=$(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));assert min(m for _,m in d['classes'])==d['min_modulus'];print(d['min_modulus'])" "$f") || { echo "FAIL min $f"; fail=1; continue; }
  python3 "$ROOT/verifiers/p05_verify.py" --quiet --min-modulus "$M" "$f" >/dev/null || { echo "FAIL py $f"; fail=1; }
  "$CBIN" --quiet --min-modulus "$M" "$f" >/dev/null || { echo "FAIL c $f"; fail=1; }
  count=$((count+1))
done
echo "checked $count certificates; failures: $fail"
exit $fail
