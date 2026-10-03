"""Direct-definition brute force (no automaton): shortest supported word over columns of size<=w from {1..k} that
contains colour k, searching all words up to length L. Compare with the BFS-shortest witness length of rt_ff."""
import itertools, sys
from ff_semantic import supported
def shortest(w, k, L):
    cols = [frozenset(c) for s in range(1, w + 1) for c in itertools.combinations(range(1, k + 1), s)]
    n = 0
    for length in range(1, L + 1):
        for word in itertools.product(cols, repeat=length):
            n += 1
            if any(k in T for T in word) and supported(list(word)):
                return length, n, word
    return None, n, None
for w, k, L in [(1,1,2),(1,2,6),(2,2,4),(2,3,7),(2,4,6),(3,3,4),(3,4,4)]:
    ln, n, wd = shortest(w, k, L)
    print(f"w={w} k={k} maxlen={L}: words checked={n} shortest={ln} witness={[sorted(T) for T in wd] if wd else None}")
