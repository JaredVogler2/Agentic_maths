#!/usr/bin/env python3
"""Summarise an exact grid run (results/CASE_N*_L*.jsonl) and close the necessity side with F04's bound.

For every (C)-false point with no violation on the computed domain, compute the first n with B(n) < 0, where
B(n) = w1 - w2 L(n) is F04's exact upper bound on Delta(1, n); then Delta(1, n) < 0 certifies that SP1 is
strictly suboptimal from (1, n).  (If C2 is false the violation at (1,1) is always on the domain.)
Usage: python3 summarize_grid.py results/G_N80_L800.jsonl
"""
import json, sys
from collections import Counter
from clearing_dp import to_q, mpq


def first_B_negative(p, nmax=2000000):
    """First n with B(n) = w1 - w2 L(n) < 0, certified with arb ball arithmetic (the whole ball must be < 0).
    Exact rationals are too slow here: the denominators of L(n) grow linearly in n."""
    import flint
    flint.ctx.prec = 256
    q = [to_q(v) for v in p]
    mu1, mu2, g1, g2, w1, w2 = (flint.arb(flint.fmpq(int(x.numerator), int(x.denominator))) for x in q)
    a, al = mu2 / g2, mu1 / g2
    L = flint.arb(0)
    for n in range(1, nmax + 1):
        L = flint.arb(n) / (n + al) * (L + a / (a + n - 1))
        if (w1 - w2 * L) < 0:  # arb comparison is True only if certain
            return n
    return None


def first_edgeB_violation(p, nmax=100000):
    """gamma1 = gamma2 only (F07): while SP1 is optimal below on the edge n2 = 1,
    Delta(n,1) = w2 (n/(a+n)) (r Q(n) - 1) with Q(n) = (a+n)[(n-1)Q(n-1) + a]/[(n+b)(a+n-1)], a = mu1/g, b = mu2/g.
    Returns the first n with r Q(n) < 1 (arb balls; True only if certain), confirmed by the rigorous arb DP on the
    edge strip [0..n]x[0..1] (solve_arb: the ball for Delta(n,1) must lie strictly below 0)."""
    import flint
    from clearing_dp import solve_arb
    flint.ctx.prec = 256
    q = [to_q(v) for v in p]
    mu1, mu2, g1, g2, w1, w2 = q
    if g1 != g2:
        return None
    A = lambda x: flint.arb(flint.fmpq(int(x.numerator), int(x.denominator)))
    a, b, r = A(mu1 / g1), A(mu2 / g1), A(w1 / w2)
    Q = (a + 1) / (b + 1)
    for n in range(1, nmax + 1):
        if n > 1:
            Q = (a + n) * ((n - 1) * Q + a) / ((n + b) * (a + n - 1))
        if r * Q - 1 < 0:
            D = solve_arb(p, n, 1, prec=256)
            neg = sorted((m for m, d in D.items() if d < 0), key=lambda m: (m[0] + m[1], m))
            unresolved = sum(1 for d in D.values() if not (d < 0 or d >= 0))
            return dict(state=list(neg[0]) if neg else None, edge_formula_n=n,
                        arb_value=str(D[neg[0]]) if neg else None, strip_states=len(D),
                        balls_not_sign_certified=unresolved)
    return None


def main():
    path = sys.argv[1]
    recs = [json.loads(l) for l in open(path)]
    verdicts = Counter(r["verdict"] for r in recs)
    ctrue = [r for r in recs if r["C1"] and r["C2"]]
    cfalse = [r for r in recs if not (r["C1"] and r["C2"])]
    by_kind = Counter((r["kind"], r["verdict"]) for r in recs)
    out = dict(file=path, parameter_points=len(recs), C_true=len(ctrue), C_false=len(cfalse),
               delta_values_checked=sum(r["states"] for r in recs), verdicts=dict(verdicts),
               by_kind={"%s/%s" % k: v for k, v in sorted(by_kind.items())},
               C_true_with_exact_zero=sum(1 for r in ctrue if r["n_zero"] > 0),
               C_true_min_positive=min((r["min_delta"] for r in ctrue if r["min_delta"] > 0), default=None))
    cex = [r for r in ctrue if r["n_neg"] > 0]
    out["counterexamples_to_ii"] = [dict(params=r["params"], first_neg=r["first_neg"],
                                         value=r.get("first_neg_exact")) for r in cex]
    # necessity closure
    unresolved = [r for r in cfalse if r["n_neg"] == 0]
    closed = []
    for r in unresolved:
        p = tuple(r["params"][k] for k in ("mu1", "mu2", "g1", "g2", "w1", "w2"))
        eb = first_edgeB_violation(p)
        n = first_B_negative(p, nmax=20000)
        print("  witness search", p, "edge-B:", eb, "edge-A bound n*:", n, flush=True)
        closed.append(dict(params=r["params"], C1=r["C1"], C2=r["C2"],
                           witness_edgeA_bound=[1, n] if n else "none with n <= 20000",
                           witness_edgeB_exact=eb))
    out["C_false_without_violation_on_domain"] = len(unresolved)
    out["necessity_witnesses_from_bound"] = closed
    # where do violations first appear (C false)
    locs = Counter()
    for r in cfalse:
        if r["first_neg"]:
            a, b = r["first_neg"]
            locs["(1,1)" if (a, b) == (1, 1) else ("edge n1<=2" if a <= 2 else ("edge n2<=2" if b <= 2 else
                                                                                 "interior"))] += 1
    out["first_violation_location_C_false"] = dict(locs)
    tight = sorted(ctrue, key=lambda r: r["min_delta"])[:10]
    out["tightest_C_true"] = [dict(params=r["params"], kind=r["kind"], min_delta=r["min_delta"], at=r["argmin"],
                                   n_zero=r["n_zero"]) for r in tight]
    json.dump(out, open(path.replace(".jsonl", "_summary.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("tightest_C_true", "necessity_witnesses_from_bound")},
                     indent=1))
    print("necessity witnesses for C-false points without a violation on the domain:")
    for w in closed:
        print("   ", w["params"], "edge-A bound:", w["witness_edgeA_bound"], "edge-B exact:", w["witness_edgeB_exact"])


if __name__ == "__main__":
    main()
