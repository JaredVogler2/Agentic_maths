#!/bin/sh
# Red team (hostile referee) of manuscript/F01_proof.md, 2026-10-03, run claude/jolly-faraday-8pbn9a.
# Needs python3 with python-flint (>=0.6, arb), sympy, mpmath, numpy, scipy; the authors' cases.csv
# (fetched by ../../work/A1_binary_flow_competitors/fetch_data.sh). Imports NO project code. ~30 s, 1 core.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
sh "$HERE/../../work/A1_binary_flow_competitors/fetch_data.sh" >/dev/null
cd "$HERE"
python3 rt3_radii_coronas.py      > rt3_radii_coronas_output.txt       # radii from FHS21 coronas; unpruned corona enumeration
python3 rt3_bound.py              > rt3_bound_output.txt               # incidence cone, extreme rays, B78/B123, beta minpolys
python3 rt3_competitor.py         > rt3_competitor_output.txt          # competitor from the written description; rational certificate; controls
python3 rt3_minpolys.py           > rt3_minpolys_output.txt            # alpha minpoly consistency + controls
python3 rt3_enum_control.py        > rt3_enum_control_output.txt        # negative controls for the enumeration
python3 rt3_soundness_all_cases.py > rt3_soundness_all_cases_output.txt # method soundness over all 164 csv cases
grep -h -E "^checked|controls rejected|BOUND|certified dlow|all-three" *_output.txt
