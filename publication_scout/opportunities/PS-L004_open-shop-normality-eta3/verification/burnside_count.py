"""Independent count of the class C(N, K, num/den) by Burnside's lemma (standard library only).

Written from verification/SPEC.md section 4, NOT from the enumerator. It counts S3-orbits (machine permutations) of
multisets M of nonzero vectors in {0..K}^3 with 1 <= |M| <= N and den*Lmax(M) >= num*omax(M), split into buckets
(n = |M|, o = omax(M), L = Lmax(M)). The bucket keys are S3-invariant, so Burnside's lemma applies per bucket:
    #orbits(bucket) = ( Fix(id) + 3*Fix(transposition) + 2*Fix(3-cycle) ) / 6.
Fix(g) is the number of g-invariant multisets in the bucket. A g-invariant multiset is the same thing as a multiset
of <g>-orbits of job types ("blocks"): a block of a type v contributes |<g>v| jobs and the load vector sum_{w in <g>v} w.
Block counts are produced by a generating-function DP (multisets of blocks, size <= N), once for every entry bound o,
and the exact omax = o part is G_o - G_{o-1} (G_o = all entries <= o).
Usage: python3 burnside_count.py N K num den [--json OUT]    (prints the total and the per-bucket histogram)
"""
import json, sys
from collections import defaultdict
from itertools import product


def blocks(o, g):
    """<g>-orbits of the nonzero vectors in {0..o}^3, as (number of jobs, load vector) pairs.
    g is 'id', 'tau' (swap machines 0,1) or 'sigma' (cyclic shift (a,b,c) -> (c,a,b))."""
    seen, out = set(), []
    for v in product(range(o + 1), repeat=3):
        if v == (0, 0, 0) or v in seen:
            continue
        orb = [v]
        while True:
            w = orb[-1]
            if g == 'id':
                nxt = w
            elif g == 'tau':
                nxt = (w[1], w[0], w[2])
            else:
                nxt = (w[2], w[0], w[1])
            if nxt == v:
                break
            orb.append(nxt)
        seen.update(orb)
        load = tuple(sum(w[i] for w in orb) for i in range(3))
        out.append((len(orb), load))
    return out


def fixed_counts(N, o, g):
    """dp[n][(l0,l1,l2)] = number of g-invariant multisets of nonzero vectors in {0..o}^3 with n jobs and loads l."""
    dp = [defaultdict(int) for _ in range(N + 1)]
    dp[0][(0, 0, 0)] = 1
    for size, load in blocks(o, g):
        # unbounded multiplicity of this block: ascending n, reading the already-updated dp[n - size]
        for n in range(size, N + 1):
            src = dp[n - size]
            if not src:
                continue
            dst = dp[n]
            for l, c in list(src.items()):
                dst[(l[0] + load[0], l[1] + load[1], l[2] + load[2])] += c
    return dp


def histogram(N, K, num, den):
    """{(n, o, L): number of S3-orbits} for the class C(N, K, num/den)."""
    weight = {'id': 1, 'tau': 3, 'sigma': 2}
    total6 = defaultdict(int)
    for g in ('id', 'tau', 'sigma'):
        prev = None
        for o in range(0, K + 1):
            cur = fixed_counts(N, o, g)
            if o >= 1:
                for n in range(1, N + 1):
                    keys = set(cur[n]) | set(prev[n])
                    for l in keys:
                        c = cur[n].get(l, 0) - prev[n].get(l, 0)   # exact omax = o
                        if c == 0:
                            continue
                        L = max(l)
                        if den * L >= num * o:
                            total6[(n, o, L)] += weight[g] * c
            prev = cur
    hist = {}
    for key, v in total6.items():
        if v % 6 != 0:
            raise AssertionError(f"Burnside sum not divisible by 6 at {key}: {v}")
        if v:
            hist[key] = v // 6
    return hist


def main():
    N, K, num, den = map(int, sys.argv[1:5])
    hist = histogram(N, K, num, den)
    total = sum(hist.values())
    rows = sorted(hist.items())
    res = {"class": [N, K, num, den], "total_orbits": total,
           "histogram": [[n, o, L, c] for (n, o, L), c in rows]}
    if "--json" in sys.argv:
        json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=0)
    print(json.dumps({"class": res["class"], "total_orbits": total, "buckets": len(rows)}))


if __name__ == "__main__":
    main()
