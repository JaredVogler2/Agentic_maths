"""Red-team semantic checks for PS-L042 F02 (written 2026-10-03, independent of discovery code).
(1) Witness words (from rt_ff fwd) -> interval families; build intersection graph from geometry; check omega by
    brute force over all point positions; run literal First-Fit in increasing-colour order; report colours used.
(2) Lemma C '=>' empirical test: random interval families + random presentation orders; run First-Fit; build the
    endpoint-column word of Lemma C (iii); check (a) |T_p| <= omega, (b) the word is supported (checked directly on runs,
    not via the automaton). Any failure would refute Lemma C's construction.
(3) Random/local search for a First-Fit run using > FF bound colours on omega<=w families (red-team attack; not a proof).
Usage: python3 ff_semantic.py [seed]
"""
import random, sys, itertools
from fractions import Fraction

def first_fit(intervals, order):
    col = {}
    for v in order:
        l, r = intervals[v]
        used = {col[u] for u in col if not (intervals[u][1] < l or r < intervals[u][0])}
        c = 1
        while c in used: c += 1
        col[v] = c
    return col

def omega(intervals):
    pts = sorted({x for iv in intervals for x in iv})
    return max(sum(1 for (l, r) in intervals if l <= x <= r) for x in pts) if intervals else 0

def word_from(intervals, col):
    pts = sorted({x for iv in intervals for x in iv})
    return [frozenset(col[v] for v, (l, r) in enumerate(intervals) if l <= x <= r) for x in pts]

def supported(word):
    ks = set().union(*word) if word else set()
    for c in ks:
        p = 0
        while p < len(word):
            if c in word[p]:
                q = p
                while q + 1 < len(word) and c in word[q + 1]: q += 1
                seen = set().union(*word[p:q + 1])
                if any(j not in seen for j in range(1, c)): return False
                p = q + 1
            else:
                p += 1
    return True

def word_to_intervals(word):
    ivs, cols = [], []
    ks = set().union(*word)
    for c in sorted(ks):
        p = 0
        while p < len(word):
            if c in word[p]:
                q = p
                while q + 1 < len(word) and c in word[q + 1]: q += 1
                ivs.append((p, q)); cols.append(c); p = q + 1
            else: p += 1
    return ivs, cols

def rand_family(n, w, span, rng):
    ivs = []
    tries = 0
    while len(ivs) < n and tries < 50 * n:
        tries += 1
        l = rng.randrange(span); r = l + rng.randrange(1, max(2, span // 3))
        cand = ivs + [(l, r)]
        if omega(cand) <= w: ivs = cand
    return ivs

def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261003
    rng = random.Random(seed)
    W24 = "{1,2} {2,3} {1,3} {3,4} {1,4} {2,4} {1,2}"
    W37 = "{1,2,3} {2,3,4} {3,4,5} {1,4,5} {4,5,6} {2,5,6} {1,2,6} {1,3,6} {3,6,7} {2,3,7} {1,2,7} {2,4,7} {4,5,7} {1,4,5} {3,4,5} {2,3,5} {1,2,3}"
    for name, ws, w in [("w2k4", W24, 2), ("w3k7", W37, 3)]:
        word = [frozenset(int(t) for t in tok.strip("{}").split(",")) for tok in ws.split()]
        ivs, cols = word_to_intervals(word)
        order = sorted(range(len(ivs)), key=lambda i: cols[i])
        ff = first_fit(ivs, order)
        print(f"(1) {name}: {len(ivs)} intervals, omega={omega(ivs)}, FF colours used={max(ff.values())}, "
              f"FF matches word colours={all(ff[i]==cols[i] for i in range(len(ivs)))}")
    # (2) Lemma C '=>' empirical
    for w in (2, 3):
        checked = fails = 0; best = 0
        for t in range(4000):
            ivs = rand_family(rng.randrange(3, 16), w, 30, rng)
            if not ivs: continue
            for _ in range(5):
                order = list(range(len(ivs))); rng.shuffle(order)
                ff = first_fit(ivs, order)
                wd = word_from(ivs, ff)
                ok = all(len(T) <= omega(ivs) <= w for T in wd) and supported(wd) and max(ff.values()) in set().union(*wd)
                checked += 1; fails += (not ok); best = max(best, max(ff.values()))
        print(f"(2) w={w}: {checked} (family,order) pairs, Lemma-C word construction failures={fails}, max FF colours seen={best}")
    # negative control for (2): the support check must reject a word that is not supported
    print("(2-neg) supported([{1},{2}])=", supported([frozenset({1}), frozenset({2})]),
          " supported([{1,2},{2}])=", supported([frozenset({1,2}), frozenset({2})]),
          " supported([{2},{1,2}])=", supported([frozenset({2}), frozenset({1,2})]))
    # (3) local search for many colours: mutate family, maximize FF over random orders
    for w, bound in ((2, 4), (3, 7)):
        best = 0; evals = 0
        for restart in range(30):
            ivs = rand_family(12, w, 40, rng)
            cur = 0
            for it in range(300):
                cand = list(ivs)
                if cand and rng.random() < 0.5: cand.pop(rng.randrange(len(cand)))
                l = rng.randrange(40); cand.append((l, l + rng.randrange(1, 12)))
                if omega(cand) > w: continue
                val = 0
                for _ in range(8):
                    order = list(range(len(cand))); rng.shuffle(order)
                    val = max(val, max(first_fit(cand, order).values())); evals += 1
                if val >= cur: ivs, cur = cand, val
            best = max(best, cur)
        print(f"(3) w={w}: local search {evals} FF runs, max colours found={best} (claimed FF({w})={bound}; >bound would refute)")

if __name__ == "__main__":
    main()
