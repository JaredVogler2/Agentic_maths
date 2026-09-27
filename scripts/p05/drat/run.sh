#!/usr/bin/env bash
# One-command reproduction of the P05 DRAT certification (research/P05_DRAT_CERTIFICATION_2026-09-27.md).
#   bash scripts/p05/drat/run.sh [WORKDIR]
# Builds CaDiCaL 3.0.0 and drat-trim at pinned commits in WORKDIR/tools, runs the encoder sanity checks, then
# certifies M3(n) = ∅ (n = 3..97, 108) and N3(a) = ∅ (a = 2..33, 35, 40) with DRAT proofs checked by drat-trim.
# Uses 2 parallel jobs (P05_DRAT_JOBS).  Proofs are written to WORKDIR/proofs and deleted after checking (the n = 108
# proof is several GB; ~30 GB free disk and ~16 GB RAM are enough).  Outputs go to WORKDIR; compare
# WORKDIR/manifest.csv with results/P05/drat/manifest.csv (the CNF sha256 column must match exactly; proof bytes and
# times will differ between machines).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
W="${1:-$(mktemp -d "${TMPDIR:-/tmp}/p05-drat.XXXXXX")}"
mkdir -p "$W/tools"
W="$(cd "$W" && pwd)"
CADICAL_COMMIT=7b99c07f0bcab5824a5a3ce62c7066554017f641   # tag rel-3.0.0
DRAT_TRIM_COMMIT=2e3b2dc0ecf938addbd779d42877b6ed69d9a985
cd "$W/tools"
[ -d cadical ] || git clone -q https://github.com/arminbiere/cadical
[ -d drat-trim ] || git clone -q https://github.com/marijnheule/drat-trim
(cd cadical && git checkout -q "$CADICAL_COMMIT" && { [ -x build/cadical ] || { ./configure >/dev/null && make -j2 >/dev/null; }; })
(cd drat-trim && git checkout -q "$DRAT_TRIM_COMMIT" && { [ -x drat-trim ] || make drat-trim >/dev/null; })
export CADICAL="$W/tools/cadical/build/cadical" DRAT_TRIM="$W/tools/drat-trim/drat-trim"
cd "$ROOT"
python3 scripts/p05/drat/p05_certify.py sanity --workdir "$W/sanity" --out "$W/sanity.json"
python3 scripts/p05/drat/p05_certify.py certify --jobs "${P05_DRAT_JOBS:-2}" --proofdir "$W/proofs" \
  --manifest "$W/manifest.csv" --keep-dir "$W/keep" --budget-s "${P05_DRAT_BUDGET_S:-36000}"
python3 - "$W/manifest.csv" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
bad = [r for r in rows if not ((r["expected"] == "UNSAT" and r["status"] == "UNSAT" and r["drat_trim"] == "VERIFIED")
                               or (r["expected"] == "SAT" and r["status"] == "SAT" and "CONTROL FAILED" not in r["note"]))]
print(f"{len(rows)} rows, {len(bad)} not as expected")
for r in bad: print("  NOT AS EXPECTED:", r["family"], r["n"], r["status"], r["drat_trim"], r["note"])
sys.exit(1 if bad else 0)
PY
echo "done; evidence in $W"
