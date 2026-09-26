#!/usr/bin/env python3
"""P06 / R8 core: frame F1, the column-transducer model class T(dir, q, w, P), and its evaluator.

Frame F1 (research/P06_TECHNIQUES.md sec. 1; fact (a) of the R8 task), 0-based indices:
  Gog:    x[r][c] = d_{c+1, r+1} - r        (r = 0..k-1, c = 0..n-1-r)
  Magog:  x[r][c] = c_{r+1, c+1}
Both families: k rows, row r has n - r entries, 1 <= x[r][c] <= c + 1, rows weakly increasing.
  Magog:  x[r+1][c] <= x[r][c]
  Gog:    x[r][c] <= x[r+1][c]   and   x[r][c+1] <= x[r+1][c] + 1
Column c has min(k, n - c) entries in both families.

Model class T(dir, q, w, P) (R8 task statement):
  * the transducer reads the input columns in direction dir ('LR': c = 0..n-1, 'RL': c = n-1..0);
  * state in {0..q-1}, initial state 0;
  * at column c it sees the window x[r][c+d], all rows r, d in [-w, w]; cells outside the shape are
    the sentinel None;
  * it evaluates a fixed predicate library P (specs below); a predicate that reads a sentinel cell is
    False (except 'ex', which tests existence);
  * the key is the vector of the predicates listed in `keyidx` (all of P in 'full' mode, or a subset
    chosen by the synthesiser in 'select' mode);
  * table[(state, key)] = (next_state, rules), rules[r] = index of an output rule (r', d, cst) for
    output row r, meaning y[r][c] = x[r'][c+d] + cst.  Only the rows present in column c are used.
  * optional spec["defaults"][state] = (next_state, rules): used for every (state, key) cell that the
    table does not list (the Occam form produced by the exception-minimising synthesiser);
  * the map is undefined on an object if a (state, key) cell is missing from the table and there is no
    default, or a rule reads a sentinel, or a value leaves [1, c+1].

Predicate specs (JSON lists):
  ["cmp", r1, d1, r2, d2, t]  x[r2][c+d2] - x[r1][c+d1] >= t
  ["eqd", r1, d1, r2, d2, t]  x[r2][c+d2] - x[r1][c+d1] == t
  ["max", r, d]               x[r][c+d] == c+d+1   (entry at its upper bound s)
  ["one", r, d]               x[r][c+d] == 1
  ["ex", r, d]                cell (r, c+d) is inside the shape
  ["first"]                   c == 0
  ["lastk"]                   c >= n - k           (one of the last k columns)
  ["lastrow", r]              c == n - 1 - r       (last entry of row r)
Nothing here is a bijection claim.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from typing import Dict, List, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, os.path.join(ROOT, "src"))
from p06 import gogmagog as gm  # noqa: E402  (read-only use of the foundation module)

Row = Tuple[int, ...]
Obj = Tuple[Row, ...]


# ------------------------------------------------------------------------------------------------
# conversions canonical <-> F1 (written from the frame statement; cross-checked in selftest())
# ------------------------------------------------------------------------------------------------

def gog_to_f1(d, n: int, k: int) -> Obj:
    return tuple(tuple(d[c][r] - r for c in range(n - r)) for r in range(k))


def f1_to_gog(X, n: int, k: int) -> Obj:
    return tuple(tuple(X[r][c] + r for r in range(min(k, n - c))) for c in range(n))


def magog_to_f1(cc, n: int = 0, k: int = 0) -> Obj:
    return tuple(tuple(row) for row in cc)


def f1_to_magog(X, n: int = 0, k: int = 0) -> Obj:
    return tuple(tuple(row) for row in X)


def to_f1(fam: str, obj, n: int, k: int) -> Obj:
    return gog_to_f1(obj, n, k) if fam == "gog" else magog_to_f1(obj)


def from_f1(fam: str, X, n: int, k: int) -> Obj:
    return f1_to_gog(X, n, k) if fam == "gog" else f1_to_magog(X)


# ------------------------------------------------------------------------------------------------
# validators in F1 (from the frame statement)
# ------------------------------------------------------------------------------------------------

def _basic_ok(X, n, k, m=0) -> bool:
    if len(X) != k:
        return False
    for r in range(k):
        row = X[r]
        if len(row) != n - r:
            return False
        prev = 1
        for c, v in enumerate(row):
            if v is None or v < prev or v > c + 1 + m:
                return False
            prev = v
    return True


def is_magog_f1(X, n: int, k: int, m: int = 0) -> bool:
    if not _basic_ok(X, n, k, m):
        return False
    for r in range(k - 1):
        up, lo = X[r], X[r + 1]
        for c in range(n - r - 1):
            if lo[c] > up[c]:
                return False
    return True


def is_gog_f1(X, n: int, k: int, m: int = 0) -> bool:
    if not _basic_ok(X, n, k, m):
        return False
    for r in range(k - 1):
        up, lo = X[r], X[r + 1]
        for c in range(n - r - 1):
            if up[c] > lo[c] or up[c + 1] > lo[c] + 1:
                return False
    return True


def is_valid_f1(fam: str, X, n: int, k: int) -> bool:
    return is_gog_f1(X, n, k) if fam == "gog" else is_magog_f1(X, n, k)


# ------------------------------------------------------------------------------------------------
# object lists (from the foundation enumerators, converted to F1; cached)
# ------------------------------------------------------------------------------------------------

_CACHE: Dict[Tuple[str, int, int], List[Obj]] = {}


def objects(fam: str, n: int, k: int) -> List[Obj]:
    key = (fam, n, k)
    if key not in _CACHE:
        it = gm.iter_gog_trapezoids(n, k) if fam == "gog" else gm.iter_magog_trapezoids(n, k)
        _CACHE[key] = [to_f1(fam, o, n, k) for o in it]
    return _CACHE[key]


# ------------------------------------------------------------------------------------------------
# Krattenthaler statistics in F1 (fact (a))
# ------------------------------------------------------------------------------------------------

def kr_stats(fam: str, X, n: int, k: int) -> Tuple[int, int]:
    """(s, t) for Gog, (s', t') for Magog, in F1."""
    last, first = X[k - 1], X[0]
    if fam == "gog":
        s = sum(1 for c, v in enumerate(last) if v == c + 1)
        t = sum(1 for v in first if v == 1)
    else:
        s = sum(1 for v in last if v == 1)
        t = sum(1 for c, v in enumerate(first) if v == c + 1)
    return s, t


# ------------------------------------------------------------------------------------------------
# windows, predicates, rules
# ------------------------------------------------------------------------------------------------

def window(X, n: int, k: int, c: int, w: int):
    """win[r][d + w] = x[r][c+d] or None outside the shape."""
    out = []
    for r in range(k):
        row = X[r]
        L = n - r
        out.append(tuple(row[c + d] if 0 <= c + d < L else None for d in range(-w, w + 1)))
    return tuple(out)


def pred_eval(p, win, c: int, n: int, k: int, w: int) -> bool:
    t = p[0]
    if t == "cmp" or t == "eqd":
        _, r1, d1, r2, d2, cst = p
        if r1 >= k or r2 >= k:
            return False
        a = win[r1][d1 + w]
        b = win[r2][d2 + w]
        if a is None or b is None:
            return False
        return (b - a >= cst) if t == "cmp" else (b - a == cst)
    if t == "max":
        _, r, d = p
        if r >= k:
            return False
        v = win[r][d + w]
        return v is not None and v == c + d + 1
    if t == "one":
        _, r, d = p
        if r >= k:
            return False
        v = win[r][d + w]
        return v is not None and v == 1
    if t == "ex":
        _, r, d = p
        return r < k and win[r][d + w] is not None
    if t == "first":
        return c == 0
    if t == "lastk":
        return c >= n - k
    if t == "lastrow":
        return c == n - 1 - p[1]
    raise ValueError("unknown predicate %r" % (p,))


def pred_width(p) -> int:
    """largest |offset| a predicate reads (0 for position flags)."""
    t = p[0]
    if t in ("cmp", "eqd"):
        return max(abs(p[2]), abs(p[4]))
    if t in ("max", "one", "ex"):
        return abs(p[2])
    return 0


def rule_eval(rule, win, w: int, c: int = None) -> Optional[int]:
    """y = x[r][c+d] + cst.  Extended (bound-relative) sources: r = -1 is the constant 1 (the lower
    bound), r = -2 is the position s = c + 1 (the upper bound)."""
    r, d, cst = rule
    if r == -1:
        return 1 + cst
    if r == -2:
        return c + 1 + cst
    if r >= len(win):
        return None
    v = win[r][d + w]
    return None if v is None else v + cst


def pred_str(p) -> str:
    t = p[0]

    def cell(r, d):
        return "x%d[s%s]" % (r + 1, "" if d == 0 else ("%+d" % d))
    if t == "cmp":
        return "%s-%s>=%d" % (cell(p[3], p[4]), cell(p[1], p[2]), p[5])
    if t == "eqd":
        return "%s-%s==%d" % (cell(p[3], p[4]), cell(p[1], p[2]), p[5])
    if t == "max":
        return "%s==s%s" % (cell(p[1], p[2]), "" if p[2] == 0 else "%+d" % p[2])
    if t == "one":
        return "%s==1" % cell(p[1], p[2])
    if t == "ex":
        return "exists(%s)" % cell(p[1], p[2])
    if t == "first":
        return "s==1"
    if t == "lastk":
        return "s>n-k"
    if t == "lastrow":
        return "s==n-%d(last of row %d)" % (p[1], p[1] + 1)
    return str(p)


def rule_str(rule) -> str:
    r, d, cst = rule
    if r == -1:
        return "1%s" % ("" if cst == 0 else "%+d" % cst)
    if r == -2:
        return "s%s" % ("" if cst == 0 else "%+d" % cst)
    return "x%d[s%s]%s" % (r + 1, "" if d == 0 else "%+d" % d, "" if cst == 0 else "%+d" % cst)


def all_rules(k: int, w: int, cmin: int = -2, cmax: int = 2, bound_rel: bool = False) -> List[List[int]]:
    """Output-rule alphabet: sources x[r][s+d] (all rows, |d| <= w) times constants [cmin, cmax];
    with bound_rel also the sources '1' (r = -1) and 's' (r = -2)."""
    srcs = [(r, d) for r in range(k) for d in range(-w, w + 1)]
    if bound_rel:
        srcs = [(-2, 0), (-1, 0)] + srcs
    return [[r, d, cst] for (r, d) in srcs for cst in range(cmin, cmax + 1)]


# ------------------------------------------------------------------------------------------------
# the transducer (frozen, JSON-serialisable) and its evaluator
# ------------------------------------------------------------------------------------------------

class Transducer:
    """spec = {k, dir, q, w, preds, keyidx, rules, table{"state|bits": [next, [rule per row]]},
               src, tgt}"""

    def __init__(self, spec: dict):
        self.spec = spec
        self.k = spec["k"]
        self.dir = spec["dir"]
        self.q = spec["q"]
        self.w = spec["w"]
        self.preds = [tuple(p) for p in spec["preds"]]
        self.keyidx = list(spec["keyidx"])
        self.kpreds = [self.preds[i] for i in self.keyidx]
        self.rules = [tuple(r) for r in spec["rules"]]
        self.table = {}
        for key, (nxt, rl) in spec["table"].items():
            st, bits = key.split("|")
            self.table[(int(st), tuple(b == "1" for b in bits))] = (int(nxt), tuple(rl))
        self.src = spec.get("src")
        self.tgt = spec.get("tgt")
        # optional per-state default entries (Occam form): used for every (state, key) cell not listed
        self.defaults = {}
        for st, (nxt, rl) in (spec.get("defaults") or {}).items():
            self.defaults[int(st)] = (int(nxt), tuple(rl))

    def sha256(self) -> str:
        return hashlib.sha256(json.dumps(self.spec, sort_keys=True).encode()).hexdigest()

    def run(self, X, n: int, trace: bool = False):
        """Returns (Y, None) or (None, reason).  With trace, also the list of (c, state, key)."""
        k, w = self.k, self.w
        cols = range(n) if self.dir == "LR" else range(n - 1, -1, -1)
        Y = [[None] * (n - r) for r in range(k)]
        state = 0
        tr = []
        for c in cols:
            win = window(X, n, k, c, w)
            key = tuple(pred_eval(p, win, c, n, k, w) for p in self.kpreds)
            ent = self.table.get((state, key))
            if ent is None:
                ent = self.defaults.get(state)
            if trace:
                tr.append((c, state, key))
            if ent is None:
                return (None, ("undefined", c, state, key)) if not trace else (None, ("undefined", c, state, key), tr)
            nxt, rl = ent
            for r in range(min(k, n - c)):
                v = rule_eval(self.rules[rl[r]], win, w, c)
                if v is None or v < 1 or v > c + 1:
                    return (None, ("badval", c, r)) if not trace else (None, ("badval", c, r), tr)
                Y[r][c] = v
            state = nxt
        res = tuple(tuple(row) for row in Y)
        return (res, None) if not trace else (res, None, tr)

    def describe(self) -> str:
        lines = ["T(dir=%s, q=%d, w=%d), %s -> %s, key predicates:" % (self.dir, self.q, self.w, self.src, self.tgt)]
        for j, p in enumerate(self.kpreds):
            lines.append("  p%d: %s" % (j, pred_str(p)))
        for st in sorted(self.defaults):
            nxt, rl = self.defaults[st]
            lines.append("  state %d DEFAULT -> next %d, out %s" % (
                st, nxt, ", ".join("y%d=%s" % (r + 1, rule_str(self.rules[i])) for r, i in enumerate(rl))))
        for (st, key) in sorted(self.table):
            nxt, rl = self.table[(st, key)]
            lines.append("  state %d key %s -> next %d, out %s" % (
                st, "".join("1" if b else "0" for b in key), nxt,
                ", ".join("y%d=%s" % (r + 1, rule_str(self.rules[i])) for r, i in enumerate(rl))))
        return "\n".join(lines)


def evaluate(T: Transducer, n: int, k: int, want_map: bool = False):
    """Apply T to all src objects of size n; report validity/injectivity (and optionally the map)."""
    src, tgt = T.src, T.tgt
    objs = objects(src, n, k)
    seen = {}
    undefined = badval = invalid = coll = 0
    first_fail = None
    mp = {} if want_map else None
    for X in objs:
        Y, why = T.run(X, n)
        if Y is None:
            if why[0] == "undefined":
                undefined += 1
            else:
                badval += 1
            if first_fail is None:
                first_fail = {"obj": X, "why": list(map(str, why))}
            continue
        if not is_valid_f1(tgt, Y, n, k):
            invalid += 1
            if first_fail is None:
                first_fail = {"obj": X, "why": ["invalid", str(Y)]}
            continue
        if Y in seen:
            coll += 1
            if first_fail is None:
                first_fail = {"obj": X, "why": ["collision", str(Y), str(seen[Y])]}
            continue
        seen[Y] = X
        if want_map:
            mp[X] = Y
    ok = (undefined == badval == invalid == coll == 0) and len(seen) == len(objs)
    rep = {"n": n, "count": len(objs), "ok": ok, "undefined": undefined, "badval": badval,
           "invalid": invalid, "collisions": coll, "distinct_valid": len(seen)}
    if first_fail is not None:
        rep["first_fail"] = first_fail
    return (rep, mp) if want_map else rep


def selftest(N: int = 6) -> None:
    for n in range(2, N + 1):
        for k in range(1, min(n, 4) + 1):
            G = objects("gog", n, k)
            M = objects("magog", n, k)
            assert all(is_gog_f1(X, n, k) for X in G), (n, k)
            assert all(is_magog_f1(X, n, k) for X in M), (n, k)
            assert all(gm.is_gog_trapezoid(f1_to_gog(X, n, k), n, k) for X in G)
            assert all(gm.is_magog_trapezoid(f1_to_magog(X), n, k) for X in M)
            assert len(G) == len(M) == gm.count_gog_dp(n, k)
            # column shapes agree
            for X in G[:5] + M[:5]:
                for c in range(n):
                    assert sum(1 for r in range(k) if c < n - r) == min(k, n - c)
    print("tcore selftest ok, n <=", N)


if __name__ == "__main__":
    selftest(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
