#!/usr/bin/env python3
"""P06 R1: configurable sequential (CB12-style) engine for right (n,k) trapezoids, k = 2 or 3.

State before step t (f = n - t is the new fixed value, the old one is f+1):
    Z[d][s] for d = 0..k-1 and s = d..t-1   (Z[0] = u, Z[1] = v, Z[2] = w)
Step t appends the Gog NW-SE diagonal (e_0, ..., e_{k-1}) = (Z_gog[d][t]) and modifies old entries.

A *policy* is a function  policy(state, e, f, t, ctx) -> (new_state, tag)  or raises Fail.
The engine runs t = 1..n-1 and returns the final state (a GOGAm candidate) and the tag log.

Built-in: `std_policy` (plain standard procedure), `cb12_policy` (k=2, CB12 verbatim, as a
cross-check of the engine), and `make_ga_policy(opts)` -- the family of verbatim generalisations
of CB12's (iiib)/(ivb) to k = 3 that the R1 search starts from.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402


class Fail(Exception):
    pass


def copy_state(S):
    return [list(z) for z in S]


def gt_ok_state(S, k, t, f):
    """GT conditions of the partial triangle (steps 0..t), fixed value f at d = k."""
    for d in range(k):
        z = S[d]
        for s in range(d + 1, t + 1):
            lower = S[d + 1][s] if d + 1 < k else f
            if lower > z[s] or z[s] > z[s - 1]:
                return False
    return True


def bits_of(e, k, t, f):
    """Inversion bits of the new diagonal e at step t (d = 0..k-1)."""
    out = []
    for d in range(k):
        if t < d + 1:
            out.append(0)
            continue
        up = e[d + 1] if d + 1 < k else f
        out.append(1 if e[d] == up else 0)
    return out


def std_apply(S, e, bits, k, t):
    """Subtract bits[d] from all old entries of diagonal d and append e."""
    T = copy_state(S)
    for d in range(k):
        if bits[d]:
            z = T[d]
            for s in range(d, t):
                z[s] -= 1
        if t >= d:
            T[d][t] = e[d]
    return T


def std_policy(S, e, f, t, ctx):
    k = len(S)
    b = bits_of(e, k, t, f)
    T = std_apply(S, e, b, k, t)
    if not gt_ok_state(T, k, t, f):
        raise Fail(("std", tuple(b)))
    return T, "std" + "".join(map(str, b))


def run(Zg, n, k, policy, ctx=None):
    """Zg: Gog diagonals (k lists of length n, None where undefined)."""
    S = [[None] * n for _ in range(k)]
    S[0][0] = Zg[0][0]
    log = []
    for t in range(1, n):
        f = n - t
        e = [Zg[d][t] if t >= d else None for d in range(k)]
        if ctx is not None:
            ctx["gog"] = Zg
        S, tag = policy(S, e, f, t, ctx)
        log.append(tag)
    return S, log


# -------------------------------------------------------------------------------------------
# CB12 (k = 2) as a policy (engine cross-check)
# -------------------------------------------------------------------------------------------

def cb12_policy(S, e, f, t, ctx):
    U, V = S
    a, b = e
    if a == f and b == f:
        return std_apply(S, e, [1, 1], 2, t), "i"
    if b == f < a:
        return std_apply(S, e, [0, 1], 2, t), "ii"
    if f < b == a:
        T = std_apply(S, e, [1, 0], 2, t)
        if gt_ok_state(T, 2, t, f):
            return T, "iiia"
        return std_apply(S, [a, f], [1, 1], 2, t), "iiib"
    if f < b < a:
        if t == 1 or b <= V[t - 1]:
            return std_apply(S, e, [0, 0], 2, t), "iva"
        T = std_apply(S, e, [0, 0], 2, t)
        l = max(i for i in range(1, t) if V[t - i] <= b - i)
        for s in range(t - l + 1, t + 1):
            T[1][s] = f
        T[1][t - l] = b - l
        return T, "ivb"
    raise Fail(("cb12", a, b, f))


# -------------------------------------------------------------------------------------------
# GA family: verbatim generalisations of (iiib) and (ivb) to k = 3
# -------------------------------------------------------------------------------------------

def make_ga_policy(opts):
    """opts keys:
       'lvl0_iiib' : bool   -- p0 & ~p1 & exists U[s]==V[s]  =>  p1 := 1, b := c
       'lvl1_iiib' : bool   -- p1 & ~p2 & exists V[s]==W[s]  =>  p2 := 1, c := f
       'lvl1_iiib_b' : 'keep' | 'follow'  -- when lvl1 fires and b == old c, keep b or set b := f
       'ivb_w' : bool       -- c > W[t-1] (after subtraction): CB12 cascade on W with floor f
       'ivb_v' : 'none' | 'floorW' | 'floorC'  -- b > V[t-1]: cascade on V; chain set to the new
                              W values ('floorW') or to c ('floorC'); V[t-l] := b - l
       'order' : 'lvl0first' | 'lvl1first'
    """
    lvl0 = opts.get("lvl0_iiib", True)
    lvl1 = opts.get("lvl1_iiib", True)
    lvl1_b = opts.get("lvl1_iiib_b", "keep")
    ivb_w = opts.get("ivb_w", True)
    ivb_v = opts.get("ivb_v", "floorW")
    order = opts.get("order", "lvl0first")

    def policy(S, e, f, t, ctx):
        k = 3
        U, V, W = S
        a, b, c = e
        p = bits_of(e, k, t, f)
        tags = []
        cc = c

        def do_lvl0():
            nonlocal b, p
            if lvl0 and p[0] and not p[1] and t >= 2 and any(U[s] == V[s] for s in range(1, t)):
                p[1] = 1
                b = cc
                tags.append("L0")

        def do_lvl1():
            nonlocal b, cc, p
            if lvl1 and p[1] and not p[2] and t >= 3 and any(V[s] == W[s] for s in range(2, t)):
                old_c = cc
                p[2] = 1
                cc = f
                if lvl1_b == "follow" and b == old_c:
                    b = f
                tags.append("L1")

        if order == "lvl0first":
            do_lvl0()
            do_lvl1()
        else:
            do_lvl1()
            do_lvl0()
        T = std_apply(S, [a, b, cc], p, k, t)
        # cascades (ivb analogues)
        if ivb_w and t >= 3 and T[2][t] > T[2][t - 1]:
            cw = T[2][t]
            cand = [i for i in range(1, t - 1) if T[2][t - i] <= cw - i]
            if not cand:
                raise Fail(("ivb_w_nochain", tuple(p)))
            l = max(cand)
            for s in range(t - l + 1, t + 1):
                T[2][s] = f
            T[2][t - l] = cw - l
            tags.append(f"Cw{l}")
        if ivb_v != "none" and t >= 2 and T[1][t] > T[1][t - 1]:
            bv = T[1][t]
            cand = [i for i in range(1, t) if T[1][t - i] <= bv - i]
            if not cand:
                raise Fail(("ivb_v_nochain", tuple(p)))
            l = max(cand)
            for s in range(t - l + 1, t + 1):
                if ivb_v == "floorW":
                    T[1][s] = T[2][s] if s >= 2 else f
                else:
                    T[1][s] = T[2][t] if t >= 2 else f
            T[1][t - l] = bv - l
            tags.append(f"Cv{l}")
        if not gt_ok_state(T, k, t, f):
            raise Fail(("notGT", tuple(bits_of(e, k, t, f)), tuple(tags)))
        return T, "".join(map(str, bits_of(e, k, t, f))) + ("+" + "+".join(tags) if tags else "")

    return policy


# -------------------------------------------------------------------------------------------
# evaluation harness
# -------------------------------------------------------------------------------------------

def evaluate(policy, n, k, gogam=None, keep_failures=0):
    from collections import Counter
    if gogam is None:
        gogam = core.gogam_set(n, k)
    seen = {}
    fails = Counter()
    notgogam = 0
    collisions = 0
    tags = Counter()
    fail_examples = []
    total = 0
    for d, X in core.iter_gog_gt(n, k):
        total += 1
        Zg = core.gt_to_Z(X, k)
        try:
            S, log = run(Zg, n, k, policy)
        except Fail as ex:
            fails[ex.args[0]] += 1
            if len(fail_examples) < keep_failures:
                fail_examples.append((Zg, ex.args[0]))
            continue
        key = core.Z_key(S, n, k)
        if key not in gogam:
            notgogam += 1
            continue
        if key in seen:
            collisions += 1
        else:
            seen[key] = Zg
        for tg in set(log):
            tags[tg] += 1
    ok = (len(seen) == total and not fails and not notgogam and not collisions)
    return {"n": n, "k": k, "total": total, "images_ok_distinct": len(seen), "fails": dict(fails),
            "not_gogam": notgogam, "collisions": collisions, "bijection": ok,
            "missing_gogam": len(gogam) - len(seen), "tags": dict(tags)}, fail_examples


if __name__ == "__main__":
    import json
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for n in range(3, NMAX + 1):
        r, _ = evaluate(cb12_policy, n, 2)
        print("cb12-engine", json.dumps(r), flush=True)
    for n in range(4, NMAX + 1):
        r, _ = evaluate(make_ga_policy({}), n, 3)
        print("GA-default", json.dumps(r), flush=True)
