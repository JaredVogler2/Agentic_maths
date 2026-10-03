"""Run CP-SAT Clar model in its own process (ortools and highspy cannot share a process). stdin: {"adj":..,"tl":..}"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clar_tools import cpsat_clar
d = json.load(sys.stdin)
st, val, H, M, bd = cpsat_clar(d['adj'], time_limit=d['tl'])
print(json.dumps({'status': st, 'value': val, 'H': H, 'M': M, 'bound': bd}))
