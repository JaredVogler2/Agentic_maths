#!/usr/bin/env python3
"""P4-tolerance audit (2026-10-03).

Rule P4 in kstage.c records only the smallest final boundary r_K whose FLOAT alpha is
<= alpha + 1e-9.  If that r_K had exact alpha in (alpha, alpha + 1e-9], the design with
r_K + 1 (same EN, possibly exactly feasible) would never be recorded, and the exact
decision in certify.py could miss it.  kstage_p4.c closes the gap (it also records
r_K + 1, r_K + 2, ... while the float alpha stays within 1e-10 of the level) and
counts such events (near=).  This script re-runs the SAME searches as the recorded
results with kstage_p4 and asserts the same status, exact EN, N and design set.

usage: audit_p4.py results_file(jsonl) budget_seconds [max_secs_per_row]
Rows are processed cheapest-first (by recorded secs) until the budget is used;
output appended to audit_p4.jsonl.
"""
import json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import certify
certify.EXE = os.path.join(here, 'kstage_p4')
NEAR = [0]
_run = certify.run
def run(*a, **k):
    meta, cands = _run(*a, **k)
    NEAR[0] += int(meta.get('near', 0))
    return meta, cands
certify.run = run

fn, budget = sys.argv[1], float(sys.argv[2])
maxrow = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
rows = [json.loads(l) for l in open(os.path.join(here, fn))]
pub = {}
if os.path.exists(os.path.join(here, '../A2_published_check/published_checked.json')):
    for d in json.load(open(os.path.join(here, '../A2_published_check/published_checked.json'))):
        pub[(d['K'], d['p0'], d['alpha'], d['beta'], d['type'])] = d
outp = os.path.join(here, 'audit_p4.jsonl')
done = set()
if os.path.exists(outp):
    for l in open(outp):
        r = json.loads(l); done.add((r['file'], r['key']))
t_start = time.time(); n = 0
for r in sorted(rows, key=lambda r: r['secs']):
    inccap = r.get('inccap', 1 if r.get('cls') == 'C' else 0)
    key = f"{r['K']}|{r['p0']}|{r['p1']}|{r['alpha']}|{r['beta']}|{r['type']}|{inccap}"
    if (fn, key) in done or r['secs'] > maxrow:
        continue
    if time.time() - t_start + r['secs'] > budget:
        continue
    NEAR[0] = 0; t0 = time.time()
    K, p0, p1, al, be = r['K'], r['p0'], r['p1'], r['alpha'], r['beta']
    if 'Nmax_searched' in r:       # Table S1/S2 batch rows
        d = pub[(K, p0, al, be, r['type'])]
        if r['type'] == 'optimal':
            st, best, en, meta = certify.optimal(K, p0, p1, al, be, r['Nmax_searched'], inccap, ub=d['EN_exact']); N = best[0][1][-1][1] if best else None
        else:
            st, best, en, meta, N = certify.minimax(K, p0, p1, al, be, r['Nmax_searched'], inccap, ub_at_Nmax=d['EN_exact'])
    else:                          # K=3 grid rows / Simon rows
        if r['type'] == 'optimal':
            st, best, en, meta = certify.optimal(K, p0, p1, al, be, r['Nmax'], inccap); N = best[0][1][-1][1] if best else None
        else:
            st, best, en, meta, N = certify.minimax(K, p0, p1, al, be, r['Nmax'], inccap)
    designs = sorted(certify.fmt(b[1]) for b in best)
    same = (st == r['status'] and str(en) == r['EN_exact'] and N == r['N'] and designs == sorted(r['designs']))
    rec = dict(file=fn, key=key, status=st, same_as_recorded=same, near_events=NEAR[0], N=N,
               EN_exact=str(en), designs=designs, secs=round(time.time() - t0, 1))
    with open(outp, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    n += 1
    print(json.dumps(rec)[:300], flush=True)
    assert same, ('AUDIT MISMATCH', r, rec)
print('audited rows this call:', n, 'elapsed', round(time.time() - t_start, 1))
