#!/usr/bin/env bash
# Resumable driver for the P02 seed censuses cited in src/p02/EXTEND_README.md ("Results").
#
#   bash results/P02/censuses/run_censuses.sh          # from anywhere; runs from the repo root
#
# Each job is one run of the engine's CLI: the census on one triple of the seed, with the
# cross-check (i) on a second triple (--cross), exact re-check of the three triple conditions
# on every visited point (--check-triple all) and ellsaturation to 5000 (--saturation 5000).
# The CLI writes <job>.json atomically (via <job>.json.tmp and a rename) only when the job is
# complete, so a job whose JSON exists is done and is skipped.  After a VM restart, run this
# script again: only the unfinished jobs are repeated (each takes a few minutes at most).
# Every attempt appends to <job>.log (a header line with the UTC time and the exact command,
# then the CLI's stdout/stderr, then the exit status).  Two jobs run at a time, niced.
set -u
cd "$(dirname "$0")/../../.."
OUT=results/P02/censuses
SEED1="243/560 1147/5040 1100/63 7820/567 95/112"
SEED2="7657/420 480/91 441/260 425/1092 191840/273"

job() {  # job <name> <elements> <triple> <cross triple> <height>
    local name=$1 elems=$2 tri=$3 cross=$4 B=$5
    local json=$OUT/$name.json log=$OUT/$name.log
    if [ -s "$json" ]; then
        echo "skip $name: $json exists"
        return 0
    fi
    # shellcheck disable=SC2086
    local cmd="python3 -m src.p02.extend $elems --triple $tri --cross $cross --height $B --saturation 5000 --check-triple all --json $json"
    echo "# attempt started $(date -u +%Y-%m-%dT%H:%M:%SZ) on $(hostname): nice -n 5 $cmd" >> "$log"
    # shellcheck disable=SC2086
    nice -n 5 $cmd >> "$log" 2>&1
    local st=$?
    echo "# attempt finished $(date -u +%Y-%m-%dT%H:%M:%SZ) with exit status $st" >> "$log"
    echo "$name: exit status $st"
}

lane1() {
    job seed1_B1000 "$SEED1" 0,1,3 1,3,4 1000
    job seed1_B4000 "$SEED1" 0,1,3 1,3,4 4000
}
lane2() {
    job seed2_B1000 "$SEED2" 1,2,3 0,1,2 1000
    job seed2_B4000 "$SEED2" 1,2,3 0,1,2 4000
}
lane1 &
lane2 &
wait

# verdicts and checksums of every finished result
python3 - "$OUT" <<'EOF'
import json, sys, os
out = sys.argv[1]
known = {"seed1": {"196/45", "38269/6480"}, "seed2": {"13/105", "43953/39605"}}
bad = 0
for name in ("seed1_B1000", "seed2_B1000", "seed1_B4000", "seed2_B4000"):
    p = os.path.join(out, name + ".json")
    if not os.path.exists(p):
        print("%-12s MISSING" % name)
        bad += 1
        continue
    d = json.load(open(p))
    r1, r2, cc = d["result"], d["cross_result"], d["cross_check"]
    e1 = {e["x"] for e in r1["extensions"]}
    e2 = {e["x"] for e in r2["extensions"]}
    ok = (r1["certified"] and r2["certified"] and cc["agree"] and not d["mismatch"]
          and e1 == e2 == known[name[:5]])
    bad += not ok
    print("%-12s %s  triples %s/%s  radius %s/%s  points %d/%d  ext %s" % (
        name, "OK" if ok else "NOT OK", r1["triple_indices"], r2["triple_indices"],
        r1["certified_radius"], r2["certified_radius"], r1["points_examined"],
        r2["points_examined"], sorted(e1)))
sys.exit(1 if bad else 0)
EOF
st=$?
( cd "$OUT" && sha256sum seed*_B*.json > SHA256SUMS )
exit $st
