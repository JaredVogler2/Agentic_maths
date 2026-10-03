#!/usr/bin/env bash
# Re-run of the cheap committed verifiers of PS-A01 (imported 2026-10-03). Run from this folder's
# work/PS-A01_birnbaum_234/ directory:  bash ../../verification/rerun_20261003/run.sh <name> <cmd...>
# Writes ../../verification/rerun_20261003/<name>.out with the command, wall time and exit code.
O=../../verification/rerun_20261003
name=$1; shift
{ echo "### cmd: $*"; echo "### start: $(date -u +%FT%TZ)"; s=$(date +%s.%N)
  timeout 600 "$@"; rc=$?
  e=$(date +%s.%N); echo "### exit: $rc"; echo "### wall_seconds: $(echo "$e - $s" | bc)"; } > $O/$name.out 2>&1
