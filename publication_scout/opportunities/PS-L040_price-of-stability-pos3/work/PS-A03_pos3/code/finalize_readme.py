#!/usr/bin/env python3
"""Fill the n = 6 placeholders of the README draft from the result files and assemble README.md (PS-A03)."""
import os
import csv
import json
import glob
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..')
R = os.path.join(P, 'results')


def dedup(path):
    d = {}
    for line in open(path):
        r = json.loads(line)
        d.setdefault((r['atlas'], r['pairs']), r)
    return list(d.values())


scr = [json.loads(l) for l in open(os.path.join(R, 'search_n6.jsonl'))]
cert = [r for r in scr if r.get('exact_pos')]
best = max(cert, key=lambda r: Fraction(r['exact_pos']))
m7 = dedup(os.path.join(R, 'exhaustive_all_n6_m7.jsonl'))
m8 = dedup(os.path.join(R, 'exhaustive_all_n6_m8.jsonl'))
n8_total = sum(1 for r in csv.DictReader(open(os.path.join(R, 'instances_n6.csv'))) if int(r['m']) == 8)
top = [json.loads(l) for l in open(os.path.join(R, 'exhaustive_n6_top.jsonl'))]
tc = {'agree': 0, 'disagree': 0, 'skipped': 0}
for f in glob.glob(os.path.join(R, 'table_certification_n6*.csv')):
    for r in csv.DictReader(open(f)):
        if r['C1_PoS'].startswith('skipped'):
            tc['skipped'] += 1
        elif r['agree'] == 'True':
            tc['agree'] += 1
        else:
            tc['disagree'] += 1
m8_unres = sum(r['unresolved'] for r in m8)
m8_inst_unres = sum(1 for r in m8 if r['unresolved'])
m8_leaves = sum(len(r['leaves']) for r in m8)
m8_pat = sum(r['patterns'] for r in m8)
m8_maxprof = max(r['profiles'] for r in m8)
vals = {
    '<<N6_SCREEN>>': f'all {len(scr):,} instances, 0.1 s each',
    '<<N6_SCREEN_RESULT>>': (f'{len(cert):,} instances with certified PoS > 1 (check3 in the loop). Second checker '
                             f'(pilot `pos_exact`, instances with ≤ 20,000 profiles): {tc["agree"]:,} agree, '
                             f'{tc["disagree"]} disagree, {tc["skipped"]} skipped '
                             f'(`results/table_certification_n6*.csv`). Max certified {best["exact_pos"]} ≈ '
                             f'{float(Fraction(best["exact_pos"])):.7f} (atlas {best["atlas"]}, pairs {best["pairs"]})'),
    '<<M8>>': (f'{len(m8):,} of the {n8_total:,} 8-edge instances (cheapest first, up to {m8_maxprof} profiles); '
               f'{m8_pat:,} canonical patterns'),
    '<<M8_RESULT>>': f'{m8_unres} unresolved patterns ({m8_inst_unres} instances), **{m8_leaves} leaves**',
}
vals['<<N6_SUMMARY>>'] = (
    f'exhaustive pattern B&B over all target equilibria (τ = 1.5737, margin 10^-5): all 2,907 instances with 6–7 '
    f'edges ({sum(r["unresolved"] for r in m7)} patterns unresolved, '
    f'{sum(len(r["leaves"]) for r in m7)} leaves); {len(m8):,} of {n8_total:,} instances with 8 edges '
    f'({m8_unres} unresolved, {m8_leaves} leaves); the 40 best screen instances (8 unresolved, 0 leaves). '
    f'K6 with direct-edge targets: 0 leaves, 65 of 506 patterns unresolved (weak evidence, see §4). The heuristic '
    f'screen of all {len(scr):,} instances found at most {best["exact_pos"]} ≈ {float(Fraction(best["exact_pos"])):.7f}. '
    f'Nothing above 1.5737 was found on 6 vertices; dense 6-vertex graphs (≥ 9 edges, and the rest of the 8-edge '
    f'ones) were covered only by the heuristic')
vf = os.path.join(R, 'validation_K5_P3+K2_scipyBnB.json')
if os.path.exists(vf):
    V = json.load(open(vf))
    fast = [json.loads(l) for l in open(os.path.join(R, 'exhaustive_K5_P3+K2.jsonl'))]
    fast_leaves = sorted((r['N'], r['O']) for r in fast if r['type'] == 'leaf')
    sc_leaves = sorted((a, b) for a, b, _ in V['leaves'])
    vals['<<VALIDATION>>'] = (f"{V['root_survivors']} root survivors among {V['canonical_patterns']:,} canonical "
                              f"patterns, {V['not_exhausted']} not exhausted, leaves at patterns {sc_leaves} with "
                              f"values {[round(v, 7) for _, _, v in V['leaves']]}; FastBnB leaves at {fast_leaves}: "
                              f"{'identical' if sc_leaves == fast_leaves else 'DIFFERENT'} "
                              f"(`results/validation_K5_P3+K2_scipyBnB.json`)")
else:
    vals['<<VALIDATION>>'] = 'not completed in this session'
head = open(os.path.join(P, 'README_head.tmp')).read()
body = open(os.path.join(P, 'README_body.tmp')).read()
for k, v in vals.items():
    body = body.replace(k, v)
assert '<<' not in body, 'unfilled placeholder'
index = """
## 8. File index

| path | contents |
|---|---|
| `ATTACK_PLAN.md` | strategies and their status |
| `code/` | search, exhaustive branch and bound, exact families, certification, table builder (§6) |
| `verify/` | third independent checker, mutation tests, reproduction inputs |
| `certificates/` | certified instances (JSON: integer costs, exact PoS) and the two exact families |
| `results/` | instance lists, search logs (JSONL), tables (CSV), exhaustive-run logs, families, certification summaries |
| `logs/` | run logs |
| `../../REPRODUCTIONS/PS-L040_REPRODUCTION.md` | reproduction record of the published baseline |

## 9. Reproduce the headline claims

```
cd publication_scout/ACTIVE_PROJECTS/PS-A03_pos3
python3 verify/check3.py certificates/pos3_K5minus2_8edges_delta1e-*.json          # C3
python3 ../../DEEP_DIVES/pilots/PS-L040/verify_independent.py certificates/pos3_K5minus2_8edges_delta1e-8.json   # C2
python3 code/certify_all.py /tmp/cert.json certificates/pos3_*.json                # all three checkers
python3 code/exact_family.py results/families/k5_p3k2_best_spec.json /tmp/fam      # exact family, sup 4819/3062
python3 verify/mutation_tests.py                                                   # 32 mutation checks
python3 code/exhaustive_fast.py 5 "0-1 2-3 4-1" 1.5737 /tmp/k5.jsonl 20000 60       # K5, P3+K2 (about 2 min)
```
"""
open(os.path.join(P, 'README.md'), 'w').write(head + body + index)
print('README assembled;', {k: v[:80] for k, v in vals.items()})
