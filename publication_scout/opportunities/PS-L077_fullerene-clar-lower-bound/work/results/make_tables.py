"""Collect sweep outputs (A2_cengine/out) into results/*.json and results/F03_table.md."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
rows = []; viol = []; eq = []
for v in range(20, 132, 2):
    if v == 22: continue
    s = f'A2_cengine/out/v{v}.sum'
    if not os.path.exists(s): continue
    T = (v - 20 + 9) // 10
    line = open(s).read().strip()
    hist = dict((int(a), int(b)) for a, b in (x.split(':') for x in line.split('hist:')[1].split('sec=')[0].split()))
    n = int(line.split('graphs=')[1].split()[0])
    low = [(int(a), int(b)) for a, b in (l.split() for l in open(f'A2_cengine/out/v{v}.txt'))]
    mn = min(hist)
    vl = [(i, c) for i, c in low if 10 * c < v - 20]
    el = [(i, c) for i, c in low if 10 * c == v - 20]
    viol += [{'v': v, 'idx': i, 'C': c} for i, c in vl]
    eq += [{'v': v, 'idx': i, 'C': c} for i, c in el]
    wc = f'A2_cengine/wcheck/v{v}.ok'
    rows.append({'v': v, 'n_isomers': n, 'T': T, 'min_C': mn if mn <= T else f'>={T + 1}',
                 'n_C_le_T': len(low), 'n_below_bound': len(vl), 'n_equal_bound': len(el),
                 'witness_checked': os.path.exists(wc)})
json.dump(rows, open('results/sweep_table.json', 'w'), indent=1)
json.dump(viol, open('results/violators.json', 'w'), indent=1)
json.dump(eq, open('results/equality_cases.json', 'w'), indent=1)
with open('results/F03_table.md', 'w') as f:
    f.write('| v | isomers | T = ceil((v-20)/10) | min C (exact if <= T) | # with C <= T | # with C < (v-20)/10 | # with C = (v-20)/10 | witnesses checked |\n|---|---|---|---|---|---|---|---|\n')
    for r in rows:
        f.write(f"| {r['v']} | {r['n_isomers']} | {r['T']} | {r['min_C']} | {r['n_C_le_T']} | {r['n_below_bound']} | {r['n_equal_bound']} | {'yes' if r['witness_checked'] else 'pending'} |\n")
print(len(rows), 'rows;', len(viol), 'violators;', len(eq), 'equality cases;', sum(r['n_isomers'] for r in rows), 'graphs')
