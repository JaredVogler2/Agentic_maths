#!/usr/bin/env python3
"""Independent exact checker for probe_cert.py proofs.  Written from the definition only; imports nothing from the
repository.  Usage: probe_check.py PROOF.json[.gz]   (exit status 0 = proof valid)

Definition.  An IRDCS of [1, n] with every modulus >= M is a set of classes C(r, d) = {x in [1, n] : x = r mod d}
(M <= d <= n - 1, 1 <= r <= d, |C| >= 2, i.e. r + d <= n) with pairwise distinct moduli that partition [1, n].

Proof object: steps[k] = {"eliminate": [r, d], "why": W}, then "final": W.  Let E_k be the classes eliminated
before step k.  Step k is valid when the "residual" problem R_k has no solution: cover U = [1, n] \\ C(r, d) exactly
with classes of distinct moduli, each class (r', d') satisfying (r', d') not in E_k, d' != d, C(r', d') disjoint
from C(r, d).  (Any IRDCS containing C(r, d) would give such a cover, using only classes outside E_k by induction.)
The final step is the same with U = [1, n], no excluded modulus, and all classes outside E.
A witness W is either {"leaf": "no_class_for_point", "point": x} with x in U lying in no allowed class, or
{"leaf": "exact_lp_dual", "w": {x: "p/q"}} with weights on exactly U such that
   sum_{x in U} w(x)  >  sum_d max(0, max over allowed classes of modulus d of sum_{x in class} w(x)).
(Any exact cover by allowed classes with distinct moduli would give LHS = sum over the chosen classes <= RHS.)
"""
import gzip, json, sys
from fractions import Fraction


def classes(n, M):
    return [(r, d) for d in range(M, n) for r in range(1, d + 1) if r + d <= n]


def members(n, r, d):
    return list(range(r, n + 1, d))


def witness_ok(n, U, allowed, W):
    Uset = set(U)
    if W.get("leaf") == "no_class_for_point":
        x = W["point"]
        return x in Uset and all(x not in set(members(n, r, d)) for r, d in allowed)
    if W.get("leaf") != "exact_lp_dual":
        return False
    w = {int(k): Fraction(v) for k, v in W["w"].items()}
    if set(w) != Uset:
        return False
    best = {}
    for r, d in allowed:
        s = sum(w[x] for x in members(n, r, d))
        if d not in best or s > best[d]:
            best[d] = s
    return sum(w.values()) > sum(max(Fraction(0), v) for v in best.values())


def main(path):
    D = json.load(gzip.open(path, "rt") if path.endswith(".gz") else open(path))
    n, M = D["n"], D["M"]
    allc = classes(n, M)
    E = set()
    for k, st in enumerate(D["steps"]):
        r, d = st["eliminate"]
        if (r, d) not in set(allc) or (r, d) in E:
            print(f"step {k}: bad class {r, d}"); return 1
        S = set(members(n, r, d))
        U = [x for x in range(1, n + 1) if x not in S]
        allowed = [(r2, d2) for r2, d2 in allc
                   if (r2, d2) not in E and d2 != d and not (set(members(n, r2, d2)) & S)]
        if not witness_ok(n, U, allowed, st["why"]):
            print(f"step {k}: witness for {r, d} rejected"); return 1
        E.add((r, d))
    allowed = [c for c in allc if c not in E]
    if not witness_ok(n, list(range(1, n + 1)), allowed, D["final"]):
        print("final witness rejected"); return 1
    print(f"VALID: no IRDCS of [1,{n}] has every modulus >= {M} "
          f"({len(D['steps'])} eliminations of {len(allc)} classes + final certificate)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
