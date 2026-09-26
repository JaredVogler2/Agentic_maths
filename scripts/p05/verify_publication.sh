#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
W="${TMPDIR:-/tmp}/p05_publication_verify"
rm -rf "$W"; mkdir -p "$W"

echo "P05 publication verification"
python3 --version

echo "[1/7] Build C verifier"
cc -O2 -std=c11 -Wall -Wextra -Werror -o "$W/p05_verify_c" verifiers/p05_verify.c

echo "[2/7] Verify exact theorem dependency H (351 SHA-256 entries)"
test "$(wc -l < results/P05/verification/H351_manifest.sha256)" -eq 351
sha256sum -c --quiet results/P05/verification/H351_manifest.sha256
python3 - <<'PY'
import hashlib,json,re
from pathlib import Path
rows=Path("results/P05/verification/H351_manifest.sha256").read_text().splitlines()
counts={"N3":0,"M3":0,"P":0}
for row in rows:
    h,path=row.split(None,1); path=path.strip()
    m=re.search(r"/(N3|M3|P)/n(\d{4})\.json$",path); assert m
    fam,n=m.group(1),int(m.group(2)); counts[fam]+=1
    d=json.loads(Path(path).read_text()); assert d["n"]==n
    C=d["classes"]; mods=[c[1] for c in C]
    assert len(mods)==len(set(mods))
    assert all(isinstance(a,int) and isinstance(mm,int) and mm>=2 and 1<=a<=mm for a,mm in C)
    cov=[0]*(n+1); hits=[]
    for a,mm in C:
        hh=0
        for x in range(1,n+1):
            if (x-a)%mm==0: cov[x]+=1; hh+=1
        hits.append(hh)
    assert cov[1:]==[1]*n and min(hits)>=2
    if fam=="P": assert min(mods)>=3 and 17<=n<=108
    elif fam=="N3": assert all(mm%3 for mm in mods) and 41<=n<=81
    else: assert all(mm%3==0 for mm in mods) and 109<=n<=326
assert counts=={"N3":41,"M3":218,"P":92},counts
print("H351_EXACT_PASS",counts)
PY

echo "[3/7] Verify all frozen base certificates through C + Python implementations"
python3 results/P05/verification/verify_bases.py "$W/p05_verify_c" "$W/base_results.json"

echo "[4/7] Generate deterministic sweep and negative controls"
# 100000 is the heavier archival reproduction sweep; 17..99999 is sufficient
# for all six deterministic negative-control source certificates.
python3 -m src.p05.construct --range 17 99999 > "$W/sweep.jsonl"
python3 results/P05/verification/index_check.py "$W/sweep.jsonl" 17 99999
python3 results/P05/verification/negative_controls.py "$W/sweep.jsonl" "$W/negative.jsonl"
"$W/p05_verify_c" --stream --quiet --min-modulus 3 --min-hits 2 "$W/negative.jsonl" && { echo "negative controls unexpectedly accepted"; exit 1; } || true

echo "[5/7] Audit structural lemmas"
python3 tests/p05/audit_lemmas.py

echo "[6/7] Audit induction thresholds"
python3 tests/p05/audit_thresholds.py

echo "[7/7] Audit hidden assumptions"
python3 tests/p05/audit_hidden.py

echo "P05_PUBLICATION_VERIFY_PASS"
