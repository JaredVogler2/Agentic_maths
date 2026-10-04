import json, subprocess, sys
sys.path.insert(0, '..'); import rt_check
meta = json.load(open('cases.json')); disc = '../../../verification/check_solution.py'
agree = n = 0
for k, m in meta.items():
    errs, info = rt_check.check(rt_check.load(m['instance']), rt_check.load(k + '.json'))
    r = subprocess.run([sys.executable, disc, m['instance'], k + '.json'], capture_output=True, text=True)
    dfeas = r.returncode == 0
    n += 1
    ok_rt = (not errs) == m['expected_feasible']; ok_d = dfeas == m['expected_feasible']
    print('%-45s expected=%s rt=%s(%s) disc=%s(%s) rt_cost=%.6f disc_out=%s' % (k, m['expected_feasible'], not errs, 'ok' if ok_rt else 'WRONG',
          dfeas, 'ok' if ok_d else 'WRONG', float(info['cost']), (r.stdout.strip().splitlines() or [''])[-1][:110]))
    agree += ok_rt and ok_d
print('CASES %d, both checkers correct on %d' % (n, agree))
