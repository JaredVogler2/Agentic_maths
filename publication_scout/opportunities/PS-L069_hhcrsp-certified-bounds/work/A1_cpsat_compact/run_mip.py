#!/usr/bin/env python3
"""usage: run_mip.py NAME TLIMIT highs|scip  -> prints one JSON line (scaled objective units)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hhc_model import load, solve_mip
here = os.path.dirname(os.path.abspath(__file__))
nm, tl, be = sys.argv[1], float(sys.argv[2]), sys.argv[3]
q = solve_mip(load(f'{here}/../data/instances_mankowska/{nm}.json'), tl, threads=2 if be == 'highs' else 1, backend=be)
print(json.dumps(q))
