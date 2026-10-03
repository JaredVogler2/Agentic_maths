"""Validate the split-DP counter against brute force over ALL labelled binary trees, n=5..8, random characters."""
import random, sys
from rt_check import admissible_splits, count_trees, convex

def labelled_trees(n):
    # all unrooted binary trees on leaves ('L',0..n-1), by leaf insertion (brute force, distinct by construction)
    t = {'i0': {('L',0),('L',1),('L',2)}, ('L',0):{'i0'},('L',1):{'i0'},('L',2):{'i0'}}
    trees = [t]
    for k in range(3, n):
        nt = []
        for tr in trees:
            for a in list(tr):
                for b in list(tr[a]):
                    if str(a) < str(b):
                        g = {v: set(tr[v]) for v in tr}; x = 'i%d' % (k-2)
                        g[a].discard(b); g[b].discard(a); g[x] = {a, b, ('L',k)}
                        g[a].add(x); g[b].add(x); g[('L',k)] = {x}; nt.append(g)
        trees = nt
    return trees

random.seed(7)
tot = 0; mism = 0
for n in range(5, 9):
    trees = labelled_trees(n)
    print('n', n, 'labelled trees', len(trees))
    for trial in range(60 if n < 8 else 25):
        m = random.randint(1, 3)
        chars = [[random.randrange(random.randint(2, 4)) for _ in range(n)] for _ in range(m)]
        chars = [[{x: i for i, x in enumerate(dict.fromkeys(c))}[x] for x in c] for c in chars]
        brute = sum(1 for g in trees if convex(g, chars, n))
        dp = count_trees(n, admissible_splits(n, chars))
        tot += 1
        if brute != dp: mism += 1; print('MISMATCH', n, chars, brute, dp)
print('selftest cases', tot, 'mismatches', mism)

# second batch: characters that are convex on a random tree (edge cuts), so counts are small (incl. 1)
from collections import Counter
dist = Counter(); mism2 = 0; tot2 = 0
for n in range(5, 9):
    trees = labelled_trees(n)
    for trial in range(80 if n < 8 else 30):
        T = random.choice(trees)
        ie = [(a, b) for a in T for b in T[a] if str(a) < str(b)]
        chars = []
        for _ in range(random.randint(2, 4)):
            cut = set(frozenset(e) for e in random.sample(ie, random.randint(1, min(4, len(ie)))))
            comp = {}; c = 0
            for v in T:
                if v in comp: continue
                comp[v] = c; st = [v]
                while st:
                    u = st.pop()
                    for w in T[u]:
                        if w not in comp and frozenset((u, w)) not in cut: comp[w] = c; st.append(w)
                c += 1
            lab = [comp[('L', i)] for i in range(n)]
            mp = {}; chars.append([mp.setdefault(x, len(mp)) for x in lab])
        brute = sum(1 for g in trees if convex(g, chars, n))
        dp = count_trees(n, admissible_splits(n, chars))
        assert brute >= 1
        tot2 += 1; dist[min(brute, 5)] += 1
        if brute != dp: mism2 += 1; print('MISMATCH2', n, chars, brute, dp)
print('selftest batch2 cases', tot2, 'mismatches', mism2, 'count distribution (5=>=5)', dict(sorted(dist.items())))
