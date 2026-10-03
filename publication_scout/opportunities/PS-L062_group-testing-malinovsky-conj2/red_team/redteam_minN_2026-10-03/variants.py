"""Part 1: GPTA variants at the claimed counterexample p = (3/10 x4, 3/8 x3). Exact Fractions.
State = queue of p-values of binomial (prior) units. By Result 1, after 'pair positive, tested unit defective' the
other unit is again a prior binomial unit, so a queue of values is a complete state for every variant below.
Each variant: E(queue) = expected remaining tests; min over all 35 distinct initial value-orders."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
import sys

L, H = F(3, 10), F(3, 8)
P0 = (L,) * 4 + (H,) * 3
OPT = F(33126821, 5120000)
CLAIMED_GPTA = F(33135893, 5120000)
orders = sorted(set(permutations(P0)))
assert len(orders) == 35


def make(test_rule, ins_rule, immediate_single=False):
    """test_rule(a,b) -> list of allowed choices of which pair member is tested individually (0 or 1);
    ins_rule(rest_len) -> list of allowed insertion positions for the returned unit (0..len(rest)).
    If several choices are allowed, the best one is taken in each state (state-dependent choice)."""
    @lru_cache(maxsize=None)
    def E(seq):
        n = len(seq)
        if n == 0: return F(0)
        if n == 1: return F(1)
        a, b, rest = seq[0], seq[1], seq[2:]
        best = None
        for c in test_rule(a, b):
            t, o = (a, b) if c == 0 else (b, a)   # t tested individually, o the other
            qt, qo = 1 - t, 1 - o
            # pair negative (qt qo): 1 test; pair positive & t good (qt (1-qo)): 2 tests, o defective;
            # t defective (1-qt): 2 tests, o returned.
            base = qt * qo * 1 + qt * (1 - qo) * 2 + (1 - qt) * 2 + qt * E(rest)
            if immediate_single:
                ret = 1 + E(rest)
            else:
                ret = min(E(rest[:k] + (o,) + rest[k:]) for k in ins_rule(len(rest)))
            v = base + (1 - qt) * ret
            best = v if best is None or v < best else best
        return best
    return E


maxq = lambda a, b: [0] if (1 - a) >= (1 - b) else [1]          # Def. 1: larger q tested (ties: first)
minq = lambda a, b: [1] if (1 - a) >= (1 - b) else [0]
if_eq_both = lambda f: (lambda a, b: [0, 1] if a == b else f(a, b))
first = lambda a, b: [0]
second = lambda a, b: [1]
free_test = lambda a, b: [0, 1]
front = lambda n: [0]
end = lambda n: [n]
free_ins = lambda n: list(range(n + 1))

results = []
def report(name, E, note):
    vals = {o: E(o) for o in orders}
    best = min(vals.values()); arg = [o for o in orders if vals[o] == best][0]
    gap = best - OPT
    s = ''.join('L' if x == L else 'H' for x in arg)
    results.append((name, best, gap))
    print(f"{name:52s} min over 35 orders = {best} = {float(best):.10f}; best order {s}; "
          f"min - OPT = {gap} ({float(gap):.6e}) [{note}]", flush=True)

# baseline and sanity
E1 = make(maxq, front)
assert min(E1(o) for o in orders) == CLAIMED_GPTA
report("V1 Def.1 literal: larger-q tested, returned->front", E1, "consistent with Def.1 text")
report("V1t tie-break free (equal-p pairs: either unit)", make(if_eq_both(maxq), front), "consistent; ties exchangeable")
report("V2 returned unit -> end of queue", make(maxq, end), "possible reading of M-S 2025 'return to binomial set'")
for k in (1, 2, 3):
    report(f"V3 returned unit -> position {k} (or end)", make(maxq, lambda n, k=k: [min(k, n)]), "fixed insertion rule")
# V4: insertion position k(len(rest)) any fixed function: all 1*2*3*4*5*6 = 720 rules
best4 = None; nrules = 0
for ks in product(*[range(m + 1) for m in range(6)]):
    E = make(maxq, lambda n, ks=ks: [ks[n]]); nrules += 1
    v = min(E(o) for o in orders)
    if best4 is None or v < best4[0]: best4 = (v, ks)
print(f"V4 insertion position = fixed function k(len(rest)): checked {nrules} rules x 35 orders; best = {best4[0]} "
      f"({float(best4[0]):.10f}), rule {best4[1]}; min - OPT = {best4[0]-OPT} ({float(best4[0]-OPT):.6e})")
results.append(("V4", best4[0], best4[0] - OPT))
report("V5 returned unit inserted anywhere (state-dependent)", make(maxq, free_ins), "NOT fixed-order: partner adapts")
report("V6 smaller-q unit tested (contradicts Def.1)", make(minq, front), "inconsistent with Def.1")
report("V7 first-in-queue unit tested (returned first)", make(first, front), "inconsistent with Def.1 unless q order agrees")
report("V8 second-in-queue unit tested", make(second, front), "inconsistent with Def.1")
report("V9 free choice of tested unit, returned->front", make(free_test, front), "superset of V1/V6/V7/V8")
report("V10 free tested unit + free insertion", make(free_test, free_ins), "NOT fixed-order")
report("V11 returned unit tested alone immediately", make(maxq, front, immediate_single=True), "not Def.1")

# V12: fully adaptive pairwise (order re-chosen after each outcome): a DIFFERENT reading of 'GPTA in the optimal order'
@lru_cache(maxsize=None)
def A(left, rest):   # left: value of returned unit or None; rest: sorted tuple of fresh values
    n = len(rest) + (left is not None)
    if n == 0: return F(0)
    if n == 1: return F(1)
    pairs = set()
    if left is None:
        for i in range(len(rest)):
            for j in range(i + 1, len(rest)):
                pairs.add((rest[i], rest[j], rest[:i] + rest[i+1:j] + rest[j+1:]))
    else:
        for j in range(len(rest)): pairs.add((left, rest[j], rest[:j] + rest[j+1:]))
    best = None
    for a, b, r in pairs:
        t, o = (a, b) if (1 - a) >= (1 - b) else (b, a)
        qt, qo = 1 - t, 1 - o
        v = 2 - qt * qo + qt * A(None, r) + (1 - qt) * A(o, r)
        best = v if best is None or v < best else best
    return best
va = A(None, tuple(sorted(P0)))
print(f"V12 adaptive pairwise (partner chosen after each outcome; DIFFERENT reading) = {va} ({float(va):.10f}); "
      f"V12 - OPT = {va - OPT}")
results.append(("V12", va, va - OPT))
print(f"checked {len(results)} variant values; variants with value == OPT: "
      f"{[r[0] for r in results if r[2] == 0]}")
