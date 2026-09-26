#!/usr/bin/env python3
"""P06 R1: the partial map NAT = standard step + L0 + L1 (verbatim CB12 (iiib) analogues at levels 0/1),
failing on every other step defect.  Reports coverage |A_n| (objects on which no step fails), whether NAT is
injective on A_n, whether NAT(A_n) lies in GOGAm(n,3), and whether it is injective together with the plain
standard procedure's image of the objects it does not cover (i.e. no collision with other objects' images)."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402

K = 3


def nat_policy(S, e, f, t, ctx):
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
    raise seq3.Fail(("nat_fail", t))


def run(n):
    t0 = time.time()
    gogam = core.gogam_set(n, K)
    seen = {}
    cover = 0
    coll = 0
    notg = 0
    for d, X in core.iter_gog_gt(n, K):
        Zg = core.gt_to_Z(X, K)
        try:
            S, log = seq3.run(Zg, n, K, nat_policy)
        except seq3.Fail:
            continue
        cover += 1
        key = core.Z_key(S, n, K)
        if key not in gogam:
            notg += 1
        elif key in seen:
            coll += 1
        else:
            seen[key] = 1
    total = len(gogam)
    return {"n": n, "total": total, "covered": cover, "coverage": round(cover / total, 4),
            "images_not_in_GOGAm": notg, "collisions_within_covered": coll,
            "injective_on_covered": coll == 0, "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__" and "--inverse" not in sys.argv:
    out = []
    for n in [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "4,5,6,7").split(",")]:
        r = run(n)
        print(json.dumps(r), flush=True)
        out.append(r)
    if "--out" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)


# ------------------------------------------------------------------------------------------
# explicit inverse of NAT (CB12-style case identification from the output)
# ------------------------------------------------------------------------------------------

def nat_inverse_step(O, t, f):
    """Undo one NAT step on the output state O (steps 0..t, fixed value f).  Returns (state, e, case)
    or raises seq3.Fail.  Case identification (only from O):
      new diagonal (u',v',w'); eqUV = exists old s in [1,t-1] with U'[s] = V'[s];
                                eqVW = exists old s in [2,t-1] with V'[s] = W'[s];
      L0+L1 : u' > v' > w' = f  and eqUV and eqVW          -> e = (u', u', v'), undo (1,1,1)
      L0    : u' > v' = w'      and eqUV                    -> e = (u', u', w'), undo (1,1,[w'=f])
      L1    : v' > w' = f       and eqVW                    -> e = (u', v', v'), undo ([u'=v'],1,1)
      std   : otherwise                                      -> e = (u',v',w'), undo its own pattern."""
    U, V, W = O
    u = U[t]
    v = V[t] if t >= 1 else None
    w = W[t] if t >= 2 else None
    eqUV = t >= 2 and any(U[s] == V[s] for s in range(1, t))
    eqVW = t >= 3 and any(V[s] == W[s] for s in range(2, t))
    if t >= 3 and u > v > w == f and eqUV and eqVW:
        case, e, q = "L0+L1", [u, u, v], [1, 1, 1]
    elif t >= 2 and u > v == w and eqUV:
        case, e, q = "L0", [u, u, w], [1, 1, int(t >= 3 and w == f)]
    elif t >= 3 and v > w == f and eqVW:
        case, e, q = "L1", [u, v, v], [int(u == v), 1, 1]
    else:
        e = [u, v, w]
        q = seq3.bits_of(e, K, t, f)
        case = "S"
    S = [list(z) for z in O]
    for d in range(K):
        if q[d]:
            for s in range(d, t):
                S[d][s] += 1
        if t >= d:
            S[d][t] = None
    return S, e, case


def nat_inverse(Y, n):
    """Y: GOGAm diagonals (final state, fixed value 1).  Returns Gog diagonals Zg or raises Fail."""
    S = [list(z) for z in Y]
    Zg = [[None] * n for _ in range(K)]
    for t in range(n - 1, 0, -1):
        f = n - t
        S, e, case = nat_inverse_step(S, t, f)
        for d in range(K):
            if t >= d:
                Zg[d][t] = e[d]
    Zg[0][0] = S[0][0]
    return Zg


def verify_inverse(n):
    gogam = core.gogam_set(n, K)
    img = {}
    for d, X in core.iter_gog_gt(n, K):
        Zg = core.gt_to_Z(X, K)
        try:
            S, _ = seq3.run(Zg, n, K, nat_policy)
        except seq3.Fail:
            continue
        img[core.Z_key(S, n, K)] = Zg
    ok = sum(1 for key, Zg in img.items() if nat_inverse(core.key_to_Z(key, n, K), n) == [list(z) for z in Zg])
    # image characterisation on the GOGAm side: inverse gives a valid Gog array that maps back to Y
    charac = 0
    for key in gogam:
        Y = core.key_to_Z(key, n, K)
        try:
            Zg = nat_inverse(Y, n)
            X = core.gog_Z_to_gt(Zg, n, K)
            d = core.gt_to_gog(X, n, K)
            good = core.gm.is_gog_trapezoid(d, n, K) and core.gog_to_gt(d, n, K) == X
            if good:
                S, _ = seq3.run(core.gt_to_Z(X, K), n, K, nat_policy)
                good = core.Z_key(S, n, K) == key
        except (seq3.Fail, TypeError, IndexError):
            good = False
        charac += good
    return {"n": n, "image_size": len(img), "inverse_correct_on_image": ok,
            "gogam_elements_recognised_as_image": charac,
            "image_characterised_by_inverse": charac == len(img)}


if __name__ == "__main__" and "--inverse" in sys.argv:
    res = []
    for n in [int(x) for x in sys.argv[1].split(",")]:
        r = run(n)
        r.update(verify_inverse(n))
        print(json.dumps(r), flush=True)
        res.append(r)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(res, open(os.path.join(here, "..", "..", "..", "..", "results", "P06", "synth", "r1",
                                     "nat_partial.json"), "w"), indent=1)
