#!/usr/bin/env bash
# PS-L071 (F05: certified K4 Kuramoto instance, positive couplings, all 20 equilibria real; F08 integer family)
# clean-checkout publication gate.  One command, from any directory:
#   bash publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/verification/verify_publication.sh
# Prints PS_L071_PUBLICATION_VERIFY_PASS only at the very end, and only if every stage passed.
# Environment: PS_L071_EVIDENCE_DIR (default: verification/evidence), PS_L071_EXPECT_PYTHON (exact python version
# required, set by CI).  Pinned cross-check dependencies (mandatory; the gate fails if any is missing or differs):
SYMPY_PIN=1.13.3; FLINT_PIN=0.7.1; MPMATH_PIN=1.3.0; NUMPY_PIN=2.2.6
set -euo pipefail

VER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPP="$(dirname "$VER")"
ROOT="$(cd "$OPP/../../.." && pwd)"
cd "$ROOT"
OPP_REL="publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria"
test -d "$ROOT/$OPP_REL" || { echo "FAIL: repository layout not found at $ROOT/$OPP_REL"; exit 1; }
F05="$OPP_REL/findings/F05_twenty-real-positive-coupling/certificate_params.json"
F08="$OPP_REL/findings/F08_integer-family-twenty-real/family_N20.json"

EV="${PS_L071_EVIDENCE_DIR:-$VER/evidence}"
mkdir -p "$EV"
EV="$(cd "$EV" && pwd)"
rm -f "$EV"/*.json "$EV"/*.log "$EV/PASS.txt"   # stale evidence must never survive into this run
unset PYTHONOPTIMIZE                            # python -O would strip the asserts the checkers rely on
START=$(date +%s)
stage() { echo; echo "=== [$1] $2 ($(($(date +%s) - START))s elapsed)"; }
die() { echo "FAIL: $*"; exit 1; }
expect_json() {  # expect_json FILE KEY VALUE(JSON)
  python3 - "$1" "$2" "$3" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); want = json.loads(sys.argv[3]); cur = d
for k in sys.argv[2].split('.'):
    cur = cur[int(k)] if isinstance(cur, list) else cur[k]
if cur != want:
    raise SystemExit('FAIL: %s[%s] = %r, expected %r' % (sys.argv[1], sys.argv[2], cur, want))
print('  assert %s[%s] == %r: ok' % (sys.argv[1].split('/')[-1], sys.argv[2], want))
PY
}

echo "PS-L071 publication verification; repository: $ROOT; evidence: $EV"

stage S0_dependencies "python3, sha256sum; pinned sympy==$SYMPY_PIN python-flint==$FLINT_PIN mpmath==$MPMATH_PIN numpy==$NUMPY_PIN (all mandatory)"
command -v python3 >/dev/null || die "python3 missing"
command -v sha256sum >/dev/null || die "sha256sum missing"
python3 - "$EV" "${PS_L071_EXPECT_PYTHON:-}" "$SYMPY_PIN" "$FLINT_PIN" "$MPMATH_PIN" "$NUMPY_PIN" <<'PY'
import json, os, pathlib, platform, sys
ev, want, pins = sys.argv[1], sys.argv[2], dict(zip(['sympy', 'flint', 'mpmath', 'numpy'], sys.argv[3:7]))
if sys.version_info < (3, 8):
    raise SystemExit('FAIL: python >= 3.8 required')
if want and platform.python_version() != want:
    raise SystemExit('FAIL: python %s required, found %s' % (want, platform.python_version()))
if sys.flags.optimize:
    raise SystemExit('FAIL: python running with -O')
found = {}
for mod, pin in pins.items():
    try:
        m = __import__(mod)
    except ImportError:
        raise SystemExit('FAIL: %s not installed (pip install sympy==%s python-flint==%s mpmath==%s numpy==%s)'
                         % ((mod,) + tuple(pins.values())))
    found[mod] = m.__version__
    if m.__version__ != pin:
        raise SystemExit('FAIL: %s %s installed, pinned %s' % (mod, m.__version__, pin))
data = {'python': platform.python_version(), 'platform': platform.platform(), 'cpus': os.cpu_count(),
        'pinned_versions_found': found, 'minimal_checker_dependencies': 'python standard library only'}
pathlib.Path(ev, 'environment.json').write_text(json.dumps(data, indent=2) + '\n')
print(json.dumps(data))
PY

stage S1_manifest "frozen claim dependency: hashes, file count, filename <-> parameter consistency"
MAN="$VER/manifest.sha256"
test -s "$MAN" || die "manifest missing"
sha256sum --strict -c "$MAN"
NFILES=$(grep -c . "$MAN")
test "$NFILES" -eq 17 || die "manifest lists $NFILES files, expected 17"
python3 - "$ROOT/$F05" "$ROOT/$OPP_REL/findings/F05_twenty-real-positive-coupling/certificate.exact_count.out" \
          "$ROOT/$F08" "$ROOT/$OPP_REL/findings/F08_integer-family-twenty-real/family_N20.exact_count.out" "$MAN" "$EV/manifest.json" <<'PY'
import json, sys
from fractions import Fraction
def params(p):
    d = json.load(open(p)); return {k: Fraction(v) for k, v in d['b'].items()}, [Fraction(x) for x in d['P']]
for pj, out in [(sys.argv[1], sys.argv[2]), (sys.argv[3], sys.argv[4])]:
    b, P = params(pj)
    rows = [json.loads(l) for l in open(out) if l.startswith('{')]
    assert len(rows) == 2, out
    for r in rows:
        assert {k: Fraction(v) for k, v in r['b'].items()} == b and [Fraction(x) for x in r['P']] == P, \
            'recorded output %s was computed for different parameters than %s' % (out, pj)
        assert r['D'] == 20 and r['squarefree'] and r['n_real'] == 20, out
    print('  %s <-> %s: parameters identical, recorded D = 20, real = 20 (2 forms)' % (pj.split('/')[-1], out.split('/')[-1]))
b, P = params(sys.argv[1])
assert len(b) == 6 and all(v > 0 for v in b.values()) and len(P) == 3, 'F05 parameter file malformed'
rows = [l.split() for l in open(sys.argv[5]) if l.strip()]
json.dump({'manifest': 'verification/manifest.sha256', 'files': len(rows),
           'entries': [{'sha256': h, 'path': p} for h, p in rows]}, open(sys.argv[6], 'w'), indent=1)
PY
echo "manifest: $NFILES files, all hashes match"

stage S2_minimal_checker "reviewer-sized stdlib checker from the definition (SPEC.md): F05 and F08(N=20) must give D = 20, squarefree, 20 real"
python3 "$VER/minimal_checker.py" "$F05" "$F08" --expect-real 20 20 --json "$EV/minimal_checker.json" | tee "$EV/minimal_checker.log"
expect_json "$EV/minimal_checker.json" objects_checked 2
expect_json "$EV/minimal_checker.json" mismatches '[]'
for i in 0 1; do
  expect_json "$EV/minimal_checker.json" results.$i.D 20
  expect_json "$EV/minimal_checker.json" results.$i.squarefree true
  expect_json "$EV/minimal_checker.json" results.$i.back_substitution_ok true
  expect_json "$EV/minimal_checker.json" results.$i.n_real 20
  expect_json "$EV/minimal_checker.json" results.$i.real_isolating_intervals 20
done

stage S3_cross_implementation "AI-written algorithmic cross-checks: sympy/flint Groebner+Sturm (2 forms), Krawczyk in angles + arb"
python3 - "$EV/crosscheck.json" "$ROOT/$OPP_REL/verification" "$ROOT/$F05" "$ROOT/$F08" <<'PY'
import json, subprocess, sys
outp, ver, files = sys.argv[1], sys.argv[2], sys.argv[3:]
res = {'exact_count': [], 'krawczyk': [], 'problems': []}
for f in files:
    o = subprocess.run([sys.executable, ver + '/exact_count.py', '--json', f], capture_output=True, text=True, timeout=1200)
    rows = [json.loads(l) for l in o.stdout.splitlines() if l.startswith('{')]
    ok = o.returncode == 0 and len(rows) == 2 and all(r['D'] == 20 and r['squarefree'] and r['n_real'] == 20 for r in rows) \
        and 'agree: True' in o.stdout
    res['exact_count'].append({'params': f.split('/')[-1], 'forms': len(rows), 'n_real': [r['n_real'] for r in rows], 'ok': ok})
    if not ok: res['problems'].append('exact_count ' + f + ': ' + o.stdout[-500:] + o.stderr[-500:])
    o = subprocess.run([sys.executable, ver + '/krawczyk_angles.py', f], capture_output=True, text=True, timeout=1200)
    rows = [json.loads(l) for l in o.stdout.splitlines() if l.startswith('{')]
    kr = next((r for r in rows if 'krawczyk_certified' in r), {})
    ar = next((r for r in rows if 'arb_certified_nonreal' in r), {})
    ok = (o.returncode == 0 and kr.get('krawczyk_certified') == 20 and kr.get('boxes_disjoint') is True
          and ar.get('D') == 20 and ar.get('arb_certified_nonreal') == 0 and ar.get('sturm_real') == 20)
    res['krawczyk'].append({'params': f.split('/')[-1], 'krawczyk_certified_boxes': kr.get('krawczyk_certified'),
                            'arb_certified_nonreal': ar.get('arb_certified_nonreal'), 'ok': ok})
    if not ok: res['problems'].append('krawczyk ' + f + ': ' + o.stdout[-500:] + o.stderr[-500:])
    print(json.dumps(res['exact_count'][-1])); print(json.dumps(res['krawczyk'][-1]))
res['objects_checked'] = len(res['exact_count']) + len(res['krawczyk'])
json.dump(res, open(outp, 'w'), indent=1)
print('cross-implementation objects checked: %d; problems: %d' % (res['objects_checked'], len(res['problems'])))
if res['problems']:
    raise SystemExit('FAIL: ' + '\n'.join(res['problems']))
PY
expect_json "$EV/crosscheck.json" objects_checked 4

stage S4_negative_controls "known 16/18/16/14-real instances reported as such; b12 mutation not 20; tampered GB / RUR rejected"
python3 "$VER/negative_controls.py" --stage controls --json "$EV/negative_controls.json" | tee "$EV/negative_controls.log"
expect_json "$EV/negative_controls.json" unexpected '[]'
expect_json "$EV/negative_controls.json" objects_checked 7

stage S5_assumption_audit "gauge / dropped 4th equation identity, coupling positivity, F08 file == formula"
python3 "$VER/negative_controls.py" --stage audit --json "$EV/audit.json"
expect_json "$EV/audit.json" unexpected '[]'
expect_json "$EV/audit.json" objects_checked 4

stage S6_stress_family "F08 formula rebuilt from the definition beyond the frozen file: N = 17 (18 real), N = 18 and 30 (20 real)"
python3 "$VER/negative_controls.py" --stage family --json "$EV/family.json" | tee "$EV/family.log"
expect_json "$EV/family.json" unexpected '[]'
expect_json "$EV/family.json" objects_checked 3

stage S7_evidence "evidence JSON"
python3 - "$EV" "$ROOT" "$START" <<'PY'
import json, os, subprocess, sys, time
ev, root, start = sys.argv[1], sys.argv[2], int(sys.argv[3])
load = lambda n: json.load(open(os.path.join(ev, n)))
try:
    head = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
except OSError:
    head = ''
mcj, cc, nc, au, fa = load('minimal_checker.json'), load('crosscheck.json'), load('negative_controls.json'), load('audit.json'), load('family.json')
out = {
    'claim': 'F05: for the rational parameters in findings/F05_twenty-real-positive-coupling/certificate_params.json (all b_ik > 0) '
             'the K4 equilibrium system has exactly 20 complex solutions, all simple and all real; F08: same for b = N^3 + N*beta, '
             'P = (6,9,-27) at N = 20 (frozen), 18, 30 (rebuilt)',
    'git_head': head, 'environment': load('environment.json'), 'manifest_files': load('manifest.json')['files'],
    'minimal_checker': [{k: r[k] for k in ('params', 'D', 'squarefree', 'back_substitution_ok', 'n_real', 'spairs_audited', 'seconds')} for r in mcj['results']],
    'cross_implementation': {'exact_count': cc['exact_count'], 'krawczyk': cc['krawczyk']},
    'negative_controls': {'count_controls': [(c['name'], c['n_real']) for c in nc['count_controls']],
                          'mutations': nc['mutations'], 'tamper': [(t['mode'], t['rejected']) for t in nc['tamper']]},
    'audit': au['checks'], 'family': fa['members'],
    'caveat': 'all checkers are AI-written algorithmic cross-checks (same model family as the discovery); not independent human verification',
    'total_seconds': int(time.time()) - start, 'result': 'PASS',
}
json.dump(out, open(os.path.join(ev, 'evidence.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('manifest_files', 'minimal_checker', 'total_seconds')}))
PY

stage S8_verdict "all stages passed"
printf '%s\n' PS_L071_PUBLICATION_VERIFY_PASS > "$EV/PASS.txt"
echo "total runtime: $(($(date +%s) - START))s"
echo PS_L071_PUBLICATION_VERIFY_PASS
