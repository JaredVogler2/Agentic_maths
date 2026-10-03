#!/usr/bin/env bash
# PS-L055 (Theorem M: IRDCS of [1,45t] with minimum modulus (23t+1)/2) clean-checkout publication gate.
# One command, from any directory:
#   bash publication_scout/opportunities/PS-L055_irdcs-large-min-modulus/verification/verify_publication.sh
# Prints PS_L055_PUBLICATION_VERIFY_PASS only at the very end, and only if every stage passed.
# Environment: PS_L055_EVIDENCE_DIR (default: verification/evidence), PS_L055_EXPECT_PYTHON (exact python
# version required, set by CI), PS_L055_JOBS (worker processes for the base range; default min(2, nproc)).
set -euo pipefail

VER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPP="$(dirname "$VER")"
ROOT="$(cd "$OPP/../../.." && pwd)"
cd "$ROOT"
OPP_REL="publication_scout/opportunities/PS-L055_irdcs-large-min-modulus"
test -d "$ROOT/$OPP_REL" || { echo "FAIL: repository layout not found at $ROOT/$OPP_REL"; exit 1; }

EV="${PS_L055_EVIDENCE_DIR:-$VER/evidence}"
mkdir -p "$EV"
EV="$(cd "$EV" && pwd)"
# Stale evidence from an earlier run must never survive into this one.
rm -f "$EV"/*.json "$EV/PASS.txt" "$EV/irdcs_check"
# python -O would strip the asserts used by the reconstruction cross-check; no override may weaken the gate.
unset PYTHONOPTIMIZE
START=$(date +%s)
stage() { echo; echo "=== [$1] $2 ($(($(date +%s) - START))s elapsed)"; }
# expect_json FILE KEY VALUE : fail unless json[KEY] == VALUE (VALUE parsed as JSON)
expect_json() {
  python3 - "$1" "$2" "$3" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); key = sys.argv[2]; want = json.loads(sys.argv[3])
cur = d
for k in key.split('.'):
    cur = cur[k]
if cur != want:
    raise SystemExit('FAIL: %s[%s] = %r, expected %r' % (sys.argv[1], key, cur, want))
print('  assert %s[%s] == %r: ok' % (sys.argv[1].split('/')[-1], key, want))
PY
}
admissible_list() { python3 -c "import sys; a,b=map(int,sys.argv[1:3]); print(*[t for t in range(a,b+1) if t>=5 and t%2 and t%3])" "$1" "$2"; }
admissible_count() { python3 -c "import sys; a,b=map(int,sys.argv[1:3]); print(sum(1 for t in range(a,b+1) if t>=5 and t%2 and t%3))" "$1" "$2"; }

BASE_MAX=4000
STRESS_T="10007 20011 50003 100001 100003"
RECON_MAX=2000

echo "PS-L055 publication verification; repository: $ROOT; evidence: $EV"

stage 0/9 "Dependency and version check (python3, gcc, sha256sum; all mandatory)"
command -v python3 >/dev/null || { echo "FAIL: python3 missing"; exit 1; }
command -v gcc >/dev/null || { echo "FAIL: gcc missing (needed for the C cross-check)"; exit 1; }
command -v sha256sum >/dev/null || { echo "FAIL: sha256sum missing"; exit 1; }
python3 - "$EV" "${PS_L055_EXPECT_PYTHON:-}" <<'PY'
import json, os, pathlib, platform, sys
want = sys.argv[2]
if sys.version_info < (3, 8):
    raise SystemExit('FAIL: python >= 3.8 required, found %s' % platform.python_version())
if want and platform.python_version() != want:
    raise SystemExit('FAIL: python %s required (PS_L055_EXPECT_PYTHON), found %s' % (want, platform.python_version()))
if sys.flags.optimize:
    raise SystemExit('FAIL: python running with -O')
data = {'python': platform.python_version(), 'implementation': platform.python_implementation(),
        'platform': platform.platform(), 'cpus': os.cpu_count(), 'required_python': want or '>=3.8',
        'third_party_python_packages': 'none (standard library only)'}
pathlib.Path(sys.argv[1], 'environment.json').write_text(json.dumps(data, indent=2) + '\n')
print(json.dumps(data))
PY
gcc --version | head -1
NPROC=$(python3 -c "import os; print(os.cpu_count() or 1)")
JOBS="${PS_L055_JOBS:-$(( NPROC < 2 ? NPROC : 2 ))}"
echo "worker processes for the base range: $JOBS"

stage 1/9 "Manifest check (exact claim dependency, hashes, counts, filename <-> parameter consistency)"
MAN="$VER/manifest.sha256"
test -s "$MAN" || { echo "FAIL: manifest missing"; exit 1; }
sha256sum --strict -c "$MAN"
NFILES=$(grep -c . "$MAN")
test "$NFILES" -eq 18 || { echo "FAIL: manifest lists $NFILES files, expected 18"; exit 1; }
CERT_DIR=results/P05/mps1_construction/certs_explicit
diff <(grep -o "$CERT_DIR/irdcs_n[0-9]*_t[0-9]*\.json" "$MAN" | sort) \
     <(ls "$CERT_DIR"/irdcs_n*_t*.json | sort) \
  || { echo "FAIL: certificate files on disk differ from the manifest"; exit 1; }
CERTS=$(grep -o "$CERT_DIR/irdcs_n[0-9]*_t[0-9]*\.json" "$MAN" | sort)
echo "manifest: $NFILES files, all hashes match; $(echo "$CERTS" | wc -l) committed certificates, set matches disk"
python3 - "$MAN" "$EV/manifest.json" <<'PY'
import json, sys
rows = [l.split() for l in open(sys.argv[1]) if l.strip()]
json.dump({'manifest': 'verification/manifest.sha256', 'files': len(rows),
           'entries': [{'sha256': h, 'path': p} for h, p in rows]}, open(sys.argv[2], 'w'), indent=1)
PY

stage 2/9 "Definition-level check over the base range (every admissible t, 5 <= t <= $BASE_MAX)"
N_BASE=$(admissible_count 5 "$BASE_MAX")
python3 "$VER/check_definition.py" --range 5 "$BASE_MAX" --jobs "$JOBS" --json "$EV/definition_base.json"
expect_json "$EV/definition_base.json" objects_checked "$N_BASE"
expect_json "$EV/definition_base.json" objects_failed 0

stage 3/9 "Committed certificates checked as data (D1-D4, C0-C4, equality with the object built from the statement)"
# shellcheck disable=SC2086
python3 "$VER/check_definition.py" --certs $CERTS --json "$EV/definition_certs.json"
expect_json "$EV/definition_certs.json" objects_checked 9
expect_json "$EV/definition_certs.json" objects_failed 0

stage 4/9 "Cross-implementation checks (C checker; original generator; independent reconstruction)"
gcc -O2 -std=c11 -w -o "$EV/irdcs_check" "$OPP_REL/red_team/replication_2026-10-03/irdcs_check.c"
TC="$(admissible_list 5 301) 10007 100003"
TG="$(admissible_list 5 301) 1001 2003"
N_TC=$(echo $TC | wc -w); N_TG=$(echo $TG | wc -w)
# shellcheck disable=SC2086
python3 "$VER/crosscheck.py" --c "$EV/irdcs_check" --tc $TC \
  --generator results/P05/mps1_construction/explicit_k45.py --tg $TG --json "$EV/crosscheck.json"
expect_json "$EV/crosscheck.json" c_checker.objects_pass "$N_TC"
expect_json "$EV/crosscheck.json" c_checker.negative_controls 24
expect_json "$EV/crosscheck.json" generator.certificates_checked "$N_TG"
expect_json "$EV/crosscheck.json" problems '[]'
N_RECON=$(admissible_count 5 "$RECON_MAX")
RECON_OUT=$(python3 "$VER/reconstruct_2026-10-03/reconstruct_check.py" "$RECON_MAX" 2>&1) \
  || { echo "$RECON_OUT"; echo "FAIL: reconstruction cross-check exited non-zero"; exit 1; }
echo "$RECON_OUT"
echo "$RECON_OUT" | grep -q "^checked $N_RECON admissible t values .*all PASS" \
  || { echo "FAIL: reconstruction did not report $N_RECON passing t values"; exit 1; }
python3 - "$EV/reconstruction.json" "$N_RECON" "$RECON_MAX" "$RECON_OUT" <<'PY'
import json, sys
json.dump({'reconstruct_check': 'verification/reconstruct_2026-10-03/reconstruct_check.py',
           'objects_checked': int(sys.argv[2]), 't_max': int(sys.argv[3]), 'output': sys.argv[4]},
          open(sys.argv[1], 'w'), indent=1)
PY

stage 5/9 "Negative controls (mutated objects must be rejected for the expected clause)"
python3 "$VER/negative_controls_gate.py" --json "$EV/negative_controls.json"
expect_json "$EV/negative_controls.json" unexpected '[]'
python3 - "$EV/negative_controls.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
if not (d['expected_reject'] >= 500 and d['expected_accept'] >= 7):
    raise SystemExit('FAIL: too few controls: %r' % d)
need = {'D1', 'D2', 'D3', 'D4', 'C0', 'C1', 'C2', 'C3', 'C5', 'C6'}
if not set(d['reason_codes_seen']) >= need:
    raise SystemExit('FAIL: clauses never exercised by a negative control: %s' % sorted(need - set(d['reason_codes_seen'])))
print('  %d mutated objects rejected, %d positive controls accepted, clauses exercised: %s'
      % (d['expected_reject'], d['expected_accept'], d['reason_codes_seen']))
PY

stage 6/9 "Threshold, boundary and hidden-assumption audit"
python3 "$VER/audit_thresholds.py" --json "$EV/audit_thresholds.json"
expect_json "$EV/audit_thresholds.json" failures '[]'
expect_json "$EV/audit_thresholds.json" A_plan.inequalities 51
expect_json "$EV/audit_thresholds.json" C_lemma5_t_checked 100

stage 7/9 "Stress tests beyond the base range (t = $STRESS_T)"
# shellcheck disable=SC2086
python3 "$VER/check_definition.py" --t $STRESS_T --json "$EV/definition_stress.json"
expect_json "$EV/definition_stress.json" objects_checked 5
expect_json "$EV/definition_stress.json" objects_failed 0

stage 8/9 "Evidence JSON"
python3 - "$EV" "$ROOT" "$START" <<'PY'
import json, os, subprocess, sys, time
ev, root, start = sys.argv[1], sys.argv[2], int(sys.argv[3])
def load(name):
    return json.load(open(os.path.join(ev, name)))
try:
    head = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
except OSError:
    head = ''
base, certs, stress = load('definition_base.json'), load('definition_certs.json'), load('definition_stress.json')
cc, nc, au, rc = load('crosscheck.json'), load('negative_controls.json'), load('audit_thresholds.json'), load('reconstruction.json')
out = {
    'claim': 'Theorem M (research/P05_MPS1_CONSTRUCTION_2026-10-02.md): for t >= 5, gcd(t,6)=1, an IRDCS of [1,45t] '
             'with classes of size 2 or 3 and moduli exactly [12t-h, 31t+h], h=(t-1)/2; minimum modulus (23t+1)/2',
    'git_head': head, 'environment': load('environment.json'), 'manifest_files': load('manifest.json')['files'],
    'definition_base': {k: base[k] for k in ('objects_checked', 'objects_failed', 'classes_checked', 'points_checked', 'seconds')},
    'base_t_range': [min(base['t_values']), max(base['t_values'])],
    'committed_certificates': {k: certs[k] for k in ('objects_checked', 'objects_failed')},
    'stress': {'t_values': stress['t_values'], 'objects_checked': stress['objects_checked'], 'points_checked': stress['points_checked']},
    'crosscheck_c': {'objects_pass': cc['c_checker']['objects_pass'], 'negative_controls_failed_as_required': cc['c_checker']['negative_controls']},
    'crosscheck_generator': {'certificates_checked': cc['generator']['certificates_checked']},
    'reconstruction': {'objects_checked': rc['objects_checked'], 't_max': rc['t_max']},
    'negative_controls': {'mutated_rejected': nc['expected_reject'], 'positive_accepted': nc['expected_accept'], 'clauses': nc['reason_codes_seen']},
    'audit': {'plan_inequalities': au['A_plan']['inequalities'], 'tight': au['A_plan']['tight'], 'lemma_blocks_checked': au['B_lemmas']['checked'],
              'lemma5_t_checked': au['C_lemma5_t_checked'], 'inadmissible_rejected': au['D_boundary']['inadmissible_rejected'],
              't1_informational': au['D_boundary']['t1_informational']},
    'caveat': 'all checkers are AI-written algorithmic cross-checks (same model family as the construction); not independent human verification',
    'total_seconds': int(time.time()) - start,
    'result': 'PASS',
}
json.dump(out, open(os.path.join(ev, 'evidence.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('definition_base', 'stress', 'crosscheck_c', 'negative_controls', 'total_seconds')}))
PY

stage 9/9 "Verdict"
printf '%s\n' PS_L055_PUBLICATION_VERIFY_PASS > "$EV/PASS.txt"
echo "total runtime: $(($(date +%s) - START))s"
echo PS_L055_PUBLICATION_VERIFY_PASS
