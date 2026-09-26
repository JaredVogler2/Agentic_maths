#!/usr/bin/env python3
"""P06 / R8 step 1: Bettinelli's (n,2) bijection is in the transducer class T(dir, q, w, P).

Hand derivation (research/P06_SYNTH_R8.md sec. 2).  F1, k = 2; Magog rows a = x1 (length n),
b = x2 (length n-1); Gog rows x = y1 (length n), y = y2 (length n-1).  Bettinelli's Phi in F1
(src/p06/synth/r2/f1.py, bett_phi_f1): a bug is s in [1, n-2] with b_{s+1} > a_s + 1.

FORWARD  Phi : Magog -> Gog, T(LR, q=3, w=1, P_F), P_F = {bug, lt, last2, last1}:
  bug   = x2[s+1] - x1[s] >= 2       (Bettinelli's bug; False at s >= n-1 by the sentinel)
  lt    = x1[s+1] - x1[s] >= 1       (a_s < a_{s+1})
  last2 = s == n-1                   (last entry of row 2)
  last1 = s == n                     (last entry of row 1)
  state A (0, before the first bug):
     s <= n-2, bug       : y1 = x2[s],   y2 = x1[s+1]-1  -> B
     s <= n-2, not bug   : y1 = x2[s],   y2 = x1[s]      -> A      (the two rows are swapped)
     s = n-1,  lt        : y1 = x2[s],   y2 = x1[s+1]-1  -> B      (Bettinelli case 2 = bug at n-1)
     s = n-1,  not lt    : y1 = x2[s],   y2 = x1[s]      -> A      (case 3)
     s = n               : y1 = x1[s]+1                  -> A      (case 3 end rule)
  state B (1, the column after the bug):   y1 = x1[s-1],   y2 = x1[s+1]-1  -> D
  state D (2, after that):                 y1 = x2[s-1]-2, y2 = x1[s+1]-1  -> D
INVERSE  Psi : Gog -> Magog, T(RL, q=2, w=1, P_I), P_I = {kp, c3, last1, first}:
  kp    = x1[s+1] - x2[s-1] >= 0     (y_{s-1} <= x_{s+1}, Bettinelli's k := max{...})
  c3    = x1[s] - x2[s-1] == 1       (x_n = y_{n-1} + 1: case 3; it implies y_{n-2} <= x_n)
  last1 = s == n ; first = s == 1 (only needed for n = 2, where Bettinelli's max is empty)
  state N (0, k not yet found; scanning right to left):
     s = n, c3           : y1 = x1[s]-1                  -> F
     s = n, not c3       : y1 = x2[s-1]+1                -> N
     s < n, kp or first  : y1 = x1[s+1], y2 = x1[s]      -> F      (s = k)
     s < n, otherwise    : y1 = x2[s-1]+1, y2 = x1[s+1]+2 -> N     (s > k)
  state F (1, s < k):   y1 = x2[s], y2 = x1[s]           -> F
Checked against bett_phi_f1 / bett_psi_f1 of src/p06/synth/r2/f1.py (read-only import).
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src", "p06", "synth", "r2"))
import tcore as T  # noqa: E402
import f1 as r2f1  # noqa: E402  (read-only)

RULES = T.all_rules(2, 1)          # [r, d, cst], r in {0,1}, d in {-1,0,1}, cst in [-2,2]


def R(r, d, cst):
    return RULES.index([r, d, cst])


def bits(*b):
    return "".join("1" if x else "0" for x in b)


def forward_spec() -> dict:
    preds = [["cmp", 0, 0, 1, 1, 2], ["cmp", 0, 0, 0, 1, 1], ["lastrow", 1], ["lastrow", 0]]
    table = {}
    swap = [R(1, 0, 0), R(0, 0, 0)]
    tobug = [R(1, 0, 0), R(0, 1, -1)]
    for bug, lt, l2, l1 in itertools.product((0, 1), repeat=4):
        key = bits(bug, lt, l2, l1)
        if l1:
            table["0|" + key] = [0, [R(0, 0, 1), R(0, 0, 0)]]
        elif l2:
            table["0|" + key] = [1, tobug] if lt else [0, swap]
        else:
            table["0|" + key] = [1, tobug] if bug else [0, swap]
        table["1|" + key] = [2, [R(0, -1, 0), R(0, 1, -1)]]
        table["2|" + key] = [2, [R(1, -1, -2), R(0, 1, -1)]]
    return {"k": 2, "dir": "LR", "q": 3, "w": 1, "preds": preds, "keyidx": [0, 1, 2, 3],
            "rules": RULES, "table": table, "src": "magog", "tgt": "gog",
            "name": "Bettinelli Phi (hand-derived transducer form)"}


def inverse_spec() -> dict:
    preds = [["cmp", 1, -1, 0, 1, 0], ["eqd", 1, -1, 0, 0, 1], ["lastrow", 0], ["first"]]
    table = {}
    for kp, c3, l1, fi in itertools.product((0, 1), repeat=4):
        key = bits(kp, c3, l1, fi)
        if l1:
            table["0|" + key] = [1, [R(0, 0, -1), R(0, 0, 0)]] if c3 else [0, [R(1, -1, 1), R(0, 0, 0)]]
        else:
            table["0|" + key] = [1, [R(0, 1, 0), R(0, 0, 0)]] if (kp or fi) else [0, [R(1, -1, 1), R(0, 1, 2)]]
        table["1|" + key] = [1, [R(1, 0, 0), R(0, 0, 0)]]
    return {"k": 2, "dir": "RL", "q": 2, "w": 1, "preds": preds, "keyidx": [0, 1, 2, 3],
            "rules": RULES, "table": table, "src": "gog", "tgt": "magog",
            "name": "Bettinelli Psi (hand-derived transducer form)"}


def main(nmax: int = 8, out: str = None):
    F = T.Transducer(forward_spec())
    I = T.Transducer(inverse_spec())
    rows = []
    for n in range(2, nmax + 1):
        mg = T.objects("magog", n, 2)
        agreeF = agreeI = rt = 0
        used_f, used_i = set(), set()
        for X in mg:
            Y, why, tr = F.run(X, n, trace=True)
            assert Y is not None, (n, X, why)
            for (c, st, key) in tr:
                used_f.add((st, key))
            x, y, _ = r2f1.bett_phi_f1(X[0], X[1])
            if n >= 3:
                agreeF += (Y == (x, y))
            else:
                agreeF += T.is_gog_f1(Y, n, 2)
            Z, why2, tr2 = I.run(Y, n, trace=True)
            assert Z is not None, (n, Y, why2)
            for (c, st, key) in tr2:
                used_i.add((st, key))
            if n >= 3:
                a, b, _ = r2f1.bett_psi_f1(Y[0], Y[1])
                agreeI += (Z == (a, b))
            else:
                agreeI += 1
            rt += (Z == X)
        repF = T.evaluate(F, n, 2)
        repI = T.evaluate(I, n, 2)
        row = {"n": n, "count": len(mg), "forward_equals_bett_phi_f1": agreeF, "inverse_equals_bett_psi_f1": agreeI,
               "psi_phi_identity": rt, "forward_bijective": repF["ok"], "inverse_bijective": repI["ok"],
               "cells_used_forward": len(used_f), "cells_used_inverse": len(used_i)}
        print(json.dumps(row), flush=True)
        rows.append(row)
        assert agreeF == agreeI == rt == len(mg) and repF["ok"] and repI["ok"]
    res = {"forward": forward_spec(), "inverse": inverse_spec(),
           "forward_sha256": F.sha256(), "inverse_sha256": I.sha256(), "rows": rows,
           "forward_text": F.describe(), "inverse_text": I.describe()}
    if out:
        with open(out, "w") as f:
            json.dump(res, f, indent=1)
    return res


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2] if len(sys.argv) > 2 else None)
