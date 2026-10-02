#!/usr/bin/env bash
# Exact SCIP + VIPR certificate for "no IRDCS of [1, N] has every modulus >= M" (whole instance, no split).
#   run_single.sh N M OUTDIR      (needs SCIP, VIPRCOMP, VIPRCHK from build_tools.sh)
# Conflict analysis is off: with it on, viprchk rejected some aggregated-row steps in tests (n = 36, M = 10).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; N=$1; M=$2; OUT=$3; mkdir -p "$OUT"; cd "$OUT"; T=w${N}_${M}
python3 -c "import sys; sys.path.insert(0, '$HERE'); import vipr_split as v; open('$T.lp', 'w').write(v.lp_text($N, $M))"
"$SCIP" -c "set exact enable TRUE set conflict enable FALSE set certificate filename $T.vipr read $T.lp opt quit" > $T.log
grep -E "SCIP Status|Solving Nodes|Solving Time" $T.log
"$VIPRCOMP" $T.vipr > $T.comp.log 2>&1
"$VIPRCHK" ${T}_complete.vipr | tail -3 | grep -E "Successfully verified infeasibility|failed"
python3 "$HERE/vipr_problem_check.py" ${T}_complete.vipr $N $M
sha256sum ${T}_complete.vipr
