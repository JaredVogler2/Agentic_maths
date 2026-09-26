#!/usr/bin/env python3
"""R2 DSL: Python reference semantics of the tail-swap ops executed by r2eng.c, alphabet
generation (with description-length costs), and a C-vs-Python cross-check.

An op is a dict with fields
  kind (1 = F / Phi-type, 2 = B / Psi-type), i, j (positions, i<j, d=j-i boxes move),
  al, de (conflict predicate), tau, tau2 (moved boxes), sP, sQ (tail shifts), E (end rule),
  bc, bo, bv, atau, asP, asQ (optional branch on the third row at the conflict), cost, id.
Semantics: see the header of r2eng.c (identical; cross-checked by `python3 dsl.py check`).
"""
import itertools
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402

FIELDS = ["kind", "i", "j", "al", "de", "tau", "tau2", "sP", "sQ", "E", "bc", "bo", "bv",
          "atau", "asP", "asQ", "cost", "id", "km", "ko"]

# Bettinelli defaults (F: Phi, B: Psi); for the 2-box (0,2) op the defaults are the
# "two Bettinelli steps" guess al=2, de=2, sP=-2, sQ=-4 (the search varies them).
DEFAULT = {
    (1, 1): dict(al=1, de=1, tau=0, tau2=0, sP=-1, sQ=-2, E=0),
    (2, 1): dict(al=1, de=0, tau=0, tau2=0, sP=-1, sQ=-2, E=0),
    (1, 2): dict(al=2, de=2, tau=0, tau2=0, sP=-2, sQ=-4, E=1),
    (2, 2): dict(al=2, de=0, tau=0, tau2=0, sP=-2, sQ=-4, E=1),
}


def make_op(kind, i, j, **kw):
    d = j - i
    o = dict(kind=kind, i=i, j=j, bc=0, bo=0, bv=0, atau=0, asP=0, asQ=0, cost=0, id=-1, km=0, ko=0)
    o.update(DEFAULT[(kind, d)])
    o.update(kw)
    return o


def op_line(o):
    return " ".join(str(int(o[f])) for f in FIELDS)


def apply(o, S, n, kreg=0):
    """Reference semantics.  S = tuple of 3 row tuples, kreg = conflict register.
    Returns (new state or None if out of window, new register)."""
    if o["kind"] == 3:
        r = o["i"]
        L = len(S[r])
        if kreg > 0:
            start = kreg + o["ko"]
        elif o["E"] == 1:
            start = L
        else:
            return S, kreg
        start = max(start, 1)
        row = list(S[r])
        for s_ in range(start, L + 1):
            row[s_ - 1] += o["tau"]
        if any(v < -8 or v > 23 for v in row):
            return None, kreg
        R = list(S)
        R[r] = tuple(row)
        return tuple(R), kreg
    i, j = o["i"], o["j"]
    d, h = j - i, 3 - i - j
    P = (None,) + tuple(S[i])
    Q = (None,) + tuple(S[j])
    p, q = len(P) - 1, len(Q) - 1
    tau, sP, sQ = o["tau"], o["sP"], o["sQ"]

    def branch(k):
        nonlocal tau, sP, sQ
        if not o["bc"]:
            return
        Lh = len(S[h])
        idx = min(max(k + o["bo"], 1), Lh)
        hv = S[h][idx - 1]
        kk = min(k, q)
        c = {1: hv <= P[k] + o["bv"], 2: hv <= Q[kk] + o["bv"],
             3: hv >= P[k] + o["bv"], 4: hv >= Q[kk] + o["bv"]}[o["bc"]]
        if c:
            tau, sP, sQ = o["atau"], o["asP"], o["asQ"]

    if o["kind"] == 1:
        k = 0
        if o["km"] == 1:
            if kreg > 0:
                k = min(max(kreg + o["ko"], 1), q)
        else:
            for t in range(1, min(p, q - o["al"]) + 1):
                if Q[t + o["al"]] > P[t] + o["de"]:
                    k = t
                    break
            if o["km"] == 2:
                for pr in (0, 1):
                    up, lo = S[pr], S[pr + 1]
                    for t in range(1, len(lo)):
                        if k and t >= k:
                            break
                        if lo[t] > up[t - 1] + 1:
                            k = t
                            break
                k = min(k, q) if k else 0
        app = -1
        if not k:
            E = o["E"]
            if E == 0:
                if P[p - 1] < P[p]:
                    k = q
                else:
                    app = 1
            elif E == 1:
                k = q
            elif E == 2:
                app = 1
            else:
                app = 0
        kreg = 0 if app >= 0 else k
        if app >= 0:
            A = list(Q[1:]) + [P[s] + app for s in range(p - d + 1, p + 1)]
            B = list(P[1:p - d + 1])
        else:
            branch(k)
            A = list(Q[1:k + 1]) + [P[k] + tau] + ([P[k + 1] + o["tau2"]] if d == 2 else []) + \
                [Q[s] + sQ for s in range(k + 1, q + 1)]
            B = list(P[1:k]) + [P[s] + sP for s in range(k + d, p + 1)]
    else:
        k = 0
        tmax = min(q + 1, p - max(o["al"], d))
        if o["km"] == 1 and kreg > 0:
            k = min(max(kreg + o["ko"], 1), tmax)
        else:
            for t in range(tmax, 1, -1):
                if Q[t - 1] <= P[t + o["al"]] + o["de"]:
                    k = t
                    break
        if not k:
            k = 1
        kreg = k
        unapp = False
        if k == q:
            if o["E"] == 0:
                unapp = not (P[p] <= Q[q])
            elif o["E"] == 2:
                unapp = True
        if unapp:
            A = list(Q[1:]) + [P[s] - 1 for s in range(p - d + 1, p + 1)]
            B = list(P[1:p - d + 1])
        else:
            branch(k)
            A = list(Q[1:k]) + [P[k + 1] - tau] + ([P[k + 2] - o["tau2"]] if d == 2 else []) + \
                [Q[s] - sP for s in range(k, q + 1)]
            B = list(P[1:k + 1]) + [P[s] - sQ for s in range(k + d + 1, p + 1)]
    assert len(A) == p and len(B) == q, (o, S)
    if any(v < -8 or v > 23 for v in A + B):
        return None, kreg
    R = list(S)
    R[i] = tuple(A)
    R[j] = tuple(B)
    return tuple(R), kreg


def run(prog, S, n):
    kreg = 0
    for o in prog:
        S, kreg = apply(o, S, n, kreg)
        if S is None:
            return None
    return S


def stats(prog, n, direction=0, m=0):
    src, dst = ('M', 'G') if direction == 0 else ('G', 'M')
    ok = f1.is_gog_f1 if dst == 'G' else f1.is_magog_f1
    seen = set()
    tot = valid = coll = 0
    for X in f1.gen_f1(n, 3, src, m):
        tot += 1
        Y = run(prog, X, n)
        if Y is None or not ok(Y, n, 3, m):
            continue
        valid += 1
        if Y in seen:
            coll += 1
        seen.add(Y)
    return dict(total=tot, valid=valid, distinct_valid=len(seen), collisions=coll)


# ---------------------------------------------------------------------------------------
# alphabets
# ---------------------------------------------------------------------------------------

def alphabet(kinds=(1,), pairs=((0, 1), (1, 2), (0, 2)), maxdev=None):
    """All ops over the given parameter ranges; cost = 1 + #(fields differing from the default)."""
    R = {
        1: dict(al=(1,), de=(0, 1, 2), tau=(-1, 0, 1), tau2=(0,), sP=(-2, -1, 0), sQ=(-3, -2, -1, 0), E=(0, 1, 2, 3)),
        2: dict(al=(2,), de=(1, 2, 3), tau=(-1, 0, 1), tau2=(-1, 0, 1), sP=(-3, -2, -1), sQ=(-5, -4, -3, -2), E=(0, 1, 2, 3)),
    }
    RB = {
        1: dict(al=(1,), de=(-1, 0, 1), tau=(-1, 0, 1), tau2=(0,), sP=(-2, -1, 0), sQ=(-3, -2, -1, 0), E=(0, 1, 2)),
        2: dict(al=(2,), de=(-1, 0, 1), tau=(-1, 0, 1), tau2=(-1, 0, 1), sP=(-3, -2, -1), sQ=(-5, -4, -3, -2), E=(0, 1, 2)),
    }
    ops = []
    for kind in kinds:
        for (i, j) in pairs:
            d = j - i
            rg = (R if kind == 1 else RB)[d]
            base = DEFAULT[(kind, d)]
            names = list(rg)
            for vals in itertools.product(*(rg[nm] for nm in names)):
                kw = dict(zip(names, vals))
                dev = sum(1 for nm in names if kw[nm] != base[nm])
                if maxdev is not None and dev > maxdev:
                    continue
                o = make_op(kind, i, j, **kw)
                o["cost"] = 1 + dev
                ops.append(o)
    for t, o in enumerate(ops):
        o["id"] = t
    return ops


def shift_op(row, eps, ko, E=0, cost=1):
    return dict(kind=3, i=row, j=row, al=0, de=0, tau=eps, tau2=0, sP=0, sQ=0, E=E, bc=0, bo=0, bv=0,
                atau=0, asP=0, asQ=0, cost=cost, id=-1, km=1, ko=ko)


def describe(o):
    if o["kind"] == 3:
        return "S%d(%+d from k%+d%s)" % (o["i"], o["tau"], o["ko"], ", end:last" if o["E"] == 1 else "")
    kd = "F" if o["kind"] == 1 else "B"
    base = DEFAULT[(o["kind"], o["j"] - o["i"])]
    devs = [f"{nm}={o[nm]}" for nm in ("al", "de", "tau", "tau2", "sP", "sQ", "E") if o[nm] != base[nm]]
    s = f"{kd}{o['i']}{o['j']}" + ("(" + ",".join(devs) + ")" if devs else "")
    if o["bc"]:
        s += f"[if bc{o['bc']}(bo={o['bo']},bv={o['bv']}): tau={o['atau']},sP={o['asP']},sQ={o['asQ']}]"
    if o.get("km"):
        s += "{k=prev%+d}" % o["ko"] if o["km"] == 1 else "{k=global}"
    return s


ENGINE = os.path.join(os.environ.get("R2_SCRATCH", "/tmp"), "r2eng")


def c_eval(prog, n, direction=0, m=0, engine=None):
    engine = engine or ENGINE
    inp = "\n".join(op_line(o) for o in prog) + "\n"
    out = subprocess.run([engine, "eval", str(direction), str(n), str(m)], input=inp,
                         capture_output=True, text=True, check=True).stdout
    import json
    return json.loads(out)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "check":
    # cross-check C engine vs Python reference on random programs
    engine = sys.argv[2]
    rnd = random.Random(20260926)
    ops = alphabet(kinds=(1, 2))
    bett = [o for o in ops if o["cost"] == 1]
    nchk = 0
    progs = [[make_op(1, 0, 1), make_op(1, 1, 2), make_op(1, 0, 1)],
             [make_op(1, 1, 2), make_op(1, 0, 1), make_op(1, 1, 2)]]
    for _ in range(300):
        L = rnd.randint(1, 3)
        progs.append([rnd.choice(ops) for _ in range(L)])
    for prog in progs:
        for n in (4, 5):
            for direction in (0, 1):
                a = stats(prog, n, direction)
                b = c_eval(prog, n, direction, engine=engine)
                for key in ("total", "valid", "distinct_valid", "collisions"):
                    assert a[key] == b[key], (key, a, b, [describe(o) for o in prog])
                nchk += 1
    # conflict-register ops
    for _ in range(300):
        prog = []
        for _ in range(rnd.randint(2, 3)):
            o = dict(rnd.choice(ops))
            o.update(km=rnd.choice((0, 1, 1, 2)) if o["kind"] == 1 else rnd.choice((0, 1)), ko=rnd.randint(-1, 1))
            prog.append(o)
        for n in (4, 5):
            for direction in (0, 1):
                a = stats(prog, n, direction)
                b = c_eval(prog, n, direction, engine=engine)
                for key in ("total", "valid", "distinct_valid", "collisions"):
                    assert a[key] == b[key], (key, a, b, [describe(x) for x in prog])
                nchk += 1
    # shift ops mixed in
    for _ in range(200):
        prog = []
        for _ in range(rnd.randint(2, 4)):
            if rnd.random() < 0.4:
                prog.append(shift_op(rnd.randint(0, 2), rnd.choice((-1, 1)), rnd.randint(-1, 2), rnd.randint(0, 1)))
            else:
                o = dict(rnd.choice(ops))
                o.update(km=rnd.choice((0, 1, 2)) if o["kind"] == 1 else rnd.choice((0, 1)), ko=rnd.randint(-1, 1))
                prog.append(o)
        for n in (4, 5):
            for direction in (0, 1):
                a = stats(prog, n, direction)
                b = c_eval(prog, n, direction, engine=engine)
                for key in ("total", "valid", "distinct_valid", "collisions"):
                    assert a[key] == b[key], (key, a, b, [describe(x) for x in prog])
                nchk += 1
    # branch ops
    for _ in range(200):
        o = dict(rnd.choice(ops))
        o.update(bc=rnd.randint(1, 4), bo=rnd.randint(-1, 1), bv=rnd.randint(-1, 1),
                 atau=rnd.randint(-1, 1), asP=rnd.randint(-2, 0), asQ=rnd.randint(-3, 0))
        prog = [o, rnd.choice(ops)]
        for n in (4, 5):
            a = stats(prog, n, 0)
            b = c_eval(prog, n, 0, engine=engine)
            for key in ("total", "valid", "distinct_valid", "collisions"):
                assert a[key] == b[key], (key, a, b, [describe(x) for x in prog])
            nchk += 1
    print("C engine == Python reference on", nchk, "(program, n, direction) cases")
