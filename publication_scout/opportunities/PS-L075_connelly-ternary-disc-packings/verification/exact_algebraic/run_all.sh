#!/bin/sh
# Exact algebraic certificates for F01/F04 (cases 78 and 123). Needs python3 (python-flint>=0.6, sympy, mpmath, scipy, numpy)
# and PARI/GP >= 2.15 (gp). Total ~10 minutes, at most 2 cores (PARI nbthreads=2).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
sh "$HERE/../../work/A1_binary_flow_competitors/fetch_data.sh"
cd "$HERE"
python3 tower_exact.py      > tower_exact_output.txt      2>&1   # Method A competitor (writes results_A.json)
python3 -c "
import json
r=json.load(open('results_A.json'))
open('results_A_minpolys.gp','w').write('\\\\\\\\ generated from results_A.json (Method A minimal polynomials of alpha)\nMA78 = %s;\nMA123 = %s;\n'%(r['78']['alpha']['minpoly'].replace('**','^'), r['123']['alpha']['minpoly'].replace('**','^')))
"
gp -q pari_check.gp         > pari_check_output.txt       2>&1   # Method B competitor
python3 tri_bound_exact.py  > tri_bound_exact_output.txt  2>&1   # coronas, LP, dual certificates, controls
python3 closure_bound_A.py  > closure_bound_A_output.txt  2>&1   # closure, beta, exact comparison
python3 -c "
import json
r=json.load(open('results_closure_bound_A.json'))
open('results_closure_A_minpolys.gp','w').write('\\\\\\\\ generated from results_closure_bound_A.json (Method A minimal polynomials of beta)\nBA78 = %s;\nBA123 = %s;\n'%(r['78']['beta']['minpoly'].replace('**','^'), r['123']['beta']['minpoly'].replace('**','^')))
"
gp -q closure_bound_B.gp    > closure_bound_B_output.txt  2>&1   # Method B closure and beta
python3 final_compare.py    > final_compare_output.txt    2>&1   # independent comparison + all-three-sizes variant
python3 controls_exact.py   > controls_exact_output.txt   2>&1   # negative controls (exact checks)
grep -h -E "^checked" *_output.txt
grep -h -E "identical|NOT PROVED \(expected\)|REJECTED|UNEXPECTEDLY|COMPARISON|certified by disjoint" *_output.txt
