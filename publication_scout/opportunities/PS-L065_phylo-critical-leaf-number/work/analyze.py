"""Classify NOT_DEFINABLE shapes: internal snowflake (S3 Thm 1 obstruction) or not."""
import sys, json, pickle, glob, os
sys.setrecursionlimit(10000)
def has_snowflake(adj, n):
    for c in range(n, len(adj)):
        ok = True
        for x in adj[c]:
            if x < n: ok = False; break
            for y in adj[x]:
                if y < n: ok = False; break
            if not ok: break
        if ok: return True
    return False
pk = {}
for f in sorted(glob.glob('results/r*_n*.jsonl')):
    recs = [json.loads(l) for l in open(f)]
    bad = [r for r in recs if r['status'] != 'DEFINABLE']
    if not recs: continue
    n = recs[0]['n']
    if n not in pk:
        p = next(f'shapes_upto{k}.pkl' for k in range(n, 30) if os.path.exists(f'shapes_upto{k}.pkl'))
        pk[n] = pickle.load(open(p, 'rb'))[n]
    sf = sum(has_snowflake(pk[n][r['shape']], n) for r in bad)
    allsf = sum(has_snowflake(a, n) for a in pk[n])
    print(f, 'shapes', len(recs), 'not_def/unres', len(bad), 'of which snowflake', sf, '| snowflake shapes total', allsf,
          '| non-snowflake failures:', [r['shape'] for r in bad if not has_snowflake(pk[n][r['shape']], n)])
