#!/bin/bash
# Per-graph comparison: clarbound exact mode (cap 99, report all) vs CP-SAT values in A1_cpsat/out/clar_v.txt
cd "$(dirname "$0")"
tot=0
for v in $(seq 20 2 ${1:-64} | grep -v '^22$'); do
  ../buckygen/buckygen-1.1/buckygen -d ${v}d 2>/dev/null | ./clarbound 99 99 2>/dev/null | awk '{print $2}' > /tmp/cb_$$.txt
  if cmp -s /tmp/cb_$$.txt ../A1_cpsat/out/clar_$v.txt; then n=$(wc -l < /tmp/cb_$$.txt); tot=$((tot+n)); echo "v=$v agree on $n graphs"; else echo "v=$v MISMATCH"; exit 1; fi
done
echo "TOTAL per-graph agreement clarbound(exact) vs CP-SAT: $tot graphs"
rm -f /tmp/cb_$$.txt
