import json, glob
D = [json.loads(l) for f in sorted(glob.glob('sweep_[01].jsonl')) for l in open(f)]
P = [json.loads(l) for f in sorted(glob.glob('phase2_[01].jsonl')) for l in open(f)]
print('A6 sweep: %d open cases, %d SLP runs, %.0f CPU-s; phase 2: %d cases, %d runs, %.0f CPU-s' % (
    len(D), sum(d['runs'] for d in D), sum(d['sec'] for d in D), len(P), sum(p['runs'] for p in P), sum(p['sec'] for p in P)))
print('flagged (best > deltaT + 1e-7): sweep', [d['case'] for d in D if d['flag']], 'phase2', [p['case'] for p in P if p['flag']])
rec = [d['case'] for d in D if abs(d['margin']) < 1e-12]
print('cases where the sweep re-found deltaT exactly (|margin|<1e-12), i.e. triangulated cell <= 5 discs:', len(rec), sorted(rec))
print('case | deltaT | best sweep density (comp) | margin | best ternary-composition margin | A1 flow margin | phase2 margin')
pm = {p['case']: p['margin'] for p in P}
for d in sorted(D, key=lambda d: -d['margin']):
    print('%3d | %.9f | %.9f %s | %+.3e | %+.3e | %+.3e | %s' % (d['case'], d['deltaT'], d['best']['dens'], d['best']['comp'], d['margin'],
          d['margin_ternary'], d['A1_comp'] - d['deltaT'], ('%+.3e' % pm[d['case']]) if d['case'] in pm else '-'))
for f in ('control_73.jsonl', 'control_53.jsonl'):
    for l in open(f):
        d = json.loads(l); print('pipeline control case %d (%s): best %.9f %s deltaT %.9f flag=%s' % (d['case'], d['status'], d['best']['dens'], d['best']['comp'], d['deltaT'], d['flag']))
