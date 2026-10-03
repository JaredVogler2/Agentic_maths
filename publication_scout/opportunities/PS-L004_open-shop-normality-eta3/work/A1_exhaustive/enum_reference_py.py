"""Enumerate canonical O3 instances: multisets of 1..n nonzero jobs, ops in {0..K}, with
Lmax*den >= num*omax (i.e. Lmax/omax >= num/den). Canonical = lexicographically smallest
sorted job-tuple over the 6 machine permutations (job order irrelevant: multiset)."""
import itertools, sys
PERMS = list(itertools.permutations(range(3)))
def types(K):
    return [t for t in itertools.product(range(K + 1), repeat=3) if any(t)]
def canon(inst):
    return min(tuple(sorted(tuple(j[p[i]] for i in range(3)) for j in inst)) for p in PERMS)
def enum(n, K, num, den):
    T = types(K)            # sorted lexicographically
    nT = len(T)
    out = []
    def rec(start, cur, loads, om, slots):
        if cur:
            L = max(loads)
            if L * den >= num * om and tuple(cur) == canon(cur):
                out.append(tuple(cur))
        if slots == 0: return
        # prune: even adding `slots` jobs with ops K cannot reach the ratio (omax may grow to K)
        if (max(loads) + slots * K) * den < num * max(om, 1) and om == K: return
        for idx in range(start, nT):
            t = T[idx]
            cur.append(t)
            rec(idx, cur, [loads[i] + t[i] for i in range(3)], max(om, max(t)), slots - 1)
            cur.pop()
    rec(0, [], [0, 0, 0], 0, n)
    return out
if __name__ == "__main__":
    n, K, num, den = map(int, sys.argv[1:5])
    print(n, K, num, den, len(enum(n, K, num, den)))
