#!/usr/bin/env python3
"""R2 near-miss analysis: for a DSL program (list of op dicts), report per n
  * #objects with an invalid image, #collisions (objects whose valid image is shared),
  * the violated Gog (or Magog) condition in each invalid image: (condition, row pair,
    column counted from the right end), and
  * the Magog-side local configuration of each failing object: which adjacent pairs have a
    Bettinelli bug (first-bug positions from the right end) and the end equalities.
Usage (library): analyse(prog, ns, direction) -> dict
"""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dsl  # noqa: E402
import f1  # noqa: E402


def violations(Y, n, fam):
    out = []
    for r in range(3):
        row = Y[r]
        L = len(row)
        for s, v in enumerate(row):
            if not (1 <= v <= s + 1):
                out.append(("bound", r, L - s))
            if s and row[s - 1] > v:
                out.append(("mono", r, L - s))
    for r in range(2):
        up, lo = Y[r], Y[r + 1]
        L = len(lo)
        for s in range(L):
            if fam == 'G':
                if up[s] > lo[s]:
                    out.append(("G:le", r, L - s))
                if up[s + 1] > lo[s] + 1:
                    out.append(("G:jump", r, L - s))
            else:
                if lo[s] > up[s]:
                    out.append(("M:le", r, L - s))
    return out


def config(X, n, fam):
    """local configuration of the input object"""
    if fam == 'M':
        a, b, c = X
        j01 = next((j for j in range(1, n - 1) if b[j] > a[j - 1] + 1), None)
        j12 = next((j for j in range(1, n - 2) if c[j] > b[j - 1] + 1), None)
        return ("bug01@end-%s" % (n - 1 - j01) if j01 else "nobug01",
                "bug12@end-%s" % (n - 2 - j12) if j12 else "nobug12",
                "a_{n-1}%sa_n" % ("=" if a[n - 2] == a[n - 1] else "<"),
                "b_{n-2}%sb_{n-1}" % ("=" if b[n - 3] == b[n - 2] else "<"))
    x, y, z = X
    k01 = max(j for j in range(2, n) if y[j - 2] <= x[j])
    k12 = max(j for j in range(2, n - 1) if z[j - 2] <= y[j])
    return ("K01=end-%d" % (n - 1 - k01), "K12=end-%d" % (n - 2 - k12),
            "x_n%sy_{n-1}+1" % ("=" if x[n - 1] == y[n - 2] + 1 else "<"),
            "y_{n-1}%sz_{n-2}+1" % ("=" if y[n - 2] == z[n - 3] + 1 else "<"))


def analyse(prog, ns=(5, 6, 7), direction=0, top=12):
    src, dst = ('M', 'G') if direction == 0 else ('G', 'M')
    ok = f1.is_gog_f1 if dst == 'G' else f1.is_magog_f1
    res = {}
    for n in ns:
        imgs = {}
        invalid = 0
        viol = Counter()
        cfg_bad = Counter()
        cfg_all = Counter()
        coll_objs = 0
        objs = list(f1.gen_f1(n, 3, src))
        for X in objs:
            cf = config(X, n, src)
            cfg_all[cf] += 1
            Y = dsl.run(prog, X, n)
            if Y is None or not ok(Y, n, 3):
                invalid += 1
                cfg_bad[cf] += 1
                if Y is not None:
                    for v in set(violations(Y, n, dst)):
                        viol[v] += 1
                continue
            imgs.setdefault(Y, []).append(X)
        for Y, pre in imgs.items():
            if len(pre) > 1:
                coll_objs += len(pre)
                for X in pre:
                    cfg_bad[config(X, n, src) + ("collision",)] += 1
        good = sum(1 for Y, pre in imgs.items() if len(pre) == 1)
        res[n] = {"total": len(objs), "invalid": invalid, "objects_in_collisions": coll_objs,
                  "good (valid, unshared)": good,
                  "top_violations": [[list(k), v] for k, v in viol.most_common(top)],
                  "top_failing_configs": [[list(k), v, cfg_all.get(k[:4], 0)] for k, v in cfg_bad.most_common(top)]}
    return res


if __name__ == "__main__":
    import json
    prog = [dsl.make_op(1, 1, 2, E=3), dsl.make_op(1, 0, 1), dsl.make_op(1, 1, 2, tau=-1, E=3)]
    print(json.dumps(analyse(prog, (5, 6)), indent=1))
