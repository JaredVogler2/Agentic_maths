#!/usr/bin/env python3
"""LP-probing proof of "no IRDCS of [1, n] has every modulus >= M" (a linear chain of exact LP-dual certificates).

The proof eliminates classes one at a time.  Let E be the set of classes eliminated so far.  Class j = (a, m) is
eliminated when the residual instance "cover [1, n] minus the points of j, using classes that avoid E, avoid the
modulus m and are disjoint from j" has no cover; the witness is either a residual point with no usable class, or an
exact Lemma-1 dual certificate (rational weights w on the residual points with value > 0; see bb_exact.py).  Then no
cover uses j, so j joins E.  The proof ends with a certificate that the instance restricted to classes outside E has
no cover.  This mirrors SCIP's root strong-branching fixings, but every step is re-checked in exact arithmetic by
probe_check.py, which shares no code with this file or with bb_exact.py.

Usage: probe_cert.py N M [--out FILE]
"""
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bb_exact import leaf_certificate  # noqa: E402  (LP solve + rational rounding; the check is independent)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int); ap.add_argument("M", type=int); ap.add_argument("--out")
    ap.add_argument("--max-rounds", type=int, default=20)
    a = ap.parse_args()
    n, M = a.n, a.M
    allcls = [(c, m) for m in range(M, n) for c in range(1, m + 1) if c + m <= n]
    P = {cl: frozenset(range(cl[0], n + 1, cl[1])) for cl in allcls}
    elim, steps = set(), []
    t0 = time.time()

    def final():
        cls = [c for c in allcls if c not in elim]
        pts = list(range(1, n + 1))
        empty = [x for x in pts if not any(x in P[c] for c in cls)]
        if empty:
            return {"leaf": "no_class_for_point", "point": empty[0]}
        w = leaf_certificate(n, pts, cls)
        return {"leaf": "exact_lp_dual", "w": w} if w else None

    for rnd in range(a.max_rounds):
        f = final()
        if f:
            break
        before = len(elim)
        for j in allcls:
            if j in elim:
                continue
            S = P[j]
            pts = [x for x in range(1, n + 1) if x not in S]
            cls = [c for c in allcls if c not in elim and c[1] != j[1] and not (P[c] & S)]
            empty = [x for x in pts if not any(x in P[c] for c in cls)]
            if empty:
                ev = {"leaf": "no_class_for_point", "point": empty[0]}
            else:
                w = leaf_certificate(n, pts, cls)
                ev = {"leaf": "exact_lp_dual", "w": w} if w else None
            if ev:
                elim.add(j)
                steps.append({"eliminate": list(j), "why": ev})
        print(f"round {rnd}: eliminated {len(elim)} of {len(allcls)} classes ({time.time() - t0:.0f} s)", flush=True)
        if len(elim) == before:
            print("no progress: probing alone does not close this instance", flush=True)
            return 1
    else:
        return 1
    print(f"PROOF: {len(steps)} eliminations + final certificate ({time.time() - t0:.0f} s)", flush=True)
    if a.out:
        Path(a.out).write_text(json.dumps({"n": n, "M": M, "claim": f"no IRDCS of [1,{n}] has every modulus >= {M}",
                                           "steps": steps, "final": f}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
