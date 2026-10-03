"""Independent enumeration of unrooted binary tree shapes up to 20 leaves; compares with certificate shape sets.
Also cross-checks counts with Otter-style formula via rooted counts (Wedderburn-Etherington)."""
import pickle, time
from rt_check import all_shapes
t = time.time(); S = all_shapes(20)
for n in range(4, 21): print(n, S[n][0])
# Wedderburn-Etherington rooted counts W, and unrooted binary count via Otter dissimilarity:
W = [0, 1]
for m in range(2, 25):
    s = sum(W[i] * W[m - i] for i in range(1, (m + 1) // 2))
    if m % 2 == 0: s += W[m // 2] * (W[m // 2] + 1) // 2
    W.append(s)
def unrooted(n):
    # centroid-edge / centroid-vertex decomposition: count by rooting at the centroid
    # vertex-centred: 3 subtrees each < n/2 ; edge-centred: two halves of n/2 each
    from itertools import combinations_with_replacement
    tot = 0
    # multiset of 3 sizes a<=b<=c, a+b+c=n, c < n/2 ; count multisets of rooted shapes
    from math import comb
    for a in range(1, n):
        for b in range(a, n):
            c = n - a - b
            if c < b or 2 * c >= n: continue
            if a == b == c: tot += comb(W[a] + 2, 3)
            elif a == b: tot += W[a] * (W[a] + 1) // 2 * W[c]
            elif b == c: tot += W[b] * (W[b] + 1) // 2 * W[a]
            else: tot += W[a] * W[b] * W[c]
    if n % 2 == 0: tot += W[n // 2] * (W[n // 2] + 1) // 2
    return tot
print('formula', {n: unrooted(n) for n in range(4, 21)})
for n in (19, 20):
    cert = pickle.load(open('r6_n%d.jsonl.gz.shapes.pkl' % n, 'rb'))
    print('n', n, 'enumerated', S[n][0], 'formula', unrooted(n), 'certificate shapes', len(cert),
          'equal sets', cert == S[n][1])
print('time', round(time.time() - t, 1))
