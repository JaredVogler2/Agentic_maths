#!/bin/sh
# Red-team replication for PS-L075 (independent of ../../verification and ../../work code).
# Needs the authors' public cases.csv (fetched to /tmp, not committed): commit 9c0e7249, sha256 90c7514d...820b
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p /tmp/rt075 && cd /tmp/rt075
[ -d ternary_triangulated_disc_packings ] || git clone -q https://github.com/tooticki/ternary_triangulated_disc_packings
CSV=/tmp/rt075/ternary_triangulated_disc_packings/c/input/cases.csv
sha256sum $CSV
cd "$HERE"
C=../../work/A2_b2_flow_certificates/certificates
python3 rt_packing.py $CSV $C/case78_r9-r2.json $C/case123_r2-1.json $C/control_case73_r8-r7.json | tee rt_packing_output.txt
python3 rt_negative_controls.py $CSV $C/case78_r9-r2.json $C/case123_r2-1.json $C/control_case73_r8-r7.json | tee rt_negative_controls_output.txt
python3 rt_tri_bound.py $CSV 78 0.9115878300 | tee rt_tri_bound_case78.txt
python3 rt_tri_bound.py $CSV 123 0.9113578433 | tee rt_tri_bound_case123.txt
python3 rt_tri_bound.py $CSV 78 0.9115878300 "s^8 - 8*s^7 - 44*s^6 - 232*s^5 - 482*s^4 - 24*s^3 + 388*s^2 - 120*s + 9" 0.545151 | tee rt_tri_bound_control_s_eq_r2.txt
python3 rt_deltaT_all.py $CSV | tee rt_deltaT_all_output.txt
python3 rt_csv_consistency.py $CSV | tee rt_csv_consistency_output.txt
