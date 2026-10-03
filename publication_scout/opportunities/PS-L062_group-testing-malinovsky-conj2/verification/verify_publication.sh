#!/usr/bin/env bash
# PS-L062 (F01: exact N = 7 counterexample to Malinovsky 2020 Conjecture 2; F05: the two-valued family theorem)
# clean-checkout publication gate. One command, from any directory:
#   bash publication_scout/opportunities/PS-L062_group-testing-malinovsky-conj2/verification/verify_publication.sh
# Prints PS_L062_PUBLICATION_VERIFY_PASS only at the very end, and only if every stage passed.
# Environment: PS_L062_EVIDENCE_DIR (default: verification/evidence), PS_L062_EXPECT_PYTHON (exact python version
# required, set by CI), PS_L062_EXPECT_SYMPY (exact SymPy version required; default 1.14.0; never optional),
# PS_L062_EXPECT_MPMATH (default 1.3.0).
set -euo pipefail

VER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPP="$(dirname "$VER")"
ROOT="$(cd "$OPP/../../.." && pwd)"
cd "$ROOT"
OPP_REL="publication_scout/opportunities/PS-L062_group-testing-malinovsky-conj2"
test -d "$ROOT/$OPP_REL" || { echo "FAIL: repository layout not found at $ROOT/$OPP_REL"; exit 1; }

EV="${PS_L062_EVIDENCE_DIR:-$VER/evidence}"
mkdir -p "$EV"
EV="$(cd "$EV" && pwd)"
rm -f "$EV"/*.json "$EV"/*.log "$EV/PASS.txt"     # stale evidence from an earlier run must never survive
unset PYTHONOPTIMIZE                              # python -O would strip the asserts the checkers rely on
export PYTHONDONTWRITEBYTECODE=1                  # the gate must not write into the checkout
export PYTHONHASHSEED=0
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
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
# same_log COMMITTED NEW MODE : the fresh output must reproduce the committed log. Lines reporting wall-clock time
# ("runtime ...", "time ...") are ignored. MODE=exact: identical; MODE=suffix: the committed log is the tail of the
# fresh output (region_proof.out was saved without the two expression lines printed by symbolic_gap.py).
same_log() {
  python3 - "$1" "$2" "$3" <<'PY'
import re, sys
def norm(path):
    return [l.rstrip() for l in open(path) if l.strip() and not re.match(r'^(runtime|time) [0-9.]+ ?s?$', l.strip())]
old, new, mode = norm(sys.argv[1]), norm(sys.argv[2]), sys.argv[3]
ok = old == new if mode == 'exact' else (len(old) > 0 and new[-len(old):] == old)
if not ok:
    import difflib
    sys.stdout.writelines(l + '\n' for l in difflib.unified_diff(old, new, 'committed', 'fresh', lineterm=''))
    raise SystemExit('FAIL: fresh output of %s does not reproduce %s (%s)' % (sys.argv[2], sys.argv[1], mode))
print('  fresh output reproduces %s (%d lines, %s)' % (sys.argv[1].split('/')[-1], len(old), mode))
PY
}
# run_log NAME DIR CMD... : run CMD in DIR, tee to $EV/NAME.log, fail on non-zero exit
run_log() {
  local name="$1" dir="$2"; shift 2
  local rc=0
  ( cd "$dir" && "$@" ) > "$EV/$name.log" 2>&1 || rc=$?
  cat "$EV/$name.log"
  test "$rc" -eq 0 || { echo "FAIL: $name exited with status $rc"; exit 1; }
}

echo "PS-L062 publication verification; repository: $ROOT; evidence: $EV"

stage 0/9 "Dependency and version check (python3, sha256sum, SymPy, mpmath; all mandatory)"
command -v python3 >/dev/null || { echo "FAIL: python3 missing"; exit 1; }
command -v sha256sum >/dev/null || { echo "FAIL: sha256sum missing"; exit 1; }
python3 - "$EV" "${PS_L062_EXPECT_PYTHON:-}" "${PS_L062_EXPECT_SYMPY:-1.14.0}" "${PS_L062_EXPECT_MPMATH:-1.3.0}" <<'PY'
import json, os, pathlib, platform, sys
want_py, want_sympy, want_mpmath = sys.argv[2], sys.argv[3], sys.argv[4]
if sys.version_info < (3, 8):
    raise SystemExit('FAIL: python >= 3.8 required, found %s' % platform.python_version())
if want_py and platform.python_version() != want_py:
    raise SystemExit('FAIL: python %s required (PS_L062_EXPECT_PYTHON), found %s' % (want_py, platform.python_version()))
if sys.flags.optimize:
    raise SystemExit('FAIL: python running with -O')
try:
    import sympy, mpmath
except ImportError as e:
    raise SystemExit('FAIL: SymPy/mpmath missing (needed by the F05 interval proof and the SymPy re-derivation): %s' % e)
if sympy.__version__ != want_sympy:
    raise SystemExit('FAIL: sympy %s required, found %s' % (want_sympy, sympy.__version__))
if mpmath.__version__ != want_mpmath:
    raise SystemExit('FAIL: mpmath %s required, found %s' % (want_mpmath, mpmath.__version__))
data = {'python': platform.python_version(), 'implementation': platform.python_implementation(),
        'platform': platform.platform(), 'cpus': os.cpu_count(), 'required_python': want_py or '>=3.8',
        'sympy': sympy.__version__, 'mpmath': mpmath.__version__,
        'third_party_python_packages': 'sympy and mpmath (F05 stage 5 only); every other stage: standard library only'}
pathlib.Path(sys.argv[1], 'environment.json').write_text(json.dumps(data, indent=2) + '\n')
print(json.dumps(data))
PY

stage 1/9 "Manifest check (exact claim artifacts, hashes, count, list equality)"
MAN="$VER/manifest.sha256"
test -s "$MAN" || { echo "FAIL: manifest missing"; exit 1; }
sha256sum --strict -c "$MAN"
EXPECTED_FILES="
$OPP_REL/verification/SPEC.md
$OPP_REL/verification/check_definition.py
$OPP_REL/verification/cert_N7_A.json
$OPP_REL/verification/cert_N6_control.json
$OPP_REL/verification/verify_counterexample.py
$OPP_REL/verification/verify_cert_N7_A.out
$OPP_REL/verification/opt_multiset.py
$OPP_REL/verification/negative_controls.py
$OPP_REL/verification/negative_controls.out
$OPP_REL/work/nested_dp.py
$OPP_REL/work/extract_tree.py
$OPP_REL/red_team/redteam_minN_2026-10-03/symbolic_gap.py
$OPP_REL/red_team/redteam_minN_2026-10-03/region_proof.py
$OPP_REL/red_team/redteam_minN_2026-10-03/out/region_proof.out
$OPP_REL/verification/f05_bernstein_2026-10-03/f05_bernstein.py
$OPP_REL/verification/f05_bernstein_2026-10-03/f05_bernstein.out
$OPP_REL/verification/f05_sympy_2026-10-03/f05_sympy_check.py
$OPP_REL/verification/f05_sympy_2026-10-03/f05_sympy_check.out
$OPP_REL/red_team/F05_second_cert_redteam_2026-10-03/redteam_f05.py
$OPP_REL/red_team/F05_second_cert_redteam_2026-10-03/redteam_f05.out
"
NFILES=$(grep -c . "$MAN")
test "$NFILES" -eq 20 || { echo "FAIL: manifest lists $NFILES files, expected 20"; exit 1; }
diff <(awk '{print $2}' "$MAN" | sort) <(echo "$EXPECTED_FILES" | grep . | sort) \
  || { echo "FAIL: manifest file list differs from the claim's artifact list"; exit 1; }
echo "manifest: $NFILES files, all hashes match, list equals the claim's artifact list"
python3 - "$MAN" "$EV/manifest.json" <<'PY'
import json, sys
rows = [l.split() for l in open(sys.argv[1]) if l.strip()]
json.dump({'manifest': 'verification/manifest.sha256', 'files': len(rows),
           'entries': [{'sha256': h, 'path': p} for h, p in rows]}, open(sys.argv[2], 'w'), indent=1)
PY

stage 2/9 "F01 definition-level check (nested legality of the tree on 128 vectors; GPTA over all 5040 orders)"
python3 "$VER/check_definition.py" --cert "$VER/cert_N7_A.json" --json "$EV/definition.json"
expect_json "$EV/definition.json" result '"PASS"'
expect_json "$EV/definition.json" tree_vectors_checked 128
expect_json "$EV/definition.json" tree_leaves 128
expect_json "$EV/definition.json" gpta_orders_checked 5040
expect_json "$EV/definition.json" gpta_orders_checked_tie1 5040
expect_json "$EV/definition.json" value_orders 35
expect_json "$EV/definition.json" gpta_simulation_order_vector_pairs 4480
expect_json "$EV/definition.json" p_in_closed_range 7
expect_json "$EV/definition.json" E_tree '"33126821/5120000"'
expect_json "$EV/definition.json" GPTA_star '"33135893/5120000"'
expect_json "$EV/definition.json" gap '"567/320000"'

stage 3/9 "F01 cross-checks (implementation B simulator; implementation C multiset DP for the nested optimum)"
run_log verify_counterexample "$VER" python3 verify_counterexample.py cert_N7_A.json
grep -qx "VIOLATION CONFIRMED" "$EV/verify_counterexample.log" || { echo "FAIL: no VIOLATION CONFIRMED"; exit 1; }
grep -q "^checked 128 defect vectors for the tree; 5040 GPTA orders x 128 vectors$" "$EV/verify_counterexample.log" \
  || { echo "FAIL: verify_counterexample.py did not report 128 vectors / 5040 orders"; exit 1; }
same_log "$VER/verify_cert_N7_A.out" "$EV/verify_counterexample.log" exact
run_log opt_multiset "$VER" python3 opt_multiset.py 3/10 3/10 3/10 3/10 3/8 3/8 3/8
grep -q "^33126821/5120000 " "$EV/opt_multiset.log" \
  || { echo "FAIL: multiset DP optimum is not 33126821/5120000"; exit 1; }
echo "  OPT_nested (multiset DP, 1 instance) = E[tree] = 33126821/5120000 < GPTA* = 33135893/5120000"
python3 - "$EV/crosscheck.json" <<'PY'
import json, sys
json.dump({'verify_counterexample': {'tree_vectors': 128, 'gpta_orders': 5040, 'reproduces_committed_log': True},
           'opt_multiset': {'instances': 1, 'OPT_nested': '33126821/5120000'}}, open(sys.argv[1], 'w'), indent=1)
PY

stage 4/9 "Negative controls (mutated certificates, out-of-range points, wrong GPTA readings, N=6 control)"
python3 "$VER/check_definition.py" --cert "$VER/cert_N7_A.json" --negative-controls \
  --n6-control "$VER/cert_N6_control.json" --json "$EV/negative_controls.json"
expect_json "$EV/negative_controls.json" negative_controls_checked 14
expect_json "$EV/negative_controls.json" negative_controls_rejected 14
expect_json "$EV/negative_controls.json" positive_controls_accepted 1
# legacy controls (they write files into their working directory, so they run in a scratch copy)
mkdir -p "$WORK/opp"
cp -r "$OPP/verification" "$OPP/work" "$WORK/opp/"
rm -f "$WORK/opp/verification/cert_mut.json"
run_log negative_controls_legacy "$WORK/opp/verification" python3 negative_controls.py
grep -q "^negative controls / baselines passed: 44/44$" "$EV/negative_controls_legacy.log" \
  || { echo "FAIL: legacy negative controls did not pass 44/44"; exit 1; }
same_log "$VER/negative_controls.out" "$EV/negative_controls_legacy.log" exact
cmp "$VER/cert_N6_control.json" "$WORK/opp/verification/cert_N6_control.json" \
  || { echo "FAIL: regenerated N=6 control certificate differs from the committed one"; exit 1; }
echo "  regenerated cert_N6_control.json is byte-identical to the committed file"

stage 5/9 "F05 certificate 1: exact rational interval subdivision (region_proof.py; SymPy)"
run_log region_proof "$OPP/red_team/redteam_minN_2026-10-03" python3 region_proof.py
grep -q "^checked 35 orders: 33 strictly above R\*, 2 identical to R\*" "$EV/region_proof.log" \
  || { echo "FAIL: region_proof.py did not certify 33 + 2 orders"; exit 1; }
test "$(grep -c ': R_o - a^2 b(1-a) > 0 on the box: True' "$EV/region_proof.log")" -eq 33 \
  || { echo "FAIL: region_proof.py did not report 33 certified orders"; exit 1; }
same_log "$OPP/red_team/redteam_minN_2026-10-03/out/region_proof.out" "$EV/region_proof.log" suffix

stage 6/9 "F05 certificate 2: Bernstein-basis positivity (stdlib) and the SymPy re-derivation"
run_log f05_bernstein "$VER/f05_bernstein_2026-10-03" python3 f05_bernstein.py
grep -qx "ALL CHECKS PASSED" "$EV/f05_bernstein.log" || { echo "FAIL: f05_bernstein.py"; exit 1; }
grep -q "^Bernstein-certified Q_o > 0 on the whole box \[LO,HI\]^2: 33/33; failures: \[\]" "$EV/f05_bernstein.log" \
  || { echo "FAIL: Bernstein certificate did not cover 33/33 orders"; exit 1; }
grep -q "^negative controls: 10/10 rejected$" "$EV/f05_bernstein.log" || { echo "FAIL: Bernstein negative controls"; exit 1; }
same_log "$VER/f05_bernstein_2026-10-03/f05_bernstein.out" "$EV/f05_bernstein.log" exact
run_log f05_sympy_check "$VER/f05_sympy_2026-10-03" python3 f05_sympy_check.py
grep -qx "ALL CHECKS PASSED" "$EV/f05_sympy_check.log" || { echo "FAIL: f05_sympy_check.py"; exit 1; }
grep -q "^grid points checked (all orders): 64050$" "$EV/f05_sympy_check.log" || { echo "FAIL: SymPy grid count"; exit 1; }
same_log "$VER/f05_sympy_2026-10-03/f05_sympy_check.out" "$EV/f05_sympy_check.log" exact

stage 7/9 "F05 red-team re-check (independent GPTA simulation, blossom Bernstein, 2000 exact spot points; ~3 min)"
run_log redteam_f05 "$OPP/red_team/F05_second_cert_redteam_2026-10-03" python3 redteam_f05.py
grep -qx "ALL CHECKS PASSED" "$EV/redteam_f05.log" || { echo "FAIL: redteam_f05.py"; exit 1; }
grep -q "70000 (point,order) evaluations by direct pattern sums: failures 0" "$EV/redteam_f05.log" \
  || { echo "FAIL: red-team spot checks"; exit 1; }
same_log "$OPP/red_team/F05_second_cert_redteam_2026-10-03/redteam_f05.out" "$EV/redteam_f05.log" exact
# nothing in the checkout may have changed during the run
sha256sum --strict --quiet -c "$MAN" || { echo "FAIL: a manifest file changed during the run"; exit 1; }
echo "  manifest re-checked after all stages: unchanged"

stage 8/9 "Evidence JSON"
python3 - "$EV" "$ROOT" "$START" <<'PY'
import json, os, subprocess, sys, time
ev, root, start = sys.argv[1], sys.argv[2], int(sys.argv[3])
load = lambda name: json.load(open(os.path.join(ev, name)))
try:
    head = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
except OSError:
    head = ''
d, nc = load('definition.json'), load('negative_controls.json')
out = {
    'claims': {
        'F01': 'N=7, p=(3/10 x4, 3/8 x3): a legal nested procedure (cert_N7_A.json) has E = 33126821/5120000 < '
               'min over all 5040 initial orders of E[GPTA] = 33135893/5120000 (Malinovsky 2020 Def. 1, fixed order, '
               'returned unit to the front); gap 567/320000; Conjecture 2 fails under the literal reading',
        'F05': 'N=7, p=(a,a,a,a,b,b,b), 1-1/sqrt2 <= a < b <= (3-sqrt5)/2: GPTA* - OPT_nested >= a^2 b(1-a)(b-a) > 0',
    },
    'git_head': head, 'environment': load('environment.json'), 'manifest_files': load('manifest.json')['files'],
    'F01_definition': {k: d[k] for k in ('tree_vectors_checked', 'tree_leaves', 'gpta_orders_checked',
                                         'gpta_orders_checked_tie1', 'value_orders', 'gpta_simulation_order_vector_pairs',
                                         'gpta_min_orders', 'E_tree', 'GPTA_star', 'gap')},
    'F01_crosscheck': load('crosscheck.json'),
    'negative_controls': {'checked': nc['negative_controls_checked'], 'rejected': nc['negative_controls_rejected'],
                          'positive_accepted': nc['positive_controls_accepted'], 'legacy_controls_passed': '44/44'},
    'F05': {'interval_subdivision_orders_certified': 33, 'identity_orders': 2,
            'bernstein_orders_certified': 33, 'bernstein_negative_controls': '10/10',
            'sympy_grid_point_checks': 64050, 'redteam_spot_evaluations': 70000},
    'logs': sorted(f for f in os.listdir(ev) if f.endswith('.log')),
    'caveat': 'all checkers are AI-written (one model family) and share the literal fixed-order reading of '
              'Malinovsky 2020 Def. 1 (returned unit to the front); correlated evidence, not human verification',
    'total_seconds': int(time.time()) - start,
    'result': 'PASS',
}
json.dump(out, open(os.path.join(ev, 'evidence.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('F01_definition', 'negative_controls', 'F05', 'total_seconds')}))
PY

stage 9/9 "Verdict"
printf '%s\n' PS_L062_PUBLICATION_VERIFY_PASS > "$EV/PASS.txt"
echo "total runtime: $(($(date +%s) - START))s"
echo PS_L062_PUBLICATION_VERIFY_PASS
