# PS-L082 reproduction

Baseline reproduced (2026-10-04): PGLib v23.07 BASELINE.md AC objectives for case14_ieee (2.1781e+03),
case14_ieee__api (5.9994e+03), case14_ieee__sad (2.7768e+03), case5_pjm (1.7552e+04), case5_pjm__sad (2.6109e+04)
are matched by interval-verified feasible points (2178.0822, 5999.4013, 2776.8398, 17551.9065, 26109.1561), and the
SDP gaps reported by Oustry (OJMO 2022, Table 2, v21.07) are matched (case5_pjm 5.21% vs 5.22%, case14_ieee__sad 0.09%
vs 0.092%, case14 typ/api and case5_pjm_sad closed by SDP).

Commands (Python 3.11, cvxpy 1.9.3, clarabel 0.11.1, python-flint 0.9.0, mpmath 1.4.1, scipy 1.17.1, numpy 2.4.6):
```
cd work/A1_pilot_case14
for c in pglib_opf_case14_ieee pglib_opf_case14_ieee__api pglib_opf_case14_ieee__sad pglib_opf_case5_pjm pglib_opf_case5_pjm__sad; do
  s=${c#pglib_opf_}; python3 sdp_lb.py ../data/$c.m lb_$s.json; python3 incumbent.py ../data/$c.m lb_$s.json inc_$s.json; done
python3 negative_controls.py
```
Each instance takes < 10 s on one core. Outputs: `run_*.log`, `lb_*.json` (exact LB as a fraction string), `inc_*.json`.
