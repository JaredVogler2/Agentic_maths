#!/bin/sh
# runs msolve and Singular/Hermite counts on F02 and all controls; output in run_all.out
cd "$(dirname "$0")"
for f in ../../findings/F02_certified-18-real-p0/certificate_params.json:F02 ctrl_F02_swap12.json:F02_swap12 ctrl_F02_swap14.json:F02_swap14 ctrl_F02_scaled.json:F02_scaled ctrl_round1e3.json:round1e3 ctrl_mnmh_table1.json:mnmh ctrl_F04.json:F04 ctrl_star.json:star ctrl_uniform.json:uniform ctrl_infeasible.json:infeasible; do
  p=${f%%:*}; t=${f##*:}
  echo "== $t"; python3 run_msolve.py $p $t; python3 hermite.py $p $t
done
