import sys, gzip, json, time, random
from rt_check import *
path = sys.argv[1]; limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
random.seed(1)
stats = dict(records=0, ok=0, bad=0, neg3_rejected=0, neg3_accepted=0, perturb_tested=0, perturb_rejected=0, drop_tested=0, drop_rejected=0, maxsplits=0, maxstates=0)
shapes = set(); t0 = time.time(); fails = []
op = gzip.open if path.endswith('.gz') else open
for line in op(path, 'rt'):
    rec = json.loads(line)
    if stats['records'] >= limit: break
    stats['records'] += 1
    try:
        n, verts, adj, leafof, blocks, full = build(rec)
        assert rec['r'] == 6 and len(blocks) == 4 and rec['status'] == 'DEFINABLE'
        chars = characters(n, verts, adj, leafof, blocks)
        k = max(max(c) + 1 for c in chars); stats['maxstates'] = max(stats['maxstates'], k)
        assert k <= 6, 'too many states'
        assert convex(full, chars, n), 'not convex on T'
        S = admissible_splits(n, chars); stats['maxsplits'] = max(stats['maxsplits'], len(S))
        TS = tree_splits(n, full, leafof)
        assert len(TS) == n - 3 and TS <= set(S), 'T splits not admissible'
        cnt = count_trees(n, S)
        assert cnt == 1, 'binary trees carrying C: %d' % cnt
        # non-binary: every contraction of an internal edge breaks convexity
        for a in verts:
            for b in adj[a]:
                if a < b: assert not convex(contract(full, a, b), chars, n), 'contraction keeps convex'
        shapes.add(canon(full)); stats['ok'] += 1
    except AssertionError as e:
        stats['bad'] += 1; fails.append((rec.get('shape'), str(e)))
        continue
    # negative control 1: drop each character -> must not define (count > 1)
    for j in range(4):
        sub = chars[:j] + chars[j+1:]
        if count_trees(n, admissible_splits(n, sub)) > 1: stats['neg3_rejected'] += 1
        else: stats['neg3_accepted'] += 1
    # negative control 3: delete one random cut edge (edge no longer distinguished) -> must not define
    bl = [list(b) for b in blocks]; i = random.randrange(4)
    if bl[i]:
        bl[i].pop(random.randrange(len(bl[i])))
        stats['drop_tested'] += 1
        if count_trees(n, admissible_splits(n, characters(n, verts, adj, leafof, bl))) > 1: stats['drop_rejected'] += 1
    # negative control 2 (every 10th): move one edge from one block to another (still <=6 states if fits); report
    if stats['records'] % 10 == 1:
        bl = [list(b) for b in blocks]
        i, j = random.sample(range(4), 2)
        if bl[i] and len(bl[j]) < 5:
            bl[j].append(bl[i].pop(random.randrange(len(bl[i]))))
            # move: then edge previously in block i only; check if still defines
            ch2 = characters(n, verts, adj, leafof, bl)
            stats['perturb_tested'] += 1
            if count_trees(n, admissible_splits(n, ch2)) != 1: stats['perturb_rejected'] += 1
print(path, stats, 'distinct_shapes', len(shapes), 'time_s', round(time.time() - t0, 1))
for f in fails[:20]: print('FAIL', f)
import pickle; pickle.dump(shapes, open(path.split('/')[-1] + '.shapes.pkl', 'wb'))
