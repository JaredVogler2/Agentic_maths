#!/usr/bin/env bash
# PS-L037 red team (2026-10-04): independent re-verification of F03 from the definitions. No discovery code is used.
# Needs gcc, curl, xz, python3 (sympy), libgmp.so.10. About 10 minutes on 2 cores.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; D="${DATA_DIR:-$(mktemp -d)}"; cd "$D"
R=https://raw.githubusercontent.com/mo271/polytope-data/main/inscribe
[ -f p8_4.txt ] || curl -sSL -o p8_4.txt $R/polytopalsimplicialspheres8_4.txt
[ -f p9_4.txt ] || curl -sSL -o p9_4.txt $R/polytopalsimplicialspheres9_4.txt
[ -f p10_4.txt ] || { curl -sSL -o p10_4.txt.xz https://github.com/mo271/polytope-data/releases/download/v1.0/polytopalsimplicialspheres10_4.txt.xz; xz -dkf p10_4.txt.xz; }
sha256sum -c - <<'EOF'
c93aacabfba74b5dd384c6a95d079d9ca6cf2f51c6bd2425a90c9030ae954a0e  p8_4.txt
a15bcf242b2a2ff36610e125194bdeb0d671b286c29bbdd21c9a182c03cd5f76  p9_4.txt
9a770e1534d987931cef533e3728d79e41d235ab42ad0e8d5e01254607c7442a  p10_4.txt
EOF
GMP=$(ls /usr/lib/x86_64-linux-gnu/libgmp.so.10 /usr/lib*/libgmp.so.10 2>/dev/null | head -1)
gcc -O2 -o rt_check "$HERE/rt_check.c" "$GMP"
gcc -O2 -DGRAPHTEST -o rt_graphtest "$HERE/rt_check.c" "$GMP" 2>/dev/null
for n in 8 9 10; do python3 "$HERE/to_homog.py" p${n}_4.txt h$n.txt; done
python3 "$HERE/graph_controls.py" ./rt_graphtest                       # 68 graph controls, 0 mismatches expected
./rt_check h8.txt r8.txt 0 1 8                                          # S1 baseline: PAIR(k=8) true for 3 types
./rt_check h9.txt r9.txt 0 1 9                                          # S1 baseline: PAIR(k=10) true for 39 types
python3 "$HERE/make_mutants.py" h10.txt mut10.txt && ./rt_check mut10.txt rmut10.txt 0 1 10 && cut -d' ' -f1-6 rmut10.txt
./rt_check h10.txt r10_0.txt 0 2 10 & ./rt_check h10.txt r10_1.txt 1 2 10 & wait
python3 "$HERE/summarize.py" r10_0.txt r10_1.txt "$HERE/../work/A2_stable_set_4x6/hulls.out"
python3 "$HERE/rt_game.py" "$HERE/ctrl_coord3.txt" "$HERE/../findings/F03_4x6-maximum-29/game_4x6_29eq.txt" \
        "$HERE/mut_degenerate.txt" "$HERE/mut_perturbed.txt"
