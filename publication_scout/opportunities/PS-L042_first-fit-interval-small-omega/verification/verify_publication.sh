#!/usr/bin/env bash
# PS-L042 one-command clean-checkout publication gate (FF(2)=4, FF(3)=7, FF(4)=11 for First-Fit on
# interval graphs of clique number w, conditional on Lemma C of deep_dive.md).
#
# usage (from anywhere):  bash publication_scout/opportunities/PS-L042_first-fit-interval-small-omega/verification/verify_publication.sh
# env:   PSL042_EVIDENCE   path of the evidence JSON (default: verification/evidence_ps-l042.json)
#        PSL042_WORKDIR    scratch directory (default: mktemp -d); deleted at exit unless PSL042_KEEP=1
#
# Resource use: about 6-8 minutes on one core, peak about 1.5 GB RAM (two independent 4,876,733-state
# searches plus the invariant check). Single-threaded throughout.
# This gate checks computation only. It does NOT check novelty or the human proof of Lemma C.
# PASS is printed only as the very last line, after every stage has asserted its object counts.
set -euo pipefail

VDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$VDIR/.." && pwd)"
EVIDENCE="${PSL042_EVIDENCE:-$VDIR/evidence_ps-l042.json}"
WORK="${PSL042_WORKDIR:-$(mktemp -d "${TMPDIR:-/tmp}/psl042-gate.XXXXXX")}"
mkdir -p "$WORK"
STAGES="$WORK/stages.tsv"; : > "$STAGES"
COUNTS="$WORK/counts.tsv"; : > "$COUNTS"
T0=$(date +%s)
CURRENT_STAGE="startup"
FINISHED=0

die() { echo "GATE FAIL [$CURRENT_STAGE]: $*" >&2; exit 1; }
stage() { CURRENT_STAGE="$1"; STAGE_T0=$(date +%s); echo; echo "=== STAGE $1: $2"; }
stage_ok() {  # stage_ok "<objects checked summary>"
  local dt=$(( $(date +%s) - STAGE_T0 ))
  printf '%s\tPASS\t%s\t%s\n' "$CURRENT_STAGE" "$dt" "$1" >> "$STAGES"
  echo "--- STAGE $CURRENT_STAGE OK (${dt}s): $1"
}
count() { printf '%s\t%s\n' "$1" "$2" >> "$COUNTS"; }
# expect_eq NAME ACTUAL EXPECTED
expect_eq() { [[ "$2" == "$3" ]] || die "$1: expected '$3', got '$2'"; echo "  assert $1 = $3"; }
# grep_one FILE PATTERN : the pattern must occur (fixed string)
need() { grep -qF -- "$2" "$1" || die "missing expected output '$2' in $(basename "$1")"; }

write_evidence() {
  local status="$1"
  python3 - "$EVIDENCE" "$status" "$STAGES" "$COUNTS" "$ROOT" "$CURRENT_STAGE" "$(( $(date +%s) - T0 ))" <<'PY' || echo "warning: evidence JSON not written" >&2
import json, sys, hashlib, subprocess, platform, datetime
from pathlib import Path
out, status, stages, counts, root, cur, secs = sys.argv[1:8]
root = Path(root)
def sh(*a):
    try: return subprocess.run(a, capture_output=True, text=True, cwd=root).stdout.strip()
    except Exception: return ''
st = []
for line in Path(stages).read_text().splitlines():
    name, res, dt, what = line.split('\t', 3)
    st.append({'stage': name, 'result': res, 'seconds': int(dt), 'checked': what})
cn = {}
for line in Path(counts).read_text().splitlines():
    k, v = line.split('\t', 1)
    cn[k] = int(v) if v.lstrip('-').isdigit() else v
hashes = {}
man = root / 'verification' / 'manifest.sha256'
if man.exists():
    for line in man.read_text().splitlines():
        if line.strip():
            rel = line.split(None, 1)[1].lstrip('*').strip()
            p = (man.parent / rel)
            hashes[rel] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
ev = {
  'opportunity': 'PS-L042_first-fit-interval-small-omega',
  'claim': 'FF(2)=4, FF(3)=7, FF(4)=11 (First-Fit on interval graphs, clique number w), conditional on Lemma C',
  'status': status,
  'failed_stage': None if status == 'PASS' else cur,
  'commit': sh('git', 'rev-parse', 'HEAD') or 'unknown',
  'worktree_dirty_in_opportunity': bool(sh('git', 'status', '--porcelain', '--', '.')),
  'utc_finished': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
  'runtime_seconds': int(secs),
  'toolchain': {'python3': platform.python_version(),
                'gcc': sh('gcc', '--version').splitlines()[0] if sh('gcc', '--version') else None,
                'g++': sh('g++', '--version').splitlines()[0] if sh('g++', '--version') else None,
                'platform': platform.platform()},
  'stages': st,
  'counts': cn,
  'sha256_manifest_files': hashes,
  'scope_note': 'computational gate only; novelty and human review of Lemma C are not checked',
}
Path(out).write_text(json.dumps(ev, indent=2, sort_keys=False) + '\n')
print(f'evidence written: {out}')
PY
}
on_exit() {
  local rc=$?
  if [[ $FINISHED -ne 1 ]]; then
    printf '%s\tFAIL\t0\texit code %s\n' "$CURRENT_STAGE" "$rc" >> "$STAGES" 2>/dev/null || true
    write_evidence FAIL || true
    echo "GATE FAIL (stage $CURRENT_STAGE, exit $rc)" >&2
  fi
  if [[ "${PSL042_KEEP:-0}" != 1 && -z "${PSL042_WORKDIR:-}" ]]; then rm -rf "$WORK"; fi
}
trap on_exit EXIT

# --------------------------------------------------------------------------------------------------
stage S0_toolchain "required tools present; print versions (no tool is optional)"
ntools=0
for t in bash python3 gcc g++ sha256sum sort wc grep sed awk tail git mktemp; do
  command -v "$t" >/dev/null 2>&1 || die "required tool '$t' not found"
  ntools=$((ntools+1))
done
python3 -c 'import networkx' 2>/dev/null || die "required Python module 'networkx' not installed (check_ff_certificate.py uses it for the graph clique cross-check)"
echo "bash:     $BASH_VERSION"
echo "python3:  $(python3 --version 2>&1)"
echo "networkx: $(python3 -c 'import networkx; print(networkx.__version__)')"
echo "gcc:      $(gcc --version | head -1)"
echo "g++:      $(g++ --version | head -1)"
echo "uname:    $(uname -srm)"
echo "commit:   $(cd "$ROOT" && git rev-parse HEAD 2>/dev/null || echo unknown)"
expect_eq "tools found" "$ntools" 13
stage_ok "13 tools + networkx present"

# --------------------------------------------------------------------------------------------------
stage S1_manifest "frozen artifacts match verification/manifest.sha256"
[[ -s "$VDIR/manifest.sha256" ]] || die "manifest.sha256 missing or empty"
nman=$(grep -c . "$VDIR/manifest.sha256")
(cd "$VDIR" && sha256sum --strict -c manifest.sha256) > "$WORK/manifest.out" 2>&1 || { cat "$WORK/manifest.out"; die "sha256sum -c failed"; }
cat "$WORK/manifest.out"
nok=$(grep -c ': OK$' "$WORK/manifest.out")
expect_eq "manifest files OK" "$nok" "$nman"
expect_eq "manifest entries" "$nman" 15
count manifest_files_ok "$nok"
stage_ok "$nok/$nman frozen files hash-identical"

# --------------------------------------------------------------------------------------------------
stage S2_build "compile the three C/C++ programs into a scratch dir"
gcc -O3 -std=c11 -Wall "$VDIR/check_invariant.c" -o "$WORK/check_invariant"
g++ -O3 -std=c++17 "$ROOT/work/A2_automaton/ffauto.cpp" -o "$WORK/ffauto"
g++ -O3 -std=c++17 "$VDIR/ff_upper_bfs2.cpp" -o "$WORK/ff_upper_bfs2"
nbin=0; for b in check_invariant ffauto ff_upper_bfs2; do [[ -x "$WORK/$b" ]] || die "$b not built"; nbin=$((nbin+1)); done
expect_eq "binaries built" "$nbin" 3
stage_ok "3 binaries built"

# --------------------------------------------------------------------------------------------------
stage S3_lower_certs "definition-level lower-bound certificates (check_ff_certificate.py, sweep + networkx clique)"
ncert=0
for spec in "w2k4.json 8 2 4" "w3k7.json 19 3 7" "w4k11_min.json 118 4 11"; do
  set -- $spec
  out="$WORK/cert_$1.out"
  python3 "$VDIR/check_ff_certificate.py" --negative-controls "$VDIR/certs/$1" > "$out" 2>&1 || { cat "$out"; die "certificate $1 (with negative controls) failed"; }
  cat "$out"
  need "$out" "intervals checked=$2 "
  need "$out" "FF colours used=$4 clique(sweep)=$3 clique(graph)=$3 target k=$4 w=$3 -> ACCEPT"
  need "$out" "control w-1: REJECT"
  need "$out" "control k+1: REJECT"
  grep -q 'ACCEPT(!)' "$out" && die "a negative control of $1 was accepted"
  ncert=$((ncert+1)); count "cert_${1%.json}_intervals" "$2"
done
out="$WORK/cert_w4k11.out"
python3 "$VDIR/check_ff_certificate.py" "$VDIR/certs/w4k11.json" > "$out" 2>&1 || { cat "$out"; die "certificate w4k11.json failed"; }
cat "$out"
need "$out" "intervals checked=4909 pairs examined=12046686 FF colours used=11 clique(sweep)=4 clique(graph)=4 target k=11 w=4 -> ACCEPT"
ncert=$((ncert+1)); count cert_w4k11_intervals 4909
expect_eq "lower-bound certificates accepted" "$ncert" 4
stage_ok "4 certificates (8+19+118+4909 intervals) accepted; 3x(w-1,k+1,200 mutations, top-deletion) controls"

# --------------------------------------------------------------------------------------------------
stage S4_verify_publication_py "verify_publication.py full mode (regenerates + checks 66 / 7,057 / 4,876,733-state invariants)"
out="$WORK/verify_publication_py.out"
python3 "$VDIR/verify_publication.py" > "$out" 2>&1 || { cat "$out"; die "verify_publication.py failed"; }
cat "$out"
need "$out" "LOWER w2k4.json: n=8 clique=2 FF=4"
need "$out" "LOWER w3k7.json: n=19 clique=3 FF=7"
need "$out" "LOWER w4k11_min.json: n=118 clique=4 FF=11"
need "$out" "restrict=0 w=2 k=5 REJECT visited_states=66 expanded=66"
need "$out" "restrict=0 w=3 k=8 REJECT visited_states=7057 expanded=7057"
need "$out" "restrict=0 w=4 k=12 REJECT visited_states=4876733 expanded=4876733"
need "$out" "w=2 k=5 INVARIANT OK: start states checked=15, transitions checked=260, states=66"
need "$out" "w=3 k=8 INVARIANT OK: start states checked=92, transitions checked=41022, states=7057"
need "$out" "w=4 k=12 INVARIANT OK: start states checked=793, transitions checked=34371727, states=4876733"
need "$out" "FULL PASS: lower bounds and unrestricted invariants certify FF(2)=4, FF(3)=7, FF(4)=11"
grep -q 'QUICK PASS' "$out" && die "quick mode ran instead of full mode"
nbad=$(grep -c '^BAD INPUT' "$out" || true); expect_eq "malformed/invocation controls rejected" "$nbad" 10
nfail=$(grep -c '^FAIL (I' "$out" || true);  expect_eq "corrupt-invariant controls failed" "$nfail" 2
nacc=$(grep -c ' ACCEPT visited_states=' "$out" || true); expect_eq "positive search controls accepted" "$nacc" 3
PY_SHA_W4K12=$(awk '/^SHA256 w4k12 /{print $3}' "$out")
[[ ${#PY_SHA_W4K12} -eq 64 ]] || die "no SHA256 for w4k12 in verify_publication.py output"
count ff4_invariant_states 4876733; count ff4_invariant_start_states 793; count ff4_invariant_transitions 34371727
count ff3_invariant_states 7057; count ff3_invariant_transitions 41022; count ff2_invariant_states 66
stage_ok "3 lower certs, 3 invariants (66+7057+4876733 states, 260+41022+34371727 transitions), 2 corrupt + 10 malformed + 3 positive controls"

# --------------------------------------------------------------------------------------------------
stage S5_regen_and_frozen "regenerate invariants in-gate; compare with committed w2k5/w3k8 certs; distinctness; determinism"
"$WORK/ffauto" 2 5 6000000 0 "$WORK/w2k5.txt" | tee "$WORK/regen.out"
"$WORK/ffauto" 3 8 6000000 0 "$WORK/w3k8.txt" | tee -a "$WORK/regen.out"
"$WORK/ffauto" 4 12 6000000 0 "$WORK/w4k12.txt" | tee -a "$WORK/regen.out"
need "$WORK/regen.out" "w=4 k=12 REJECT visited_states=4876733 expanded=4876733"
ninv=0
for spec in "w2k5 66" "w3k8 7057" "w4k12 4876733"; do
  set -- $spec
  expect_eq "$1 lines" "$(wc -l < "$WORK/$1.txt" | tr -d ' ')" "$2"
  expect_eq "$1 distinct lines" "$(sort -u "$WORK/$1.txt" | wc -l | tr -d ' ')" "$2"
  ninv=$((ninv+1))
done
expect_eq "w4k12 raw sha256 equals verify_publication.py's" "$(sha256sum "$WORK/w4k12.txt" | awk '{print $1}')" "$PY_SHA_W4K12"
W4K12_SORTED_SHA=$(LC_ALL=C sort "$WORK/w4k12.txt" | sha256sum | awk '{print $1}')
echo "  w4k12 sorted sha256 $W4K12_SORTED_SHA"
count ff4_invariant_sorted_sha256 "$W4K12_SORTED_SHA"
nfrozen=0
for spec in "w2k5 2 5 66" "w3k8 3 8 7057"; do
  set -- $spec
  f="$VDIR/certs/invariant_$1.txt"
  expect_eq "committed $1 sorted-equal to regenerated" \
    "$(LC_ALL=C sort "$f" | sha256sum | awk '{print $1}')" "$(LC_ALL=C sort "$WORK/$1.txt" | sha256sum | awk '{print $1}')"
  "$WORK/check_invariant" "$2" "$3" "$f" > "$WORK/frozen_$1.out" || { cat "$WORK/frozen_$1.out"; die "committed $1 invariant rejected"; }
  cat "$WORK/frozen_$1.out"
  need "$WORK/frozen_$1.out" "w=$2 k=$3 INVARIANT OK"
  need "$WORK/frozen_$1.out" "states=$4 "
  nfrozen=$((nfrozen+1))
done
expect_eq "committed invariants re-checked" "$nfrozen" 2
stage_ok "3 regenerated invariants (66/7057/4876733 distinct states); 2 committed invariants sorted-identical and re-checked"

# --------------------------------------------------------------------------------------------------
stage S6_negative_controls "invariant_negative_controls.sh C1-C7 + closure_dump.py C8-C10 (every corruption must be rejected)"
out="$WORK/negctl.out"
bash "$VDIR/invariant_negative_controls.sh" "$WORK/check_invariant" "$WORK/w3k8.txt" "$WORK/w4k12.txt" "$WORK" > "$out" 2>&1 \
  || { cat "$out"; die "negative-control script itself errored"; }
cat "$out"
nctl=$(grep -c '^exit=' "$out" || true)
expect_eq "negative controls run (C1 x5, C2..C7)" "$nctl" 11
nrej=$(grep -cE '^exit=(1|2)$' "$out" || true)
expect_eq "negative controls rejected with exit 1 or 2" "$nrej" 11
nfailmsg=$(grep -cE '^(FAIL \((I|II|III)\)|BAD INPUT)' "$out" || true)
expect_eq "rejection messages (FAIL/BAD INPUT)" "$nfailmsg" 11
[[ "$(tail -1 "$out")" == "w=3 k=8 INVARIANT OK:"* ]] || die "genuine w=3,k=8 control at the end did not pass"
# C8-C10 (previously ad hoc; now part of the gate)
python3 "$VDIR/closure_dump.py" 3 7 "$WORK/c8_full.txt" "$WORK/c9_noacc.txt" | tee "$WORK/closure.out"
set +e; "$WORK/check_invariant" 3 7 "$WORK/c8_full.txt" > "$WORK/c8.out" 2>&1; rc8=$?
"$WORK/check_invariant" 3 7 "$WORK/c9_noacc.txt" > "$WORK/c9.out" 2>&1; rc9=$?; set -e
cat "$WORK/c8.out" "$WORK/c9.out"
expect_eq "C8 closure of ACCEPT instance (3,7) exit" "$rc8" 1; need "$WORK/c8.out" "FAIL (III) accepting state in invariant"
expect_eq "C9 same minus accepting states exit" "$rc9" 1; grep -qE '^FAIL \((I|II)\)' "$WORK/c9.out" || die "C9 did not fail closure"
python3 "$VDIR/closure_dump.py" 3 8 "$WORK/c10_full.txt" "$WORK/c10_noacc.txt" | tee -a "$WORK/closure.out"
need "$WORK/closure.out" "w=3 k=8 closure states=7057 accepting=0"
"$WORK/check_invariant" 3 8 "$WORK/c10_full.txt" > "$WORK/c10.out" || { cat "$WORK/c10.out"; die "C10 independent closure rejected"; }
cat "$WORK/c10.out"; need "$WORK/c10.out" "w=3 k=8 INVARIANT OK"
expect_eq "C10 closure_dump (3,8) sorted-identical to ffauto invariant" \
  "$(LC_ALL=C sort "$WORK/c10_full.txt" | sha256sum | awk '{print $1}')" "$(LC_ALL=C sort "$WORK/w3k8.txt" | sha256sum | awk '{print $1}')"
count negative_controls_rejected $((nrej + 2))
stage_ok "13 corruptions rejected (11 script controls incl. 2 on the FF(4) invariant + C8,C9); C10 + genuine w3k8 accepted"

# --------------------------------------------------------------------------------------------------
stage S7_independent_bfs "independent searches: ff_upper_bfs.py (small) and ff_upper_bfs2.cpp incl. exact (4,12) count"
out="$WORK/bfs.out"; : > "$out"
nsmall=0
for spec in "1 1 1 ACCEPT" "1 2 2 REJECT" "2 4 41 ACCEPT" "2 5 66 REJECT" "3 7 3423 ACCEPT" "3 8 7057 REJECT"; do
  set -- $spec
  for impl in py cpp; do
    if [[ $impl == py ]]; then python3 "$VDIR/ff_upper_bfs.py" "$1" "$2" > "$WORK/bfspy.out"; r=$(sed -n 1p "$WORK/bfspy.out"); else r=$("$WORK/ff_upper_bfs2" "$1" "$2"); fi
    echo "[$impl] $r" | tee -a "$out"
    [[ "$r" == "w=$1 k=$2 reachable_states=$3 "*"-> $4"* ]] || die "$impl ($1,$2): expected $3 states, $4"
    nsmall=$((nsmall+1))
  done
done
expect_eq "small independent cases" "$nsmall" 12
r=$("$WORK/ff_upper_bfs2" 4 12); echo "[cpp] $r" | tee -a "$out"
[[ "$r" == "w=4 k=12 reachable_states=4876733 transitions_tried="*"-> REJECT (FF(w) < k)" ]] || die "ff_upper_bfs2 (4,12) mismatch"
trans=$(sed -E 's/.*transitions_tried=([0-9]+).*/\1/' <<<"$r")
expect_eq "bfs2 (4,12) transitions tried" "$trans" 3867249269
count bfs2_w4k12_states 4876733; count bfs2_w4k12_transitions_tried "$trans"
stage_ok "12 small cases (2 implementations) + exact (4,12): 4876733 states, REJECT, equal to the invariant size"

# --------------------------------------------------------------------------------------------------
CURRENT_STAGE="S8_evidence"; STAGE_T0=$(date +%s)
echo; echo "=== STAGE S8_evidence: write $EVIDENCE"
stage_ok "evidence JSON"
write_evidence PASS
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["status"]=="PASS" and len(d["stages"])==9, d["stages"]' "$EVIDENCE" \
  || die "evidence JSON incomplete"
FINISHED=1
echo
echo "stages: $(cut -f1 "$STAGES" | tr '\n' ' ')"
echo "runtime: $(( $(date +%s) - T0 ))s"
echo "PASS"
