#!/usr/bin/env bash
# Re-run of cheap committed PS-A03 verifiers (2026-10-03). Runs inside a pristine `git archive` export of
# origin/claude/relaxed-euler-glw42o (so the committed relative paths ../../../DEEP_DIVES/pilots/PS-L040 resolve);
# the exported files are byte-identical to this folder's work/PS-A03_pos3 and work/pilots/PS-L040 (diff -rq).
# Usage: run.sh <export_root>/publication_scout/ACTIVE_PROJECTS/PS-A03_pos3 <outdir> <name> <cmd...>
cd "$1"; O=$2; name=$3; shift 3
{ echo "### cmd: $*"; echo "### start: $(date -u +%FT%TZ)"; s=$(date +%s.%N)
  timeout ${RUN_TIMEOUT:-600} "$@"; rc=$?
  e=$(date +%s.%N); echo "### exit: $rc"; echo "### wall_seconds: $(echo "$e - $s" | bc)"; } > $O/$name.out 2>&1
