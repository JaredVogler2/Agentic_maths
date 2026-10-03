#!/bin/bash
# resumable: skips models whose output already contains the identifiable-functions section
D=/home/user/Agentic_maths/publication_scout/opportunities/PS-L059_structural-identifiability-hard-benchmarks/work
export JULIA_DEPOT_PATH=$D/julia_depot JULIA_NUM_THREADS=1
for m in PK2 Competition_logtransformed NFKB1 JAKSTAT2_reference_from_STRIKEGOLDD JAKSTAT2 Arabidopsis_transformed; do
  o=$D/A1_SIjl_global/$m
  grep -q "find_identifiable_functions" $o.txt 2>/dev/null && continue
  echo "start $m $(date -u +%T)"
  timeout 1200 $D/julia_dl/julia-1.11.7/bin/julia $D/A1_SIjl_global/run_si.jl $D/models/$m.jl $o > $o.log 2>&1
  echo "end $m rc=$? $(date -u +%T)"
done
