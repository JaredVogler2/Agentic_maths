#!/usr/bin/env python3
"""P06 R1: candidate sequential policy "GB" for right (n,3) trapezoids (EXPERIMENTAL).

Step t (fixed value f = n - t), state T = (U, V, W) with old fixed value f+1, Gog diagonal
e = (a, b, c), inversion bits p = ([a=b], [b=c], [c=f]):

  (S)   standard step if its output is GT;
  (L0)  if p0 & ~p1 & exists s in [1,t-1]: U[s] = V[s]:  p1 := 1, b := c        (CB12 (iiib) at level 0)
  (L1)  if p1 & ~p2 & exists s in [2,t-1]: V[s] = W[s]:  p2 := 1, c := f        (CB12 (iiib) at level 1)
        -> standard step with the modified (p, e) if GT;
  (R*)  if L1 fired and the only violation is V[t] > V[t-1]:
          U[0..t-2] += 2 - p0,  U[t-1] -= p0,  U[t] = a
          V[1..t-2] -= 1,       V[t-1] kept,   V[t] = b (after L0)
          W[2..t-1] -= dW with dW = [exists s in [2,t-2]: V[s] = W[s]],  W[t] = f
  (Cv)  otherwise, if the only violation is V[t] > V[t-1]: CB12 (ivb) cascade on V with floor c
  (Cw)  if the only violation is W[t] > W[t-1]: CB12 (ivb) cascade on W with floor f
Anything else -> Fail (recorded).

This file is an exploration harness; rule variants are selected by flags.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402

K = 3


def violations(O, t, f):
    out = []
    for d in range(K):
        for s in range(d + 1, t + 1):
            lower = O[d + 1][s] if d + 1 < K else f
            if lower > O[d][s]:
                out.append(("A", d, t - s))
            if O[d][s] > O[d][s - 1]:
                out.append(("B", d, t - s))
    return out


def cascade(z, t, lo, floor):
    bval = z[t]
    cand = [i for i in range(1, t - lo + 1) if z[t - i] <= bval - i]
    if not cand:
        return False
    l = max(cand)
    for s in range(t - l + 1, t + 1):
        z[s] = floor
    z[t - l] = bval - l
    return True


def make_gb(flags=None):
    flags = dict(flags or {})
    use_rstar = flags.get("rstar", True)

    def policy(S, e, f, t, ctx):
        U, V, W = S
        a, b, c = e
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(S, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            return O, "S"
        q = list(p)
        b2, c2 = b, c
        tags = []
        if q[0] and not q[1] and t >= 2 and any(U[s] == V[s] for s in range(1, t)):
            q[1] = 1
            b2 = c
            tags.append("L0")
        if q[1] and not q[2] and t >= 3 and any(V[s] == W[s] for s in range(2, t)):
            q[2] = 1
            c2 = f
            tags.append("L1")
        if tags:
            O = seq3.std_apply(S, [a, b2, c2], q, K, t)
            if seq3.gt_ok_state(O, K, t, f):
                return O, "+".join(tags)
        viol = violations(O, t, f)
        vset = {v[:2] + (v[2],) for v in viol}
        if use_rstar and "L1" in tags and vset == {("B", 1, 0)}:
            R = [list(z) for z in S]
            nn = t + f  # = n
            sigma = (nn - 1) - (U[0] - U[t - 1] + V[t - 1])   # slack of (I1) at s = t-1
            rho = nn - U[0]                                   # slack of (I0)
            mode = flags.get("mode", "R4")
            if mode == "R4":
                shift = min(sigma, rho + q[0])
            elif mode == "sigma":
                shift = sigma
            else:
                shift = 2
            for s in range(0, t - 1):
                R[0][s] += shift - q[0]
            R[0][t - 1] -= q[0]
            R[0][t] = a
            for s in range(1, t - 1):
                R[1][s] -= 1
            if mode == "R4":
                R[1][t - 1] = V[t - 1] + sigma - shift
            R[1][t] = b2
            dW = int(any(V[s] == W[s] for s in range(2, t - 1)))
            for s in range(2, t):
                R[2][s] -= dW
            R[2][t] = f
            if seq3.gt_ok_state(R, K, t, f):
                return R, "+".join(tags) + "+R*"
            raise seq3.Fail(("R*notGT", tuple(p), tuple(tags)))
        if vset == {("B", 1, 0)}:
            R = [list(z) for z in O]
            if cascade(R[1], t, 1, R[2][t] if t >= 2 else f) and seq3.gt_ok_state(R, K, t, f):
                return R, "+".join(tags) + "+Cv"
            raise seq3.Fail(("Cv_fail", tuple(p), tuple(tags)))
        if vset == {("B", 2, 0)}:
            R = [list(z) for z in O]
            if cascade(R[2], t, 2, f) and seq3.gt_ok_state(R, K, t, f):
                return R, "+".join(tags) + "+Cw"
            raise seq3.Fail(("Cw_fail", tuple(p), tuple(tags)))
        raise seq3.Fail(("unhandled", tuple(p), tuple(tags), tuple(sorted(vset))))

    return policy


def evaluate(pol, n):
    gogam = core.gogam_set(n, K)
    seen = {}
    fails = Counter()
    notg = 0
    coll = Counter()
    tags = Counter()
    for d, X in core.iter_gog_gt(n, K):
        Zg = core.gt_to_Z(X, K)
        try:
            S, log = seq3.run(Zg, n, K, pol)
        except seq3.Fail as ex:
            fails[str(ex.args[0])] += 1
            continue
        key = core.Z_key(S, n, K)
        if key not in gogam:
            notg += 1
            continue
        if key in seen:
            coll[(seen[key][1][-1], log[-1])] += 1
            continue
        seen[key] = (Zg, log)
        for tg in set(log):
            tags[tg] += 1
    return {"n": n, "bijection": len(seen) == len(gogam) and not fails and not notg and not coll,
            "distinct_valid": len(seen), "total": len(gogam), "fails": dict(fails), "not_gogam": notg,
            "collisions": {str(k): v for k, v in coll.most_common(8)}, "tags": dict(tags)}


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for n in range(4, N + 1):
        print(json.dumps(evaluate(make_gb(), n)), flush=True)
