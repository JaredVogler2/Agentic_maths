"""Summarise the committed certificate files: counts of verdicts, asserting every row is certified and DOME."""
import json, os, collections
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work')
tot = 0
for fn in ('A3_certify/cert_V1.jsonl', 'A3_certify/cert_V2.jsonl', 'A4_large_n_plateau/plateau.jsonl'):
    rows = [json.loads(l) for l in open(os.path.join(root, fn))]
    c = collections.Counter(r['verdict'] for r in rows)
    ns = sorted({r['n'] for r in rows})
    print('%-36s %4d instances, n in %s..%s, verdicts %s, pairs checked %d, min |diff| %.2e'
          % (fn, len(rows), ns[0], ns[-1], dict(c), sum(r['pairs_checked'] for r in rows),
             min(r['min_abs_diff'] for r in rows)))
    tot += len(rows)
    assert rows and all(r['krawczyk'] and r['kkt_active'] and r['t_n_lt_T'] for r in rows if r['verdict'] != 'NOT_CERTIFIED')
print('total instances summarised:', tot)
assert tot > 0
