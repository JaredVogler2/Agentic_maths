#!/usr/bin/env bash
# A3 audit: regenerate all 351 (H) base certificates from scratch in a clean clone.
# Documented search (src/p05/README.md), NO hint files, <= 2 CP-SAT workers, one solver process at a time.
# Outputs go only to $OUT (scratch) -- the clone's committed certificates are never touched.
set -u
A3=/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3
CLONE=$A3/clone
OUT=$A3/regen
LEDGER=$OUT/ledger.jsonl
BASE=$OUT/base
mkdir -p "$OUT"
cd "$CLONE" || exit 2

phase() {
  local name=$1; shift
  local s e
  s=$(date +%s.%N)
  echo "=== PHASE $name START $(date -u +%FT%TZ)"
  echo "=== CMD (cwd $CLONE): $*"
  "$@"
  local rc=$?
  e=$(date +%s.%N)
  echo "=== PHASE $name END $(date -u +%FT%TZ) rc=$rc wall_s=$(python3 -c "print(round($e-$s,1))")"
}

# 1. P, n = 17..108: full exact CP-SAT model (default --method exact), no hints.
phase P python3 -m src.p05.base_search --family P --range 17 108 \
  --time-limit 120 --workers 2 --seed 0 --ledger "$LEDGER" --base-dir "$BASE"

# 2. N3, a = 41..81: full exact CP-SAT model, no hints (the original run used --hint-json for 40 of these).
phase N3 python3 -m src.p05.base_search --family N3 --range 41 81 \
  --time-limit 120 --workers 2 --seed 0 --ledger "$LEDGER" --base-dir "$BASE"

# 3. M3, n = 109..286: full exact CP-SAT model, no hints (the original run used hints for 109..200).
phase M3_exact python3 -m src.p05.base_search --family M3 --range 109 286 \
  --time-limit 120 --workers 2 --seed 0 --ledger "$LEDGER" --base-dir "$BASE"

# 4. M3, every n in 109..326 still without a certificate (exact UNKNOWN, and 287..326 which the
#    documented run never gave to the exact model): documented --method lanesplit.
MISSING=$(python3 -c "
import os
print(' '.join(str(n) for n in range(109, 327) if not os.path.exists('$BASE/M3/n%04d.json' % n)))")
echo "=== M3 still missing after exact phase: $MISSING"
if [ -n "$MISSING" ]; then
  # shellcheck disable=SC2086
  phase M3_lanesplit python3 -m src.p05.base_search --family M3 --n $MISSING --method lanesplit \
    --time-limit 120 --workers 2 --seed 0 --ledger "$LEDGER" --base-dir "$BASE"
fi

# 5. Report anything still missing (retries are handled interactively afterwards).
python3 -c "
import os
H = [('P', n) for n in range(17, 109)] + [('N3', n) for n in range(41, 82)] + [('M3', n) for n in range(109, 327)]
miss = [f'{f}/{n}' for f, n in H if not os.path.exists('$BASE/%s/n%04d.json' % (f, n))]
print('=== MISSING after all phases:', len(miss), miss)"
echo "=== ALL DONE $(date -u +%FT%TZ)"
