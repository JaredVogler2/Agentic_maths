#!/bin/sh
# RED TEAM RT01 (2026-10-04): independent P2 re-derivation in awk (no Python, no DuckDB, no shared code).
# Usage: rt_p2_awk.sh INGREDIENT "Q1 Q2 ..." "pt1|pt2|..." ["indi1|indi2|..."]
# Quarters given as e.g. 23Q2. Dedup rule (FDA README): per CASEID keep latest FDA_DT, tie -> largest PRIMARYID;
# CASEIDs in DELETE files (all whitespace stripped) removed. Exposure: role_cod == PS and
# (prod_ai contains INGREDIENT as substring, or prod_ai empty and drugname contains it). Unit = case.
# Prints N, drug_total, event_total, a per PT (and indication-restricted exposure when given).
ING="$1"; QS="$2"; PTS="$3"; INDIS="$4"
D=/tmp/claude-0/faers/ascii
FILES=""
for q in $QS; do FILES="$FILES $D/DELETE$q.txt"; done
for q in $QS; do FILES="$FILES $D/DEMO$q.txt"; done
for q in $QS; do FILES="$FILES $D/DRUG$q.txt $D/INDI$q.txt"; done
for q in $QS; do FILES="$FILES $D/REAC$q.txt"; done
LC_ALL=C awk -F'$' -v ING="$ING" -v PTS="$PTS" -v INDIS="$INDIS" '
BEGIN { np = split(PTS, P, "|"); for (i = 1; i <= np; i++) want[tolower(P[i])] = i
        ni = split(INDIS, IL, "|"); for (i = 1; i <= ni; i++) wanti[tolower(IL[i])] = 1 }
{ sub(/\r$/, "") }
FILENAME ~ /DELETE/ { x = $0; gsub(/[ \t]/, "", x); if (x != "") del[x] = 1; next }
FNR == 1 { next }
FILENAME ~ /DEMO/ {
  pid = $1; cid = $2; fd = $8
  if (cid in del) next
  if (!(cid in bestpid) || fd > bestfd[cid] || (fd == bestfd[cid] && pid + 0 > bestpid[cid] + 0)) { bestpid[cid] = pid; bestfd[cid] = fd }
  next }
FILENAME ~ /DRUG/ {
  if (!demo_done) { for (c in bestpid) kept[bestpid[c]] = 1; demo_done = 1; for (k in kept) N++ }
  if (!($1 in kept)) next
  if ($4 != "PS") next
  pa = toupper($6); dn = toupper($5)
  if (index(pa, ING) > 0 || (pa == "" && index(dn, ING) > 0)) { expo[$1] = 1; seqs[$1 "," $3] = 1 }
  next }
FILENAME ~ /INDI/ {
  if (ni == 0) next
  if (($1 "," $3) in seqs && (tolower($4) in wanti)) expi[$1] = 1
  next }
FILENAME ~ /REAC/ {
  if (!($1 in kept)) next
  p = tolower($3); if (!(p in want)) next
  key = $1 SUBSEP p; if (key in seen) next; seen[key] = 1
  E[p]++; if ($1 in expo) A[p]++; if ($1 in expi) AI[p]++
  next }
END {
  for (k in expo) Dn++; for (k in expi) DI++
  printf "N=%d drug_total=%d drug_total_indication=%d\n", N, Dn, DI
  for (i = 1; i <= np; i++) { p = tolower(P[i]); printf "PT=%s|event_total=%d|a=%d|a_indication=%d\n", P[i], E[p], A[p], AI[p] }
  printf "objects_checked: %d PTs, kept cases %d\n", np, N
}' $FILES
