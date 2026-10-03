"""Atlas labels n:p (rank of canonical general spiral, Fowler-Manolopoulos convention) for listed (v, idx)."""
import json, subprocess, sys
cases = json.load(open('../results/violators.json')) + json.load(open('../results/equality_cases.json'))
out = []
for v in sorted({c['v'] for c in cases}):
    p1 = subprocess.Popen(['../buckygen/buckygen-1.1/buckygen', '-d', f'{v}d'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    sp = [tuple(map(int, l.split())) for l in subprocess.run(['./spiralc'], stdin=p1.stdout, capture_output=True, text=True).stdout.splitlines()]
    assert len(set(sp)) == len(sp), 'spirals not distinct'
    order = sorted(range(len(sp)), key=lambda i: sp[i]); rank = {i: r + 1 for r, i in enumerate(order)}
    for c in cases:
        if c['v'] == v:
            d = dict(c, label=f"{v}:{rank[c['idx']]}", spiral=list(sp[c['idx']])); out.append(d); print(json.dumps(d), flush=True)
json.dump(out, open('../results/case_labels.json', 'w'), indent=1)
