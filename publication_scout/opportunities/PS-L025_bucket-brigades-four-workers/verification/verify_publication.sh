#!/usr/bin/env bash
# PS-L025 one-command clean-checkout publication gate for Theorem A / Theorem A' (n = 4 bucket brigade,
# fastest-to-slowest speeds; manuscript/THEOREM_A_WRITEUP.md).
#
# usage (from anywhere):  bash publication_scout/opportunities/PS-L025_bucket-brigades-four-workers/verification/verify_publication.sh
# env:   PSL025_EVIDENCE   path of the evidence JSON (default: verification/evidence_ps-l025.json)
#        PSL025_WORKDIR    scratch directory (default: mktemp -d); deleted at exit unless PSL025_KEEP=1
#
# Requires python3 with sympy==1.14.0 and mpmath==1.3.0 (pinned; theorem_a_certificates.py imports sympy;
# verify_all.py and check_minimal.py are standard library only). About 30-40 s on one core. Single-threaded.
# This gate checks computation only. It does NOT check the hand proofs, novelty, or statement fidelity, and every
# checker in it was written by AI agents of one model family (correlated evidence).
# PASS is printed only as the very last line, after every stage has asserted its object counts.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1  # keep the checkout clean (verify_all.py imports event_sim.py)

VDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$VDIR/.." && pwd)"
EVIDENCE="${PSL025_EVIDENCE:-$VDIR/evidence_ps-l025.json}"
WORK="${PSL025_WORKDIR:-$(mktemp -d "${TMPDIR:-/tmp}/psl025-gate.XXXXXX")}"
mkdir -p "$WORK" "$(dirname "$EVIDENCE")"
STAGES="$WORK/stages.tsv"; : > "$STAGES"
COUNTS="$WORK/counts.tsv"; : > "$COUNTS"
T0=$(date +%s)
CURRENT_STAGE="startup"
FINISHED=0
SYMPY_PIN="1.14.0"
MPMATH_PIN="1.3.0"

die() { echo "GATE FAIL [$CURRENT_STAGE]: $*" >&2; exit 1; }
stage() { CURRENT_STAGE="$1"; STAGE_T0=$(date +%s); echo; echo "=== STAGE $1: $2"; }
stage_ok() {
  local dt=$(( $(date +%s) - STAGE_T0 ))
  printf '%s\tPASS\t%s\t%s\n' "$CURRENT_STAGE" "$dt" "$1" >> "$STAGES"
  echo "--- STAGE $CURRENT_STAGE OK (${dt}s): $1"
}
count() { printf '%s\t%s\n' "$1" "$2" >> "$COUNTS"; }
expect_eq() { [[ "$2" == "$3" ]] || die "$1: expected '$3', got '$2'"; echo "  assert $1 = $3"; }
need() { grep -qF -- "$2" "$1" || die "missing expected output '$2' in $(basename "$1")"; }
# need_count FILE LABEL N : a line '  <LABEL><spaces><N>' must occur (object-count table of a checker)
need_count() {
  local got
  got=$(awk -v lab="$2" '{ line=$0; sub(/^ +/, "", line); n=$NF; sub(/ +[0-9]+$/, "", line); if (line == lab) print n }' "$1" | head -1)
  [[ "$got" == "$3" ]] || die "$(basename "$1"): count '$2' expected $3, got '${got:-none}'"
  echo "  assert count '$2' = $3"
}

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
def ver(mod):
    try:
        return __import__(mod).__version__
    except Exception:
        return None
ev = {
  'opportunity': 'PS-L025_bucket-brigades-four-workers',
  'claim': "Theorem A (n=4, v1>v2>v3>v4) and Theorem A' (v1>v2>=v3>=v4, v2>v4): every orbit reaches the standard "
           "4-cycle or lands exactly on one of the exceptional periodic orbits (manuscript/THEOREM_A_WRITEUP.md)",
  'status': status,
  'failed_stage': None if status == 'PASS' else cur,
  'commit': sh('git', 'rev-parse', 'HEAD') or 'unknown',
  'worktree_dirty_in_opportunity': bool(sh('git', 'status', '--porcelain', '--', '.')),
  'utc_finished': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
  'runtime_seconds': int(secs),
  'toolchain': {'python3': platform.python_version(), 'sympy': ver('sympy'), 'mpmath': ver('mpmath'),
                'platform': platform.platform()},
  'stages': st,
  'counts': cn,
  'sha256_manifest_files': hashes,
  'scope_note': 'computational gate only; hand proofs, novelty and statement fidelity are not checked; all checkers '
                'were written by AI agents of one model family (correlated evidence)',
}
Path(out).write_text(json.dumps(ev, indent=2) + '\n')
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
  if [[ "${PSL025_KEEP:-0}" != 1 && -z "${PSL025_WORKDIR:-}" ]]; then rm -rf "$WORK"; fi
}
trap on_exit EXIT

# --------------------------------------------------------------------------------------------------
stage S0_dependency_pins "required tools present; pinned Python dependencies (sympy==$SYMPY_PIN, mpmath==$MPMATH_PIN)"
ntools=0
for t in bash python3 sha256sum grep awk sed cp mktemp; do
  command -v "$t" >/dev/null 2>&1 || die "required tool '$t' not found"
  ntools=$((ntools+1))
done
expect_eq "tools found" "$ntools" 8
PYV=$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])')
[[ "$PYV" == 3.* ]] || die "python3 is not Python 3 ($PYV)"
python3 -c 'import sympy, mpmath' 2>/dev/null || die "sympy/mpmath not installed (pip install sympy==$SYMPY_PIN mpmath==$MPMATH_PIN)"
expect_eq "sympy version" "$(python3 -c 'import sympy; print(sympy.__version__)')" "$SYMPY_PIN"
expect_eq "mpmath version" "$(python3 -c 'import mpmath; print(mpmath.__version__)')" "$MPMATH_PIN"
# the minimal checker must be standard-library only and must not import project code
nimp=$(grep -cE '^(import|from) ' "$VDIR/check_minimal.py")
nstd=$(grep -cE '^(import (random|sys)|from (fractions|itertools) import )' "$VDIR/check_minimal.py")
expect_eq "check_minimal.py imports are stdlib (random, sys, fractions, itertools) only" "$nimp" "$nstd"
echo "bash:    $BASH_VERSION"
echo "python3: $PYV (CI pin 3.11.16)"
echo "uname:   $(uname -srm)"
echo "commit:  $(cd "$ROOT" && git rev-parse HEAD 2>/dev/null || echo unknown)"
count python3 "$PYV"
stage_ok "8 tools; sympy $SYMPY_PIN, mpmath $MPMATH_PIN; check_minimal.py stdlib-only ($nimp import lines)"

# --------------------------------------------------------------------------------------------------
stage S1_theorem_a_certificates "theorem_a_certificates.py (C0-C7, C4T, C5N, C5T; sympy symbolic + exact Fractions)"
out="$WORK/theorem_a_certificates.out"
python3 "$VDIR/theorem_a_certificates.py" > "$out" 2>&1 || { cat "$out"; die "theorem_a_certificates.py failed"; }
cat "$out"
[[ "$(tail -1 "$out")" == "PASS" ]] || die "theorem_a_certificates.py: last line is not PASS"
need "$out" "Failures: 0"
grep -q 'FAIL' "$out" && die "a FAIL line appeared in theorem_a_certificates.py output"
for spec in \
  "C0 resets compared (min formula vs event simulation)|3000" \
  "C1 face step maps derived and checked|11" \
  "C2 return maps (class x phase) with verified charpoly|11" \
  "C3 identities|5" \
  "C4 exceptional orbits (symbolic)|4" \
  "C4 hand positivity decompositions verified|7" \
  "C4 identities|1" \
  "C4 orbit gaps proved positive|28" \
  "C4T gaps vanishing exactly as predicted (O_adj at v3 = v4)|4" \
  "C4T tie-face certificates (positive)|70" \
  "C5 exceptional orbits checked with the true map|960" \
  "C5 orbit steps checked for Lemma 1/Lemma 2|4962" \
  "C5 regime points (face matrix == true map)|4805" \
  "C5 speed vectors|240" \
  "C5N exceptional orbits checked with the true map|160" \
  "C5N orbit steps checked for Lemma 1/Lemma 2|3063" \
  "C5N regime points (face matrix == true map)|1132" \
  "C5N speed vectors|40" \
  "C5T exceptional orbits checked with the true map|74" \
  "C5T orbit steps checked for Lemma 1/Lemma 2|6457" \
  "C5T regime points (face matrix == true map)|435" \
  "C5T speed vectors|21" \
  "C6 example orbits|4" \
  "C6 tie-family points (scope remark)|39" \
  "C7 negative controls rejected|5" \
  "positivity certificates (alpha,beta,gamma substitution)|44"; do
  need_count "$out" "${spec%|*}" "${spec#*|}"
  count "cert ${spec%|*}" "${spec#*|}"
done
need "$out" "O_adj gaps vanishing at v3 = v4: 4 (predicted 4)"
stage_ok "26 count assertions (3000 C0 resets, 11 face maps, 11 return maps, 44 positivity certs, 1194 true-map orbits, 6372 regime points, 14482 Lemma 1/2 steps, 5 planted errors rejected)"

# --------------------------------------------------------------------------------------------------
stage S2_verify_all "verify_all.py (V1-V7, event-simulation verifier of F01-F05)"
out="$WORK/verify_all.out"
python3 "$VDIR/verify_all.py" > "$out" 2>&1 || { cat "$out"; die "verify_all.py failed"; }
cat "$out"
[[ "$(tail -1 "$out")" == "TOTAL FAILURES: 0" ]] || die "verify_all.py: last line is not 'TOTAL FAILURES: 0'"
grep -q '^FAIL' "$out" && die "a FAIL line appeared in verify_all.py output"
need "$out" "V1: 3000 random (speeds,state) pairs, n=2..6, closed form == event sim"
need "$out" "V2: 3000 checks of ADLM Lemma 2.1 formula against event sim"
need "$out" "V3: 4 speed vectors: standard 3-cycle and theta-cycle"
need "$out" "V4: 13 certified attracting cycles re-verified"
need "$out" "V5: standard n-cycle confirmed for 4 values of n"
need "$out" "V6: 13 exact period-2 points on the segment fp + t*w checked"
need "$out" "V7: 12000 exact reset steps with non-increasing speeds, glue count never decreased"
V1NEG=$(sed -nE 's/.*negative control \(no blocking\) disagreed on ([0-9]+).*/\1/p' "$out")
[[ -n "$V1NEG" && "$V1NEG" -gt 0 ]] || die "V1 negative control (no blocking) not rejected"
V7NEG=$(sed -nE 's/.*decreased it in ([0-9]+) of 300 cases.*/\1/p' "$out")
[[ -n "$V7NEG" && "$V7NEG" -gt 0 ]] || die "V7 negative control not rejected"
count verify_all_V1_pairs 3000; count verify_all_V4_cycles 13; count verify_all_V7_steps 12000
count verify_all_V1_noblocking_disagreements "$V1NEG"; count verify_all_V7_negctl_decreases "$V7NEG"
stage_ok "V1 3000 + V2 3000 + V3 4 + V4 13 + V5 4 + V6 13 + V7 12000 objects; V1/V4/V7 controls rejected"

# --------------------------------------------------------------------------------------------------
stage S3_check_minimal "check_minimal.py (stdlib-only definition-level checker written from SPEC.md)"
out="$WORK/check_minimal.out"
python3 "$VDIR/check_minimal.py" > "$out" 2>&1 || { cat "$out"; die "check_minimal.py failed"; }
cat "$out"
[[ "$(tail -1 "$out")" == "CHECK_MINIMAL PASS" ]] || die "check_minimal.py: last line is not CHECK_MINIMAL PASS"
need "$out" "Failures: 0"
need "$out" "speed vectors: grid=84 near-tie=5 tie=9"
for spec in \
  "Schur-Cohn self-tests|5" \
  "M1 resets: closed form == event simulation|2000" \
  "M2 speed vectors with exact standard 4-cycle|98" \
  "M3 balanced fixed point == ADLM p.3 formula|98" \
  "M3 degenerate O_adj (v3 = v4) on the standard cycle|5" \
  "M3 exceptional orbits exact (true map, event sim, zero sets, min period)|387" \
  "M4 return maps: affine, charpoly = (lam-1)chi, chi expanding (exact Schur-Cohn)|387" \
  "M5 orbits landing exactly on an exceptional orbit|1" \
  "M5 orbits reaching the standard cycle|735" \
  "M5 reset steps checked for Lemma 1|3872" \
  "M6 neutral-family points at v=(2,1,1,1) (scope: v2=v3=v4 excluded)|9"; do
  need_count "$out" "${spec%|*}" "${spec#*|}"
  count "min ${spec%|*}" "${spec#*|}"
done
need "$out" "outcomes: {'STD': 735, 'EXC': 1, 'UNDECIDED': 0}"
stage_ok "2000 resets, 98 speed vectors x (standard cycle, x*), 387 exceptional orbits + 387 return maps, 736 decided orbits (0 undecided), 9 scope points"

# --------------------------------------------------------------------------------------------------
stage S4_negative_controls "mutated inputs must be REJECTED (check_minimal --mutate x7; mutated certificate copy; mutated cycle data; tampered manifest)"
nctl=0
for kind in speeds_order speeds_guard orbit_point poly_coeff trace no_blocking schur; do
  o="$WORK/mut_$kind.out"
  set +e; python3 "$VDIR/check_minimal.py" --mutate "$kind" > "$o" 2>&1; rc=$?; set -e
  cat "$o"
  grep -q 'ACCEPT(!)' "$o" && die "negative control '$kind' was ACCEPTED"
  expect_eq "control $kind exit code (3 = rejected)" "$rc" 3
  need "$o" "MUTATION $kind: REJECT"
  nctl=$((nctl+1))
done
need "$WORK/mut_orbit_point.out" "perturbed orbits rejected: 60 of 60"
need "$WORK/mut_speeds_order.out" "MUTATION speeds_order: REJECT (8 failed checks"
# (b) planted error in a copy of the sympy certificate script: wrong adjacent multiplier r1*r2 instead of r1*r3
cp "$VDIR/theorem_a_certificates.py" "$WORK/cert_mut.py"
sed -i "s/'adjacent': lam - r1 \* r3,/'adjacent': lam - r1 * r2,/" "$WORK/cert_mut.py"
cmp -s "$VDIR/theorem_a_certificates.py" "$WORK/cert_mut.py" && die "mutation of theorem_a_certificates.py copy did not apply"
set +e; python3 "$WORK/cert_mut.py" > "$WORK/cert_mut.out" 2>&1; rc=$?; set -e
tail -3 "$WORK/cert_mut.out"
expect_eq "mutated certificate script exit code" "$rc" 1
need "$WORK/cert_mut.out" "C2 charpoly mismatch adjacent"
nctl=$((nctl+1))
# (c) perturbed start point of one certified attracting cycle (F02 data) must make verify_all.py fail
mkdir -p "$WORK/tree/verification" "$WORK/tree/work/A1_exact_reset_map"
cp "$VDIR/verify_all.py" "$VDIR/event_sim.py" "$WORK/tree/verification/"
python3 - "$ROOT/work/A1_exact_reset_map/certified_cycles4.json" "$WORK/tree/work/A1_exact_reset_map/certified_cycles4.json" <<'PY'
import json, sys
from fractions import Fraction as Fr
d = json.load(open(sys.argv[1]))
i = next(k for k, e in enumerate(d) if e.get("attracting_certified"))
s = [Fr(c) for c in d[i]["start"]]
s[1] += Fr(1, 10 ** 9)
d[i]["start"] = [str(c) for c in s]
json.dump(d, open(sys.argv[2], "w"))
print("perturbed start of certified cycle", i, "speeds", d[i]["speeds"])
PY
set +e; python3 "$WORK/tree/verification/verify_all.py" > "$WORK/va_mut.out" 2>&1; rc=$?; set -e
grep -E '^FAIL: V4|TOTAL' "$WORK/va_mut.out" | head -3
expect_eq "verify_all.py on perturbed cycle data exit code" "$rc" 1
need "$WORK/va_mut.out" "FAIL: V4 not closed"
nctl=$((nctl+1))
# (d) a tampered copy of a manifest file must fail sha256sum -c
mkdir -p "$WORK/mantree/verification" "$WORK/mantree/manuscript"
cp "$VDIR/manifest.sha256" "$WORK/mantree/verification/"
(cd "$VDIR" && for f in $(awk '{print $2}' manifest.sha256); do mkdir -p "$WORK/mantree/verification/$(dirname "$f")"; cp "$f" "$WORK/mantree/verification/$f"; done)
(cd "$WORK/mantree/verification" && sha256sum --strict -c --quiet manifest.sha256) || die "untampered manifest copy did not verify"
sed -i 's/v_1 > v_2 > v_3 > v_4 > 0/v_1 > v_2 > v_3 > v_4 >= 0/' "$WORK/mantree/manuscript/THEOREM_A_WRITEUP.md"
set +e; (cd "$WORK/mantree/verification" && sha256sum --strict -c --quiet manifest.sha256) > "$WORK/man_mut.out" 2>&1; rc=$?; set -e
cat "$WORK/man_mut.out"
[[ $rc -ne 0 ]] || die "tampered write-up passed the manifest check"
need "$WORK/man_mut.out" "THEOREM_A_WRITEUP.md: FAILED"
nctl=$((nctl+1))
expect_eq "negative controls rejected" "$nctl" 10
count negative_controls_rejected "$nctl"
stage_ok "10 controls rejected: 7 check_minimal mutations (incl. 60/60 perturbed orbits), mutated sympy script, perturbed F02 cycle, tampered write-up"

# --------------------------------------------------------------------------------------------------
stage S5_manifest "files the claim depends on match verification/manifest.sha256"
[[ -s "$VDIR/manifest.sha256" ]] || die "manifest.sha256 missing or empty"
nman=$(grep -c . "$VDIR/manifest.sha256")
(cd "$VDIR" && sha256sum --strict -c manifest.sha256) > "$WORK/manifest.out" 2>&1 || { cat "$WORK/manifest.out"; die "sha256sum -c failed"; }
cat "$WORK/manifest.out"
nok=$(grep -c ': OK$' "$WORK/manifest.out")
expect_eq "manifest files OK" "$nok" "$nman"
expect_eq "manifest entries" "$nman" 8
count manifest_files_ok "$nok"
stage_ok "$nok/$nman files hash-identical"

# --------------------------------------------------------------------------------------------------
CURRENT_STAGE="S6_evidence"; STAGE_T0=$(date +%s)
echo; echo "=== STAGE S6_evidence: write $EVIDENCE"
stage_ok "evidence JSON"
write_evidence PASS
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["status"]=="PASS" and len(d["stages"])==7 and all(s["result"]=="PASS" for s in d["stages"]), d["stages"]' "$EVIDENCE" \
  || die "evidence JSON incomplete"
FINISHED=1
echo
echo "stages: $(cut -f1 "$STAGES" | tr '\n' ' ')"
echo "runtime: $(( $(date +%s) - T0 ))s"
echo "PASS"
