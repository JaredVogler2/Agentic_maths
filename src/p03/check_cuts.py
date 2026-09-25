#!/usr/bin/env python3
"""check_cuts.py -- independent certificate checker for the P03 attachment CEGAR logs.

STATUS (2026-09-24, work in progress): written by an independent checker agent whose session ended before it
finished.  `selftest` reports 6465 checks passed and 14 failed, all in the mutation test "nosub dropped literal must
be UNSOUND" (unresolved: either the nosub validator is too lenient or the mutation expectation is wrong).  No claim
in research/P03_* relies on this checker yet.

Written from the mathematical specification and from inspection of the JSON-lines
logs only.  The search logic of attach_fast.cpp was deliberately NOT read, and no
code is shared with attach_fast / attach.py / static_attach.py.

Setting (P03, order 19)
-----------------------
A minimal counterexample G is 10-critical, K9-free and biplanar on V = {0..18}.
Hence delta(G) >= 9 and e(G) <= 102 = 6*19-12.  An independent triple is
I = {16,17,18}; B = [0,t) carries the base and W = [t,16), |W| = s = 16-t.
  * mode "fixed":     G[B] is exactly the header's fixed edges.
  * mode "universal": [0,U) is adjacent to all of B (these are the fixed edges);
                      the pairs inside F = [U,t) are variables.
Variable pairs are all pairs that are not fixed, not inside I, and (fixed mode)
not inside B.  Every other pair is a constant (present iff it is a fixed edge).

Cut literals: [1,u,v] / [-1,u,v] = edge uv present / absent;
              [2,v,k] / [-2,v,k] = deg(v) >= k / deg(v) <= k-1 (the log uses k=10).

What is checked
---------------
(1) Every cut is validated from its own witness (functions v_*).  A cut is SOUND
    when every graph falsifying its clause is excluded by a mathematical fact
    about 10-critical biplanar graphs, independently of the search.  Extra
    literals only weaken a clause; they are accepted but reported as
    non-canonical.  Survivor cuts and unknown kinds are UNJUSTIFIED and listed.
(2) The static CNF is rebuilt from the specification (min degree 9 on all 19
    vertices, e(G) <= 102, I independent, universal-mode window constraints,
    lexicographic symmetry breaking, degree indicators defined in both directions
    by totalizers), the validated cuts are added, and -- when the log's result
    line says UNSAT (or with --force) -- CaDiCaL is run with a text DRAT proof
    which drat-trim must report "s VERIFIED".  A SAT answer is decoded and the
    graph is re-checked in plain Python against every constraint and cut.
(3) `selftest` runs unit, differential, mutation and end-to-end tests.

Trust base: this file, python3's json module and drat-trim.  CaDiCaL is not
trusted (UNSAT needs drat-trim; SAT models are re-verified here).

Justification of the static symmetry breaking (all rows compared
lexicographically, first column most significant, 1 > 0, "non-increasing"):
  * W:  row(w) >= row(w+1) over columns 0..t-1 for consecutive w, w+1 in W;
  * I:  row(i) >= row(i+1) over columns 0..15 for i = 16, 17;
  * F (universal mode): row(i) >= row(i+1) over F-columns except i, i+1,
        for consecutive i, i+1 in F.
Given any solution, relabel F so that G[F] has the lexicographically largest
adjacency matrix (row-major, over F): for i < j in F the transposition (i j)
cannot increase the matrix, which forces row(i) >= row(j) over F \\ {i,j} (the
first differing row is min(i,c) for the first differing column c).  Then sort
W by rows over columns 0..t-1 (does not touch G[F]), then sort I by rows over
columns 0..15 (touches neither G[F] nor the W rows over B).  All static
constraints are invariant under Sym(F) x Sym(W) x Sym(I), and every sound cut
excludes no counterexample at all, so UNSAT of the rebuilt CNF implies that no
counterexample exists for this header.
"""

import argparse
import glob
import hashlib
import itertools
import json
import os
import random
import subprocess
import sys
import time

N = 19                     # vertices 0..18
NCOL = 9                   # colours 0..8
NBW = 16                   # |B u W|
ISET = (16, 17, 18)
DMIN = 9                   # 10-critical => min degree >= 9
EMAX = 102                 # 6*19 - 12
LOWK = 10                  # deg(v) >= 10  <=>  v is not a low vertex

FIX0, FIX1, VAR = 0, 1, 2  # pair status: constant absent / constant present / variable

TRUE = 1 << 40             # constant literals for the CNF builder (FALSE == -TRUE)
FALSE = -TRUE

# Justified header parameters (task statement) for universal mode.
UNIVERSAL_SPEC = {15: dict(U=2, fmin=41, fdeg=6, hmin=68, hmax=69),
                  16: dict(U=1, fmin=55, fdeg=7, hmin=70, hmax=75)}
# admissible e(H) = e(G[B]) windows, from e(G) >= 27 + f_9(t) + 6s - C(s,2) and e(G) <= 102
H_WINDOW = {11: (50, 55), 12: (56, 57), 15: (68, 69), 16: (70, 75)}

SCRATCH = '/tmp/claude-0/-home-user/8a5ae7dd-b755-5439-a2df-fc6cb3b8bf2c/scratchpad'
DEFAULT_CADICAL = os.environ.get('CADICAL', SCRATCH + '/sms100/cadical/build/cadical')
DEFAULT_DRATTRIM = os.environ.get('DRATTRIM', SCRATCH + '/drat-trim/drat-trim')
DEFAULT_WORKDIR = SCRATCH + '/support2/cert_checker/work'

SOUND_STATUSES = ('ok', 'noncanon')      # included in the CNF
ALL_STATUSES = ('ok', 'noncanon', 'trivial', 'UNSOUND', 'MALFORMED', 'UNJUSTIFIED')


def pair(u, v):
    return (u, v) if u < v else (v, u)


# ----------------------------------------------------------------------------------
# Log reading
# ----------------------------------------------------------------------------------

class Log:
    def __init__(self, path):
        self.path = path
        self.header = None
        self.cuts = []            # list of (line_number, dict)
        self.result = None
        self.problems = []        # fatal format problems
        self.notes = []
        self.truncated_tail = None
        with open(path, 'rb') as f:
            data = f.read()
        self.sha256 = hashlib.sha256(data).hexdigest()
        text = data.decode('utf-8', errors='replace')
        lines = text.split('\n')
        # index of the last non-empty line
        last = len(lines) - 1
        while last >= 0 and lines[last].strip() == '':
            last -= 1
        ends_with_newline = text.endswith('\n')
        for i, ln in enumerate(lines):
            if ln.strip() == '':
                continue
            try:
                obj = json.loads(ln)
            except ValueError:
                if i == last and not ends_with_newline:
                    self.truncated_tail = (i + 1, ln[:80])
                    self.notes.append('ignored truncated last line %d (%d chars)' % (i + 1, len(ln)))
                else:
                    self.problems.append('line %d: not valid JSON' % (i + 1))
                continue
            if not isinstance(obj, dict) or 'kind' not in obj:
                self.problems.append('line %d: not an object with a "kind" field' % (i + 1))
                continue
            kind = obj['kind']
            if kind == 'header':
                if self.header is None:
                    if self.cuts:
                        self.problems.append('line %d: header after cuts' % (i + 1))
                    self.header = obj
                elif obj != self.header:
                    self.problems.append('line %d: second, different header' % (i + 1))
                continue
            if kind == 'result':
                if self.result is not None:
                    self.problems.append('line %d: second result line' % (i + 1))
                self.result = obj
                self.result_line = i + 1
                continue
            if self.result is not None:
                self.notes.append('line %d: cut after the result line' % (i + 1))
            self.cuts.append((i + 1, obj))
        if self.header is None:
            self.problems.append('no header line')

    def result_status(self):
        """'UNSAT', 'SAT', other string, or None."""
        r = self.result
        if r is None:
            return None
        for key in ('status', 'result', 'answer', 'verdict'):
            if isinstance(r.get(key), str):
                return r[key].upper()
        for v in r.values():
            if isinstance(v, str) and v.upper() in ('UNSAT', 'UNSATISFIABLE'):
                return 'UNSAT'
        return 'UNKNOWN'


# ----------------------------------------------------------------------------------
# Instance (pair table) built from the header
# ----------------------------------------------------------------------------------

class Instance:
    def __init__(self, hdr):
        self.hdr = hdr
        self.fatal = []           # the header does not follow the specification
        self.assumptions = []     # header asks for more than the stated facts justify
        self.notes = []
        t, s, mode, U = hdr.get('t'), hdr.get('s'), hdr.get('mode'), hdr.get('U')
        if type(t) is not int or not (11 <= t <= 16):
            raise ValueError('header: t must be an int in 11..16')
        if s != NBW - t:
            self.fatal.append('header: s=%r but 16-t=%d' % (s, NBW - t))
        if mode not in ('fixed', 'universal'):
            raise ValueError('header: unknown mode %r' % (mode,))
        self.t, self.mode = t, mode
        self.B = list(range(t))
        self.W = list(range(t, NBW))
        fixed = set()
        for e in hdr.get('fixed_edges', []):
            if not (isinstance(e, list) and len(e) == 2 and all(type(x) is int for x in e)
                    and 0 <= e[0] < N and 0 <= e[1] < N and e[0] != e[1]):
                raise ValueError('header: bad fixed edge %r' % (e,))
            p = pair(*e)
            if p in fixed:
                self.notes.append('duplicate fixed edge %r' % (p,))
            fixed.add(p)
        self.fixed = fixed
        if mode == 'fixed':
            self.U = None
            self.F = []
            for (u, v) in fixed:
                if v >= t:
                    self.fatal.append('fixed mode: fixed edge %d-%d not inside B' % (u, v))
        else:
            if type(U) is not int or not (1 <= U < t):
                raise ValueError('header: universal mode needs 1 <= U < t')
            self.U = U
            self.F = list(range(U, t))
            expected = {(a, b) for a in range(U) for b in range(a + 1, t)}
            if fixed != expected:
                self.fatal.append('universal mode: fixed edges are not exactly [0,U) x B '
                                  '(missing %d, extra %d)' % (len(expected - fixed), len(fixed - expected)))
        st = [[FIX0] * N for _ in range(N)]
        for u in range(N):
            for v in range(u + 1, N):
                if u >= NBW and v >= NBW:
                    x = FIX0                       # I is independent
                    if (u, v) in fixed:
                        self.fatal.append('fixed edge inside I')
                elif (u, v) in fixed:
                    x = FIX1
                elif mode == 'fixed' and v < t:
                    x = FIX0                       # G[B] is exactly the fixed edges
                else:
                    x = VAR
                st[u][v] = st[v][u] = x
        self.st = st
        self.var_pairs = [(u, v) for u in range(N) for v in range(u + 1, N) if st[u][v] == VAR]
        self.vid = {p: i + 1 for i, p in enumerate(self.var_pairs)}
        self.fixdeg = [sum(1 for w in range(N) if w != v and st[v][w] == FIX1) for v in range(N)]
        self.vardeg = [sum(1 for w in range(N) if w != v and st[v][w] == VAR) for v in range(N)]
        self.nfixed = sum(1 for u in range(N) for v in range(u + 1, N) if st[u][v] == FIX1)
        self.eH_fixed = sum(1 for (u, v) in fixed if v < t)
        # --- parameters
        self.emax_header = hdr.get('emax')
        if self.emax_header != EMAX:
            (self.assumptions if (type(self.emax_header) is int and self.emax_header < EMAX)
             else self.notes).append('header emax=%r; the checker uses the specification value %d'
                                     % (self.emax_header, EMAX))
        self.alpha3 = bool(hdr.get('alpha3', 0))
        self.gallai_static = bool(hdr.get('gallai', 0))
        if self.alpha3:
            if t == 11:
                self.assumptions.append('alpha3=1 with t=11 is NOT justified (fact (c) only gives alpha=3 '
                                        'for t != 11)')
            else:
                self.assumptions.append('alpha3=1: no independent 4-set; valid only once t=11 is closed '
                                        '(fact (c))')
        if self.gallai_static:
            self.notes.append('gallai=1: static Gallai-forest clauses added (valid for 10-critical G)')
        if mode == 'universal':
            self.fmin, self.fdeg = hdr.get('fmin'), hdr.get('fdeg')
            self.hmin, self.hmax = hdr.get('hmin'), hdr.get('hmax')
            for key in ('fmin', 'fdeg', 'hmin', 'hmax'):
                if type(hdr.get(key)) is not int:
                    raise ValueError('header: %s must be an int' % key)
            spec = UNIVERSAL_SPEC.get(t)
            if spec is None:
                self.assumptions.append('universal mode with t=%d is not covered by the stated structure' % t)
            else:
                if U != spec['U']:
                    self.assumptions.append('U=%d but the stated structure gives U=%d' % (U, spec['U']))
                if self.fmin > spec['fmin']:
                    self.assumptions.append('fmin=%d > justified %d' % (self.fmin, spec['fmin']))
                if self.fdeg > spec['fdeg']:
                    self.assumptions.append('fdeg=%d > justified %d' % (self.fdeg, spec['fdeg']))
                if self.hmin > spec['hmin']:
                    self.assumptions.append('hmin=%d > justified %d' % (self.hmin, spec['hmin']))
                if self.hmax < spec['hmax']:
                    self.assumptions.append('hmax=%d < justified %d' % (self.hmax, spec['hmax']))
        else:
            lo, hi = H_WINDOW.get(t, (None, None))
            if lo is None:
                self.notes.append('t=%d is not one of the surviving orders 11,12,15,16' % t)
            elif not (lo <= self.eH_fixed <= hi):
                self.notes.append('e(H)=%d outside the admissible window %d..%d (base infeasible)'
                                  % (self.eH_fixed, lo, hi))

    # literal helpers ---------------------------------------------------------------
    def edge_lit(self, u, v):
        x = self.st[u][v]
        if x == VAR:
            return self.vid[pair(u, v)]
        return TRUE if x == FIX1 else FALSE

    def maxdeg(self, v):
        return self.fixdeg[v] + self.vardeg[v]

    def lit_key(self, lit):
        """Constant (True/False) or a variable-literal key; raises ValueError if malformed.
        Keys: (1,u,v)/(-1,u,v) with u<v; (2,v,k)/(-2,v,k)."""
        if not (isinstance(lit, list) and len(lit) == 3 and all(type(x) is int for x in lit)):
            raise ValueError('bad literal %r' % (lit,))
        sg, a, b = lit
        if sg == 1 or sg == -1:
            if not (0 <= a < N and 0 <= b < N and a != b):
                raise ValueError('bad edge literal %r' % (lit,))
            if a > b:
                a, b = b, a
            x = self.st[a][b]
            if x == VAR:
                return (sg, a, b)
            present = (x == FIX1)
            return present if sg == 1 else (not present)
        if sg == 2 or sg == -2:
            if not (0 <= a < N):
                raise ValueError('bad degree literal %r' % (lit,))
            if b <= self.fixdeg[a]:
                val = True
            elif b > self.maxdeg(a):
                val = False
            else:
                return (sg, a, b)
            return val if sg == 2 else (not val)
        raise ValueError('bad literal sign %r' % (lit,))

    def parse_clause(self, clause):
        """-> (effective key set, trivially_true, n_constant_literals, has_duplicates)."""
        if not isinstance(clause, list):
            raise ValueError('clause is not a list')
        eff = set()
        trivial = False
        nconst = 0
        dup = False
        for lit in clause:
            k = self.lit_key(lit)
            if k is True:
                trivial = True
                nconst += 1
            elif k is False:
                nconst += 1
            else:
                if k in eff:
                    dup = True
                eff.add(k)
        if not trivial:
            for k in eff:
                if k[0] == 1 and (-1, k[1], k[2]) in eff:
                    trivial = True
                    break
                if k[0] == 2 and any(k2[0] == -2 and k2[1] == k[1] and k2[2] >= k[2] for k2 in eff):
                    trivial = True
                    break
        return eff, trivial, nconst, dup


# ----------------------------------------------------------------------------------
# Cut validators.  Each returns (status, message).
# ----------------------------------------------------------------------------------

def _distinct_vertices(x, lo=0):
    return (isinstance(x, list) and all(type(v) is int and 0 <= v < N for v in x)
            and len(set(x)) == len(x) and len(x) >= lo)


def _finish(eff, required, extra_ok_msg=''):
    """Common tail: the clause must contain `required`; extra literals only weaken."""
    missing = required - eff
    if missing:
        return 'UNSOUND', 'clause lacks justified literal(s) %s' % sorted(missing)[:6]
    extra = eff - required
    if extra:
        return 'noncanon', 'extra (weakening) literal(s) %s%s' % (sorted(extra)[:6], extra_ok_msg)
    return 'ok', ''


def v_colour(inst, cut, eff):
    """A 9-colouring c that is proper on the fixed edges.  A graph falsifying the clause
    has no variable edge inside a colour class; constant-absent pairs are absent; so c is
    a proper 9-colouring of it and it is not a counterexample (chi = 10)."""
    col = cut.get('colouring')
    if not (isinstance(col, list) and len(col) == N and all(type(c) is int and 0 <= c < NCOL for c in col)):
        return 'MALFORMED', 'colouring must be 19 integers in 0..8'
    classes = {}
    for v, c in enumerate(col):
        classes.setdefault(c, []).append(v)
    st = inst.st
    required = set()
    for cls in classes.values():
        L = len(cls)
        for i in range(L):
            u = cls[i]
            row = st[u]
            for j in range(i + 1, L):
                v = cls[j]
                x = row[v]
                if x == VAR:
                    required.add((1, u, v))
                elif x == FIX1:
                    return 'UNSOUND', 'colouring improper on fixed edge %d-%d' % (u, v)
    return _finish(eff, required)


def v_k9(inst, cut, eff):
    """C is a 9-set; a graph falsifying the clause contains every pair of C (fixed or
    negated in the clause), i.e. a K9, which is not biplanar."""
    C = cut.get('C')
    if not (_distinct_vertices(C) and len(C) == 9):
        return 'MALFORMED', 'C must be 9 distinct vertices'
    required = set()
    for u, v in itertools.combinations(sorted(C), 2):
        x = inst.st[u][v]
        if x == FIX0:
            return 'UNSOUND', 'pair %d-%d of C is constantly absent' % (u, v)
        if x == VAR:
            required.add((-1, u, v))
    return _finish(eff, required)


def v_dens(inst, cut, eff):
    """|U| >= 3; a graph falsifying the clause contains the fixed edges of U and every
    negated variable pair inside U, more than 6|U|-12 edges: not biplanar (F1)."""
    Uv = cut.get('U')
    if not _distinct_vertices(Uv, 3):
        return 'MALFORMED', 'U must be >= 3 distinct vertices'
    Us = set(Uv)
    fixed_in = sum(1 for u, v in itertools.combinations(sorted(Us), 2) if inst.st[u][v] == FIX1)
    S = {k for k in eff if k[0] == -1 and k[1] in Us and k[2] in Us}
    bound = 6 * len(Us) - 12
    if fixed_in + len(S) <= bound:
        return 'UNSOUND', 'fixed %d + negated %d <= 6|U|-12 = %d' % (fixed_in, len(S), bound)
    extra = eff - S
    if extra:
        return 'noncanon', 'extra literal(s) %s' % sorted(extra)[:6]
    return 'ok', ''


def v_bip(inst, cut, eff):
    """A, B disjoint, |A|+|B| >= 3; a graph falsifying the clause has more than
    4(|A|+|B|)-8 A-B edges, a bipartite subgraph too dense for a biplanar graph (F2)."""
    A, Bv = cut.get('A'), cut.get('B')
    if not (_distinct_vertices(A) and _distinct_vertices(Bv)):
        return 'MALFORMED', 'A and B must be lists of distinct vertices'
    As, Bs = set(A), set(Bv)
    if As & Bs:
        return 'MALFORMED', 'A and B intersect'
    m = len(As) + len(Bs)
    if m < 3:
        return 'MALFORMED', '|A|+|B| < 3'
    fixed_ab = sum(1 for a in As for b in Bs if inst.st[a][b] == FIX1)
    S = {k for k in eff if k[0] == -1 and ((k[1] in As and k[2] in Bs) or (k[1] in Bs and k[2] in As))}
    bound = 4 * m - 8
    if fixed_ab + len(S) <= bound:
        return 'UNSOUND', 'fixed %d + negated %d <= 4m-8 = %d' % (fixed_ab, len(S), bound)
    extra = eff - S
    if extra:
        return 'noncanon', 'extra literal(s) %s' % sorted(extra)[:6]
    return 'ok', ''


def v_nosub(inst, cut, eff):
    """No dominated non-neighbour: in a 10-critical G, if x !~ y then N(x) is not a subset
    of N(y) (9-colour G-x and give x the colour of y).  The clause is sound iff every
    falsifying graph has x !~ y and N(x) subset of N(y): for xy we need E(x,y) in the clause
    or xy constantly absent; for each other z we need one of: E(x,z) in the clause, xz
    constantly absent, -E(y,z) in the clause, yz constantly present."""
    x, y = cut.get('x'), cut.get('y')
    if not (type(x) is int and type(y) is int and 0 <= x < N and 0 <= y < N and x != y):
        return 'MALFORMED', 'x, y must be distinct vertices'
    st = inst.st
    required = set()
    sxy = st[x][y]
    if sxy == FIX1:
        return 'UNSOUND', 'x and y are constantly adjacent'
    if sxy == VAR:
        required.add((1,) + pair(x, y))
    canonical = True
    for z in range(N):
        if z == x or z == y:
            continue
        kx = (1,) + pair(x, z)
        ky = (-1,) + pair(y, z)
        hx, hy = kx in eff, ky in eff
        sxz, syz = st[x][z], st[y][z]
        if hx and hy:
            canonical = False                 # z both "non-neighbour" and "neighbour" of x
            required.add(kx)
        elif hx:
            required.add(kx)
        elif hy:
            required.add(ky)
            if sxz == FIX0:
                canonical = False             # E(y,z) literal for a z that can never be ~x
        elif sxz == FIX0 or syz == FIX1:
            pass
        else:
            return 'UNSOUND', 'vertex z=%d is not covered (neither E(x,z) nor not-E(y,z))' % z
    extra = eff - required - {(-1,) + pair(y, z) for z in range(N) if z not in (x, y)}
    if extra:
        return 'noncanon', 'extra literal(s) %s' % sorted(extra)[:6]
    if not canonical:
        return 'noncanon', 'literal set is not of the exact E(x,y)|E(x,Z0)|~E(y,Z1) form'
    return 'ok', ''


_Q_PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def _forbidden4(mask):
    """mask over _Q_PAIRS; True iff the 4-vertex graph is C4 or a diamond (K4 - e)."""
    ne = bin(mask).count('1')
    if ne == 5:
        return True
    if ne == 4:
        deg = [0] * 4
        for b, (i, j) in enumerate(_Q_PAIRS):
            if mask >> b & 1:
                deg[i] += 1
                deg[j] += 1
        return deg == [2, 2, 2, 2]
    return False


def _pattern_mask(pat, Q):
    """Interpret the log's 'pattern' field; returns a mask over _Q_PAIRS or None."""
    try:
        if isinstance(pat, str):
            return pat.lower()
        if type(pat) is int and 0 <= pat < 64:
            return pat
        if isinstance(pat, list) and len(pat) == 6 and all(b in (0, 1) for b in pat):
            return sum(1 << i for i, b in enumerate(pat) if b)
        if isinstance(pat, list) and all(isinstance(e, list) and len(e) == 2 for e in pat):
            idx = {q: i for i, q in enumerate(Q)}
            mask = 0
            as_labels = all(e[0] in idx and e[1] in idx for e in pat)
            for e in pat:
                if as_labels:
                    i, j = idx[e[0]], idx[e[1]]
                else:
                    i, j = e
                mask |= 1 << _Q_PAIRS.index(tuple(sorted((i, j))))
            return mask
    except (ValueError, TypeError, KeyError):
        return None
    return None


def v_gallai(inst, cut, eff):
    """Gallai (1963): in a 10-critical graph the degree-9 vertices induce a Gallai forest
    (blocks complete or odd cycles), which has no induced C4 and no induced diamond.
    The clause is sound iff every falsifying graph has all four vertices of Q of degree
    <= 9 and G[Q] a C4 or a diamond.  All completions of pairs left free by the clause
    are enumerated."""
    Q = cut.get('Q')
    if not (_distinct_vertices(Q) and len(Q) == 4):
        return 'MALFORMED', 'Q must be 4 distinct vertices'
    required = set()
    canonical = True
    for v in Q:
        ks = [k for k in eff if k[0] == 2 and k[1] == v and k[2] <= LOWK]
        if ks:
            required.update(ks)
            if (2, v, LOWK) not in eff:
                canonical = False
        elif inst.maxdeg(v) <= LOWK - 1:
            pass                               # deg(v) >= 10 impossible: literal legitimately absent
        else:
            return 'UNSOUND', 'no literal forcing deg(%d) <= 9 on falsification' % v
    base, free = 0, []
    for b, (i, j) in enumerate(_Q_PAIRS):
        u, v = pair(Q[i], Q[j])
        x = inst.st[u][v]
        if x == FIX1:
            base |= 1 << b
        elif x == VAR:
            pos, neg = (1, u, v) in eff, (-1, u, v) in eff
            if pos:                            # falsified => absent
                required.add((1, u, v))
            elif neg:                          # falsified => present
                base |= 1 << b
                required.add((-1, u, v))
            else:
                free.append(b)
                canonical = False
    for bits in range(1 << len(free)):
        mask = base
        for i, b in enumerate(free):
            if bits >> i & 1:
                mask |= 1 << b
        if not _forbidden4(mask):
            return 'UNSOUND', 'a falsifying graph induces a non-forbidden pattern (mask %d) on Q' % mask
    if not free:
        pm = _pattern_mask(cut.get('pattern'), Q) if 'pattern' in cut else None
        if isinstance(pm, str):
            name = 'diamond' if bin(base).count('1') == 5 else 'c4'
            if pm.replace('-', '').replace('_', '') not in (name, 'k4e' if name == 'diamond' else name):
                canonical = False
        elif isinstance(pm, int) and pm != base:
            canonical = False
    extra = eff - required
    if extra:
        return 'noncanon', 'extra literal(s) %s' % sorted(extra)[:6]
    if not canonical:
        return 'noncanon', 'not exactly the canonical Gallai clause'
    return 'ok', ''


VALIDATORS = {'colour': v_colour, 'color': v_colour, 'k9': v_k9, 'dens': v_dens, 'bip': v_bip,
              'nosub': v_nosub, 'gallai': v_gallai}


def validate_cut(inst, cut):
    """-> (status, message, effective literal set or None)."""
    kind = cut.get('kind')
    try:
        eff, trivial, nconst, dup = inst.parse_clause(cut.get('clause'))
    except ValueError as e:
        return 'MALFORMED', str(e), None
    if kind == 'survivor':
        return 'UNJUSTIFIED', 'survivor cut (not justified by any witness)', eff
    fn = VALIDATORS.get(kind)
    if fn is None:
        return 'UNJUSTIFIED', 'unknown cut kind %r' % (kind,), eff
    if trivial:
        return 'trivial', 'clause is a tautology under the constants', eff
    status, msg = fn(inst, cut, eff)
    if status == 'ok' and (nconst or dup):
        status, msg = 'noncanon', 'constant or duplicate literals present'
    return status, msg, eff


# ----------------------------------------------------------------------------------
# CNF construction
# ----------------------------------------------------------------------------------

class CNF:
    def __init__(self, nvars=0):
        self.n = nvars
        self.clauses = []

    def new(self):
        self.n += 1
        return self.n

    def add(self, lits):
        out = []
        seen = set()
        for l in lits:
            if l == TRUE:
                return
            if l == FALSE:
                continue
            if -l in seen:
                return
            if l not in seen:
                seen.add(l)
                out.append(l)
        self.clauses.append(out)

    def dimacs(self, path, comments=()):
        with open(path, 'w') as f:
            for c in comments:
                f.write('c %s\n' % c)
            f.write('p cnf %d %d\n' % (self.n, len(self.clauses)))
            for cl in self.clauses:
                f.write(' '.join(map(str, cl)) + ' 0\n')


def totalizer(cnf, lits):
    """Unary counter: returns r with r[j] <-> (sum(lits) >= j+1), both directions."""
    if not lits:
        return []
    if len(lits) == 1:
        return [lits[0]]
    mid = len(lits) // 2
    a = totalizer(cnf, lits[:mid])
    b = totalizer(cnf, lits[mid:])
    p, q = len(a), len(b)
    r = [cnf.new() for _ in range(p + q)]
    for i in range(p + 1):
        for j in range(q + 1):
            if i + j >= 1:                     # a_i & b_j -> r_{i+j}
                cl = [r[i + j - 1]]
                if i:
                    cl.append(-a[i - 1])
                if j:
                    cl.append(-b[j - 1])
                cnf.add(cl)
            if i + j + 1 <= p + q:             # ~a_{i+1} & ~b_{j+1} -> ~r_{i+j+1}
                cl = [-r[i + j]]
                if i < p:
                    cl.append(a[i])
                if j < q:
                    cl.append(b[j])
                cnf.add(cl)
    return r


def geq_lit(outs, const, k):
    """Literal for (const + sum) >= k given totalizer outputs."""
    need = k - const
    if need <= 0:
        return TRUE
    if need > len(outs):
        return FALSE
    return outs[need - 1]


def lex_geq(cnf, a, b):
    """Encode a >=_lex b (first position most significant, 1 > 0).  e_i = 'equal so far'
    is forced upward only, which suffices (see selftest)."""
    assert len(a) == len(b)
    e = TRUE
    for i in range(len(a)):
        cnf.add([-e, a[i], -b[i]])
        if i + 1 < len(a):
            e2 = cnf.new()
            cnf.add([-e, -a[i], -b[i], e2])
            cnf.add([-e, a[i], b[i], e2])
            e = e2


def sb_rows(inst):
    """The symmetry-breaking row comparisons: (tag, x, y, columns): row(x) >= row(y)."""
    out = []
    t = inst.t
    for w in range(t, NBW - 1):
        out.append(('W', w, w + 1, list(range(t))))
    for i in (16, 17):
        out.append(('I', i, i + 1, list(range(NBW))))
    if inst.mode == 'universal':
        for i in range(inst.U, t - 1):
            out.append(('F', i, i + 1, [c for c in inst.F if c not in (i, i + 1)]))
    return out


FORBIDDEN_PATTERNS = [m for m in range(64) if _forbidden4(m)]   # 3 C4 + 6 diamonds


class Encoding:
    """Static CNF + cut clauses."""

    def __init__(self, inst):
        self.inst = inst
        cnf = CNF(len(inst.var_pairs))
        self.cnf = cnf
        E = inst.edge_lit
        # degree counters (both directions -> deg>=k literals are fully defined)
        self.deg_outs = []
        for v in range(N):
            lits = [inst.vid[pair(v, w)] for w in range(N) if w != v and inst.st[v][w] == VAR]
            outs = totalizer(cnf, lits)
            self.deg_outs.append(outs)
            cnf.add([geq_lit(outs, inst.fixdeg[v], DMIN)])                 # delta >= 9
        # total edges <= 102
        tot = totalizer(cnf, list(range(1, len(inst.var_pairs) + 1)))
        cnf.add([-geq_lit(tot, inst.nfixed, EMAX + 1)])
        # universal-mode window constraints
        if inst.mode == 'universal':
            F = inst.F
            fl = [inst.vid[p] for p in inst.var_pairs if p[0] in F and p[1] in F]
            fo = totalizer(cnf, fl)
            nB = inst.eH_fixed
            cnf.add([geq_lit(fo, nB, inst.hmin)])                            # e(G[B]) >= hmin
            cnf.add([-geq_lit(fo, nB, inst.hmax + 1)])                       # e(G[B]) <= hmax
            cnf.add([geq_lit(fo, 0, inst.fmin)])                             # e(G[F]) >= fmin
            for v in F:
                lits = [E(v, w) for w in F if w != v]
                const = sum(1 for l in lits if l == TRUE)
                outs = totalizer(cnf, [l for l in lits if l not in (TRUE, FALSE)])
                cnf.add([geq_lit(outs, const, inst.fdeg)])                  # delta(G[F]) >= fdeg
        # symmetry breaking
        for tag, x, y, cols in sb_rows(inst):
            lex_geq(cnf, [E(x, c) for c in cols], [E(y, c) for c in cols])
        # optional header facts
        if inst.alpha3:
            for Q in itertools.combinations(range(N), 4):
                cnf.add([E(u, v) for u, v in itertools.combinations(Q, 2)])
        if inst.gallai_static:
            for Q in itertools.combinations(range(N), 4):
                dl = [self.deg_geq(v, LOWK) for v in Q]
                for m in FORBIDDEN_PATTERNS:
                    cl = list(dl)
                    for b, (i, j) in enumerate(_Q_PAIRS):
                        l = E(Q[i], Q[j])
                        cl.append(-l if (m >> b & 1) else l)
                    cnf.add(cl)
        self.n_static = len(cnf.clauses)

    def deg_geq(self, v, k):
        return geq_lit(self.deg_outs[v], self.inst.fixdeg[v], k)

    def key_lit(self, key):
        sg, a, b = key
        if sg == 1:
            return self.inst.vid[(a, b)]
        if sg == -1:
            return -self.inst.vid[(a, b)]
        if sg == 2:
            return self.deg_geq(a, b)
        return -self.deg_geq(a, b)

    def add_cut(self, eff):
        self.cnf.add([self.key_lit(k) for k in sorted(eff)])


# ----------------------------------------------------------------------------------
# Independent graph-level predicates (used to re-verify SAT models and in tests)
# ----------------------------------------------------------------------------------

def graph_from_model(inst, true_vars):
    adj = [[0] * N for _ in range(N)]
    for u in range(N):
        for v in range(u + 1, N):
            x = inst.st[u][v]
            if x == FIX1 or (x == VAR and inst.vid[(u, v)] in true_vars):
                adj[u][v] = adj[v][u] = 1
    return adj


def spec_violations(inst, adj):
    """Direct evaluation of the static specification on a graph (list of violations)."""
    bad = []
    for u in range(N):
        for v in range(u + 1, N):
            x = inst.st[u][v]
            if x != VAR and adj[u][v] != (x == FIX1):
                bad.append('constant pair %d-%d has the wrong value' % (u, v))
    deg = [sum(r) for r in adj]
    if min(deg) < DMIN:
        bad.append('min degree %d < 9' % min(deg))
    e = sum(deg) // 2
    if e > EMAX:
        bad.append('e(G) = %d > 102' % e)
    if inst.mode == 'universal':
        B, F = range(inst.t), inst.F
        eB = sum(adj[u][v] for u, v in itertools.combinations(B, 2))
        eF = sum(adj[u][v] for u, v in itertools.combinations(F, 2))
        if not (inst.hmin <= eB <= inst.hmax):
            bad.append('e(G[B]) = %d outside [%d,%d]' % (eB, inst.hmin, inst.hmax))
        if eF < inst.fmin:
            bad.append('e(G[F]) = %d < fmin' % eF)
        for v in F:
            if sum(adj[v][w] for w in F) < inst.fdeg:
                bad.append('deg_F(%d) < fdeg' % v)
    for tag, x, y, cols in sb_rows(inst):
        if not [adj[x][c] for c in cols] >= [adj[y][c] for c in cols]:
            bad.append('symmetry breaking %s: row %d < row %d' % (tag, x, y))
    if inst.alpha3:
        for Q in itertools.combinations(range(N), 4):
            if not any(adj[u][v] for u, v in itertools.combinations(Q, 2)):
                bad.append('independent 4-set %s' % (Q,))
                break
    if inst.gallai_static:
        low = [v for v in range(N) if deg[v] <= LOWK - 1]
        for Q in itertools.combinations(low, 4):
            m = sum(1 << b for b, (i, j) in enumerate(_Q_PAIRS) if adj[Q[i]][Q[j]])
            if _forbidden4(m):
                bad.append('Gallai pattern on low vertices %s' % (Q,))
                break
    return bad


def key_holds(key, adj, deg):
    sg, a, b = key
    if sg == 1:
        return adj[a][b] == 1
    if sg == -1:
        return adj[a][b] == 0
    if sg == 2:
        return deg[a] >= b
    return deg[a] <= b - 1


def find_clique(adj, k):
    nb = [sum(1 << w for w in range(N) if adj[v][w]) for v in range(N)]

    def rec(cand, size, chosen):
        if size == k:
            return chosen
        while cand:
            if bin(cand).count('1') + size < k:
                return None
            v = cand.bit_length() - 1
            cand &= ~(1 << v)
            r = rec(cand & nb[v], size + 1, chosen + [v])
            if r:
                return r
        return None
    return rec((1 << N) - 1, 0, [])


def colour_graph(adj, k=NCOL):
    """Exact k-colouring by DSATUR backtracking; returns a colouring or None."""
    n = len(adj)
    nbrs = [[w for w in range(n) if adj[v][w]] for v in range(n)]
    col = [-1] * n

    def rec(done):
        if done == n:
            return True
        best, bsat, bdeg = -1, -1, -1
        for v in range(n):
            if col[v] < 0:
                sat = len({col[w] for w in nbrs[v] if col[w] >= 0})
                d = len(nbrs[v])
                if (sat, d) > (bsat, bdeg):
                    best, bsat, bdeg = v, sat, d
        v = best
        used = {col[w] for w in nbrs[v] if col[w] >= 0}
        top = max(col) + 1
        for c in range(min(k, top + 1)):
            if c not in used:
                col[v] = c
                if rec(done + 1):
                    return True
                col[v] = -1
        return False
    return list(col) if rec(0) else None


def dominated_pair(adj):
    for x in range(N):
        for y in range(N):
            if x != y and not adj[x][y] and all(adj[y][z] for z in range(N) if adj[x][z]):
                return x, y
    return None


def gallai_violation(adj):
    deg = [sum(r) for r in adj]
    low = [v for v in range(N) if deg[v] == DMIN]
    for Q in itertools.combinations(low, 4):
        m = sum(1 << b for b, (i, j) in enumerate(_Q_PAIRS) if adj[Q[i]][Q[j]])
        if _forbidden4(m):
            return list(Q), m
    return None


def densest_violation(adj, limit_sets=None):
    """Exact check of e(G[U]) <= 6|U|-12 over all U (|U| >= 3), via subset DP."""
    n = N
    nb = [sum(1 << w for w in range(n) if adj[v][w]) for v in range(n)]
    ecount = [0] * (1 << n)
    for S in range(1, 1 << n):
        v = (S & -S).bit_length() - 1
        R = S & (S - 1)
        ecount[S] = ecount[R] + bin(nb[v] & R).count('1')
        m = bin(S).count('1')
        if m >= 3 and ecount[S] > 6 * m - 12:
            return [w for w in range(n) if S >> w & 1]
    return None


def analyse_graph(inst, adj):
    """Independent facts about a graph (used for survivors and SAT models)."""
    deg = [sum(r) for r in adj]
    info = {'edges': sum(deg) // 2, 'min_degree': min(deg), 'max_degree': max(deg)}
    info['K9'] = find_clique(adj, 9)
    col = colour_graph(adj)
    info['nine_colourable'] = col is not None
    info['dominated_pair'] = dominated_pair(adj)
    gv = gallai_violation(adj)
    info['gallai_violation'] = gv[0] if gv else None
    return info


# ----------------------------------------------------------------------------------
# Checking a log
# ----------------------------------------------------------------------------------

def identify_base(inst, bases_dir):
    if not bases_dir or inst.mode != 'fixed':
        return None
    hits = []
    for path in sorted(glob.glob(os.path.join(bases_dir, 'base*_*.txt'))):
        try:
            nums = list(map(int, open(path).read().split()))
        except (OSError, ValueError):
            continue
        if len(nums) < 2 or nums[0] != inst.t or len(nums) != 2 + 2 * nums[1]:
            continue
        edges = {pair(nums[2 + 2 * i], nums[3 + 2 * i]) for i in range(nums[1])}
        if edges == {p for p in inst.fixed}:
            hits.append(os.path.basename(path))
    return hits


class Report:
    def __init__(self, path):
        self.d = {'log': path}

    def __setitem__(self, k, v):
        self.d[k] = v

    def __getitem__(self, k):
        return self.d[k]


def check_log(path, bases_dir=None, limit=None, max_examples=5, quiet=False):
    """Parse and validate.  Returns (report dict, Instance, Log, list of (line, status, eff, cut))."""
    log = Log(path)
    rep = {'log': path, 'sha256': log.sha256, 'format_problems': log.problems, 'notes': list(log.notes)}
    if log.header is None:
        rep['fatal'] = ['no header']
        return rep, None, log, []
    try:
        inst = Instance(log.header)
    except ValueError as e:
        rep['fatal'] = [str(e)]
        return rep, None, log, []
    rep['header'] = {k: log.header.get(k) for k in ('t', 's', 'mode', 'U', 'fmin', 'fdeg', 'hmin', 'hmax',
                                                    'emax', 'alpha3', 'gallai')}
    rep['fatal'] = list(inst.fatal)
    rep['assumptions'] = list(inst.assumptions)
    rep['notes'] += inst.notes
    rep['variable_pairs'] = len(inst.var_pairs)
    rep['e_fixed_inside_B'] = inst.eH_fixed
    b = identify_base(inst, bases_dir)
    if b is not None:
        rep['base_match'] = b
    counts = {}
    examples = {}
    results = []
    survivors = []
    cuts = log.cuts if limit is None else log.cuts[:limit]
    for line, cut in cuts:
        status, msg, eff = validate_cut(inst, cut)
        kind = cut.get('kind')
        counts.setdefault(kind, {}).setdefault(status, 0)
        counts[kind][status] += 1
        if status not in ('ok',):
            ex = examples.setdefault(status, [])
            if len(ex) < max_examples:
                ex.append({'line': line, 'kind': kind, 'msg': msg})
        if status == 'UNJUSTIFIED' and kind == 'survivor':
            survivors.append((line, cut, eff))
        results.append((line, status, eff, cut))
    rep['cuts'] = len(cuts)
    rep['counts'] = counts
    rep['examples'] = examples
    tot = {s: sum(c.get(s, 0) for c in counts.values()) for s in ALL_STATUSES}
    rep['totals'] = tot
    rep['result'] = log.result
    rep['result_status'] = log.result_status()
    surv = []
    for line, cut, eff in survivors:
        entry = {'line': line}
        g = survivor_graph(inst, cut, eff)
        if g is not None:
            entry['edges'] = [[u, v] for u in range(N) for v in range(u + 1, N) if g[u][v]]
            entry['analysis'] = analyse_graph(inst, g)
        else:
            entry['note'] = 'clause is not a full blocking clause; graph not reconstructed'
        surv.append(entry)
    rep['survivors'] = surv
    return rep, inst, log, results


def survivor_graph(inst, cut, eff):
    """Reconstruct the blocked graph: explicit witness field, else a full blocking clause."""
    for key in ('edges', 'graph', 'G'):
        g = cut.get(key)
        if isinstance(g, list) and all(isinstance(e, list) and len(e) == 2 for e in g):
            adj = [[0] * N for _ in range(N)]
            for u, v in g:
                if 0 <= u < N and 0 <= v < N and u != v:
                    adj[u][v] = adj[v][u] = 1
            for u in range(N):
                for v in range(u + 1, N):
                    if inst.st[u][v] != VAR:
                        adj[u][v] = adj[v][u] = int(inst.st[u][v] == FIX1)
            return adj
    if eff is None:
        return None
    val = {}
    for k in eff:
        if k[0] not in (1, -1):
            return None
        p = (k[1], k[2])
        if p in val:
            return None
        val[p] = 1 if k[0] == -1 else 0      # blocking clause: literal negates the survivor
    if set(val) != set(inst.var_pairs):
        return None
    adj = [[0] * N for _ in range(N)]
    for u in range(N):
        for v in range(u + 1, N):
            x = inst.st[u][v]
            b = val[(u, v)] if x == VAR else int(x == FIX1)
            adj[u][v] = adj[v][u] = b
    return adj


def build_encoding(inst, results, include_survivors=False):
    enc = Encoding(inst)
    used = 0
    for line, status, eff, cut in results:
        if status in SOUND_STATUSES or (include_survivors and status == 'UNJUSTIFIED'
                                        and cut.get('kind') == 'survivor'):
            enc.add_cut(eff)
            used += 1
    return enc, used


def _nice():
    try:
        os.nice(19)
    except OSError:
        pass


def run_solver(enc, workdir, stem, cadical, drattrim, time_limit, keep_proof=False, comments=()):
    """Run CaDiCaL (text DRAT) and drat-trim.  Returns a dict."""
    os.makedirs(workdir, exist_ok=True)
    cnf_path = os.path.join(workdir, stem + '.cnf')
    proof_path = os.path.join(workdir, stem + '.drat')
    enc.cnf.dimacs(cnf_path, comments)
    out = {'cnf': cnf_path, 'vars': enc.cnf.n, 'clauses': len(enc.cnf.clauses)}
    t0 = time.time()
    try:
        p = subprocess.run([cadical, '--no-binary', '-q', '-t', str(int(time_limit)), cnf_path, proof_path],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           timeout=time_limit + 60, preexec_fn=_nice)
        code, stdout = p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        code, stdout = 0, ''
    out['cadical_seconds'] = round(time.time() - t0, 2)
    out['cadical_exit'] = code
    if code == 10:
        model = set()
        for ln in stdout.splitlines():
            if ln.startswith('v '):
                for x in ln[2:].split():
                    x = int(x)
                    if x > 0:
                        model.add(x)
        out['answer'] = 'SAT'
        out['model_true_vars'] = model
    elif code == 20:
        out['answer'] = 'UNSAT'
        out['proof_bytes'] = os.path.getsize(proof_path) if os.path.exists(proof_path) else None
        t1 = time.time()
        try:
            d = subprocess.run([drattrim, cnf_path, proof_path, '-t', str(int(time_limit)), '-w'],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               timeout=time_limit + 60, preexec_fn=_nice)
            lines = [ln.strip() for ln in d.stdout.splitlines()]
        except subprocess.TimeoutExpired:
            lines = ['timeout']
        out['drat_seconds'] = round(time.time() - t1, 2)
        out['drat_verified'] = ('s VERIFIED' in lines) and ('s NOT VERIFIED' not in lines)
        out['drat_tail'] = [ln for ln in lines if ln.startswith('s ') or 'trivial' in ln][-3:]
    else:
        out['answer'] = 'UNKNOWN'
    if not keep_proof and os.path.exists(proof_path):
        os.remove(proof_path)
    return out


def certify(path, rep, inst, log, results, workdir, cadical, drattrim, time_limit, force=False,
            keep_proof=False):
    cert = {}
    status = log.result_status()
    cert['engine_result'] = status
    if inst is None or rep.get('fatal'):
        cert['verdict'] = 'NOT CHECKED (fatal header problems)'
        return cert
    if status != 'UNSAT' and not force:
        cert['verdict'] = 'NOT ATTEMPTED (no UNSAT result line; use --force to solve anyway)'
        return cert
    stem = os.path.splitext(os.path.basename(path))[0]
    survivors = [r for r in results if r[1] == 'UNJUSTIFIED' and r[3].get('kind') == 'survivor']
    unknown = [r for r in results if r[1] == 'UNJUSTIFIED' and r[3].get('kind') != 'survivor']
    enc, used = build_encoding(inst, results, include_survivors=bool(survivors))
    cert['static_clauses'] = enc.n_static
    cert['cut_clauses_used'] = used
    comments = ['check_cuts.py certificate CNF for %s' % path, 'log sha256 %s' % log.sha256,
                'edge variables 1..%d:' % len(inst.var_pairs)]
    comments += ['e %d %d %d' % (inst.vid[p], p[0], p[1]) for p in inst.var_pairs]
    res = run_solver(enc, workdir, stem, cadical, drattrim, time_limit, keep_proof, comments)
    cert.update({k: v for k, v in res.items() if k != 'model_true_vars'})
    conditions = list(inst.assumptions)
    if survivors:
        conditions.append('%d survivor blocking clause(s) included: each survivor must be refuted separately'
                          % len(survivors))
    if unknown:
        conditions.append('%d cut(s) of unknown kind were excluded' % len(unknown))
    bad = rep['totals'].get('UNSOUND', 0) + rep['totals'].get('MALFORMED', 0)
    if bad:
        conditions.append('%d unsound/malformed cut(s) were excluded from the CNF' % bad)
    cert['conditions'] = conditions
    if res['answer'] == 'UNSAT' and res.get('drat_verified'):
        only_info = [c for c in conditions if 'excluded from the CNF' in c]
        real = [c for c in conditions if c not in only_info]
        cert['verdict'] = 'CERTIFIED UNSAT' + (' (CONDITIONAL)' if real else '')
    elif res['answer'] == 'UNSAT':
        cert['verdict'] = 'NOT CERTIFIED (drat-trim did not verify the proof)'
    elif res['answer'] == 'SAT':
        adj = graph_from_model(inst, res['model_true_vars'])
        viol = spec_violations(inst, adj)
        deg = [sum(r) for r in adj]
        cut_viol = []
        for line, st_, eff, cut in results:
            if st_ in SOUND_STATUSES and eff is not None and not any(key_holds(k, adj, deg) for k in eff):
                cut_viol.append(line)
        cert['model_edges'] = [[u, v] for u in range(N) for v in range(u + 1, N) if adj[u][v]]
        cert['model_spec_violations'] = viol
        cert['model_cut_violations'] = cut_viol[:10]
        cert['model_analysis'] = analyse_graph(inst, adj)
        if viol or cut_viol:
            cert['verdict'] = 'ENCODING ERROR: the SAT model violates the specification/cuts'
        else:
            cert['verdict'] = 'NOT CERTIFIED: rebuilt CNF is SAT (model verified against spec and all cuts)'
    else:
        cert['verdict'] = 'NOT CERTIFIED: solver gave no answer within the time limit'
    return cert


def print_report(rep, cert=None, out=sys.stdout):
    w = out.write
    w('== %s\n' % rep['log'])
    w('   sha256 %s\n' % rep.get('sha256'))
    if rep.get('header'):
        w('   header %s\n' % json.dumps(rep['header']))
        w('   variable pairs %d, fixed edges inside B %d\n' % (rep['variable_pairs'], rep['e_fixed_inside_B']))
    if 'base_match' in rep:
        w('   base file match: %s\n' % (rep['base_match'] or 'NONE'))
    for key in ('fatal', 'format_problems', 'assumptions', 'notes'):
        for x in rep.get(key) or []:
            w('   %s: %s\n' % (key, x))
    if 'counts' in rep:
        w('   cuts %d: %s\n' % (rep['cuts'], json.dumps(rep['counts'], sort_keys=True)))
        w('   totals %s\n' % json.dumps({k: v for k, v in rep['totals'].items() if v}))
        for st_, ex in sorted(rep['examples'].items()):
            for e in ex:
                w('   [%s] line %d kind %s: %s\n' % (st_, e['line'], e['kind'], e['msg']))
        for s_ in rep.get('survivors', []):
            w('   SURVIVOR line %d: %s\n' % (s_['line'], json.dumps({k: v for k, v in s_.items() if k != 'line'})))
        w('   engine result: %s\n' % (json.dumps(rep.get('result')) if rep.get('result') else 'none'))
    if cert:
        for k in ('verdict', 'conditions', 'engine_result', 'static_clauses', 'cut_clauses_used', 'vars',
                  'clauses', 'cadical_seconds', 'answer', 'proof_bytes', 'drat_seconds', 'drat_verified',
                  'drat_tail', 'model_spec_violations', 'model_cut_violations', 'model_analysis', 'model_edges'):
            if k in cert:
                w('   %s: %s\n' % (k, json.dumps(cert[k]) if not isinstance(cert[k], str) else cert[k]))


# ----------------------------------------------------------------------------------
# Self-test
# ----------------------------------------------------------------------------------

class _T:
    def __init__(self):
        self.fail = 0
        self.passed = 0

    def ok(self, cond, msg):
        if cond:
            self.passed += 1
        else:
            self.fail += 1
            print('   FAIL:', msg)


def _up(clauses, assign):
    """Unit propagation; assign: dict var->bool (mutated).  Returns False on conflict."""
    changed = True
    while changed:
        changed = False
        for cl in clauses:
            unassigned = None
            nun = 0
            sat = False
            for l in cl:
                v = abs(l)
                if v in assign:
                    if assign[v] == (l > 0):
                        sat = True
                        break
                else:
                    nun += 1
                    unassigned = l
            if sat:
                continue
            if nun == 0:
                return False
            if nun == 1:
                assign[abs(unassigned)] = unassigned > 0
                changed = True
    return True


def _pysat():
    try:
        from pysat.solvers import Solver  # noqa
        return Solver
    except ImportError:
        return None


def test_totalizer(T):
    for n in range(0, 8):
        cnf = CNF(n)
        outs = totalizer(cnf, list(range(1, n + 1)))
        T.ok(len(outs) == n, 'totalizer size')
        for bits in range(1 << n):
            assign = {i + 1: bool(bits >> i & 1) for i in range(n)}
            ok = _up(cnf.clauses, assign)
            cnt = bin(bits).count('1')
            good = ok and all(abs(o) in assign and assign[abs(o)] == (j + 1 <= cnt) for j, o in enumerate(outs))
            if good:
                good = all(any(assign.get(abs(l)) == (l > 0) for l in cl) for cl in cnf.clauses)
            T.ok(good, 'totalizer n=%d bits=%d' % (n, bits))


def test_lex(T):
    S = _pysat()
    for m in range(1, 5):
        cnf = CNF(2 * m)
        a = list(range(1, m + 1))
        b = list(range(m + 1, 2 * m + 1))
        lex_geq(cnf, a, b)
        for bits in range(1 << (2 * m)):
            va = [bits >> i & 1 for i in range(m)]
            vb = [bits >> (m + i) & 1 for i in range(m)]
            want = va >= vb
            assign = {i + 1: bool(bits >> i & 1) for i in range(2 * m)}
            conflict = not _up(cnf.clauses, dict(assign))
            if S is not None:
                with S(name='cadical153', bootstrap_with=cnf.clauses) as s:
                    got = s.solve(assumptions=[v if assign[v] else -v for v in assign])
                T.ok(got == want, 'lex m=%d bits=%d want %s got %s' % (m, bits, want, got))
            T.ok(conflict == (not want), 'lex UP m=%d bits=%d' % (m, bits))
    # constants
    cnf = CNF(1)
    lex_geq(cnf, [TRUE, 1], [TRUE, FALSE])
    T.ok(cnf.clauses == [] or all(cl for cl in cnf.clauses), 'lex with constants builds')


def test_sb_theorem(T, rng):
    """The lexicographically largest labelling satisfies row(i) >= row(j) over V minus {i,j}."""
    for n in (3, 4, 5, 6):
        for _ in range(25 if n < 6 else 8):
            edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.5]
            best = None
            for perm in itertools.permutations(range(n)):
                A = [[0] * n for _ in range(n)]
                for u, v in edges:
                    A[perm[u]][perm[v]] = A[perm[v]][perm[u]] = 1
                key = [x for row in A for x in row]
                if best is None or key > best[0]:
                    best = (key, A)
            A = best[1]
            good = all([A[i][c] for c in range(n) if c not in (i, j)] >= [A[j][c] for c in range(n) if c not in (i, j)]
                       for i in range(n) for j in range(i + 1, n))
            T.ok(good, 'lex-max labelling violates sb_l (n=%d)' % n)


def real_like_headers():
    """Headers of the kinds used by the engine (t11 base, t12 base, t15 fixed, t15/t16 universal)."""
    k6c5 = [[0, 3], [0, 4], [0, 5], [0, 6], [0, 7], [0, 8], [0, 9], [0, 10], [1, 2], [1, 4], [1, 5], [1, 6],
            [1, 7], [1, 8], [1, 9], [1, 10], [2, 3], [2, 5], [2, 6], [2, 7], [2, 8], [2, 9], [2, 10], [3, 5],
            [3, 6], [3, 7], [3, 8], [3, 9], [3, 10], [4, 5], [4, 6], [4, 7], [4, 8], [4, 9], [4, 10], [5, 6],
            [5, 7], [5, 8], [5, 9], [5, 10], [6, 7], [6, 8], [6, 9], [6, 10], [7, 8], [7, 9], [7, 10], [8, 9],
            [8, 10], [9, 10]]
    base = dict(kind='header', fmin=0, fdeg=0, hmin=0, hmax=1000, emax=102, alpha3=0, gallai=0)
    h11 = dict(base, t=11, s=5, mode='fixed', U=-1, fixed_edges=k6c5)
    u15 = dict(base, t=15, s=1, mode='universal', U=2, fmin=41, fdeg=6, hmin=68, hmax=69,
               fixed_edges=[[a, b] for a in range(2) for b in range(a + 1, 15)])
    u16 = dict(base, t=16, s=0, mode='universal', U=1, fmin=55, fdeg=7, hmin=70, hmax=75,
               fixed_edges=[[0, b] for b in range(1, 16)])
    return {'h11': h11, 'u15': u15, 'u16': u16}


def _random_graph(inst, rng, p=0.5):
    adj = [[0] * N for _ in range(N)]
    for u in range(N):
        for v in range(u + 1, N):
            x = inst.st[u][v]
            b = int(x == FIX1) if x != VAR else int(rng.random() < p)
            adj[u][v] = adj[v][u] = b
    return adj


def _slow_colour_ok(hdr, col, clause):
    """Differential oracle written directly from the header, not from Instance."""
    t, mode, U = hdr['t'], hdr['mode'], hdr['U']
    fixed = {tuple(sorted(e)) for e in hdr['fixed_edges']}

    def status(u, v):
        if u >= 16 and v >= 16:
            return 'absent'
        if (u, v) in fixed:
            return 'present'
        if mode == 'fixed' and u < t and v < t:
            return 'absent'
        return 'var'
    lits = set()
    for sg, a, b in clause:
        lits.add((sg, min(a, b), max(a, b)))
    for u in range(19):
        for v in range(u + 1, 19):
            if col[u] == col[v]:
                s = status(u, v)
                if s == 'present':
                    return any(sg == 1 and status(a, b) == 'present' for sg, a, b in lits)
                if s == 'var' and (1, u, v) not in lits:
                    return any(sg == 1 and status(a, b) == 'present' for sg, a, b in lits)
    return True


def test_validators(T, rng):
    H = real_like_headers()
    for name, hdr in H.items():
        inst = Instance(hdr)
        T.ok(not inst.fatal and not inst.assumptions, 'real-like header %s accepted: %s %s'
             % (name, inst.fatal, inst.assumptions))
        # ---------- colour
        for _ in range(60):
            adj = _random_graph(inst, rng, 0.3)
            col = [rng.randrange(NCOL) for _ in range(N)]
            # repair: make colouring proper on fixed edges by greedy recolouring
            for v in range(N):
                used = {col[w] for w in range(N) if w != v and inst.st[v][w] == FIX1 and w < v}
                if col[v] in used:
                    free = [c for c in range(NCOL) if c not in used]
                    col[v] = rng.choice(free) if free else col[v]
            proper = all(col[u] != col[v] for u, v in inst.fixed)
            clause = [[1, u, v] for u, v in inst.var_pairs if col[u] == col[v]]
            st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': col, 'clause': clause})
            T.ok((st_ == 'ok') == proper, 'colour canonical (%s) %s %s' % (name, st_, msg))
            if proper and clause:
                c2 = list(clause)
                c2.pop(rng.randrange(len(c2)))
                st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': col, 'clause': c2})
                T.ok(st_ == 'UNSOUND', 'colour dropped literal must be UNSOUND (%s)' % name)
                c3 = clause + [[1, u, v] for u, v in rng.sample(inst.var_pairs, 2)]
                st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': col, 'clause': c3})
                T.ok(st_ in ('ok', 'noncanon'), 'colour extra literal sound (%s)' % name)
                c4 = [[-1, u, v] if i == 0 else [1, u, v] for i, (_, u, v) in enumerate(clause)]
                st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': col, 'clause': c4})
                T.ok(st_ == 'UNSOUND', 'colour sign flip must be UNSOUND (%s)' % name)
            if inst.fixed:
                u, v = sorted(rng.choice(sorted(inst.fixed)))
                col2 = list(col)
                col2[v] = col2[u]
                clause2 = [[1, a, b] for a, b in inst.var_pairs if col2[a] == col2[b]]
                st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': col2, 'clause': clause2})
                T.ok(st_ == 'UNSOUND', 'colour improper on fixed edge must be UNSOUND (%s)' % name)
        for bad in ([0] * 18, [9] + [0] * 18, [0.0] * 19, 'x'):
            st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': bad, 'clause': []})
            T.ok(st_ == 'MALFORMED', 'malformed colouring rejected')
        st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': [0] * 19, 'clause': [[1, 3, 3]]})
        T.ok(st_ == 'MALFORMED', 'malformed literal rejected')
        st_, msg, _ = validate_cut(inst, {'kind': 'colour', 'colouring': [0] * 19, 'clause': [[3, 1, 2]]})
        T.ok(st_ == 'MALFORMED', 'bad literal sign rejected')
        # ---------- k9
        for _ in range(30):
            C = sorted(rng.sample(range(N), 9))
            absent = any(inst.st[u][v] == FIX0 for u, v in itertools.combinations(C, 2))
            clause = [[-1, u, v] for u, v in itertools.combinations(C, 2) if inst.st[u][v] == VAR]
            st_, msg, _ = validate_cut(inst, {'kind': 'k9', 'C': C, 'clause': clause})
            T.ok((st_ == 'UNSOUND') == absent and (st_ == 'ok') == (not absent), 'k9 %s %s' % (st_, msg))
            if not absent and clause:
                c2 = clause[1:]
                st_, msg, _ = validate_cut(inst, {'kind': 'k9', 'C': C, 'clause': c2})
                T.ok(st_ == 'UNSOUND', 'k9 dropped literal')
        st_, _, _ = validate_cut(inst, {'kind': 'k9', 'C': [0, 1, 2], 'clause': []})
        T.ok(st_ == 'MALFORMED', 'k9 wrong size')
        # ---------- dens: build a U whose variable pairs can exceed the bound
        for _ in range(30):
            size = rng.randrange(3, N + 1)
            Uv = sorted(rng.sample(range(N), size))
            fixed_in = sum(1 for u, v in itertools.combinations(Uv, 2) if inst.st[u][v] == FIX1)
            varp = [(u, v) for u, v in itertools.combinations(Uv, 2) if inst.st[u][v] == VAR]
            need = 6 * size - 12 - fixed_in + 1
            if 0 <= need <= len(varp):
                chosen = rng.sample(varp, need)
                clause = [[-1, u, v] for u, v in chosen]
                st_, msg, _ = validate_cut(inst, {'kind': 'dens', 'U': Uv, 'clause': clause})
                T.ok(st_ == 'ok', 'dens exact %s %s' % (st_, msg))
                if clause:
                    st_, msg, _ = validate_cut(inst, {'kind': 'dens', 'U': Uv, 'clause': clause[1:]})
                    T.ok(st_ == 'UNSOUND', 'dens one short')
            elif need < 0:
                st_, msg, _ = validate_cut(inst, {'kind': 'dens', 'U': Uv, 'clause': []})
                T.ok(st_ == 'ok', 'dens with fixed edges only (empty clause)')
        st_, _, _ = validate_cut(inst, {'kind': 'dens', 'U': [0, 1], 'clause': []})
        T.ok(st_ == 'MALFORMED', 'dens |U|<3')
        # ---------- bip
        for _ in range(30):
            verts = rng.sample(range(N), rng.randrange(3, N + 1))
            k = rng.randrange(1, len(verts))
            A, Bv = sorted(verts[:k]), sorted(verts[k:])
            fixed_ab = sum(1 for a in A for b in Bv if inst.st[a][b] == FIX1)
            varp = [pair(a, b) for a in A for b in Bv if inst.st[a][b] == VAR]
            need = 4 * len(verts) - 8 - fixed_ab + 1
            if 0 <= need <= len(varp):
                chosen = rng.sample(varp, need)
                clause = [[-1, u, v] for u, v in chosen]
                st_, msg, _ = validate_cut(inst, {'kind': 'bip', 'A': A, 'B': Bv, 'clause': clause})
                T.ok(st_ == 'ok', 'bip exact %s %s' % (st_, msg))
                if clause:
                    st_, msg, _ = validate_cut(inst, {'kind': 'bip', 'A': A, 'B': Bv, 'clause': clause[1:]})
                    T.ok(st_ == 'UNSOUND', 'bip one short')
                    st_, msg, _ = validate_cut(inst, {'kind': 'bip', 'A': A, 'B': A, 'clause': clause})
                    T.ok(st_ == 'MALFORMED', 'bip A=B')
        # ---------- nosub
        made = 0
        for _ in range(400):
            if made >= 40:
                break
            adj = _random_graph(inst, rng, rng.random())
            x, y = rng.sample(range(N), 2)
            if inst.st[x][y] == FIX1:
                continue
            adj[x][y] = adj[y][x] = 0
            okc = True
            for z in range(N):
                if z in (x, y) or not adj[x][z]:
                    continue
                if inst.st[y][z] == VAR:
                    adj[y][z] = adj[z][y] = 1
                elif inst.st[y][z] == FIX0:
                    if inst.st[x][z] == VAR:
                        adj[x][z] = adj[z][x] = 0
                    else:
                        okc = False
            if not okc:
                continue
            made += 1
            clause = []
            if inst.st[x][y] == VAR:
                clause.append([1, x, y])
            for z in range(N):
                if z in (x, y):
                    continue
                if not adj[x][z]:
                    if inst.st[x][z] == VAR:
                        clause.append([1] + list(pair(x, z)))
                else:
                    if inst.st[y][z] == VAR:
                        clause.append([-1] + list(pair(y, z)))
            st_, msg, _ = validate_cut(inst, {'kind': 'nosub', 'x': x, 'y': y, 'clause': clause})
            T.ok(st_ == 'ok', 'nosub canonical %s %s (%s)' % (st_, msg, name))
            # semantic check: every falsifying completion has a dominated non-neighbour
            for _ in range(5):
                g = _random_graph(inst, rng, 0.5)
                for sg, a, b in clause:
                    g[a][b] = g[b][a] = 0 if sg == 1 else 1
                T.ok(not g[x][y] and all(g[y][z] for z in range(N) if g[x][z] and z != y),
                     'nosub falsifier has N(x) in N(y)')
            if clause:
                i = rng.randrange(len(clause))
                st_, msg, _ = validate_cut(inst, {'kind': 'nosub', 'x': x, 'y': y,
                                                  'clause': clause[:i] + clause[i + 1:]})
                T.ok(st_ == 'UNSOUND', 'nosub dropped literal must be UNSOUND (%s %s)' % (st_, msg))
        st_, _, _ = validate_cut(inst, {'kind': 'nosub', 'x': 3, 'y': 3, 'clause': []})
        T.ok(st_ == 'MALFORMED', 'nosub x=y')
        # ---------- gallai
        made = 0
        for _ in range(3000):
            if made >= 40:
                break
            Q = rng.sample(range(N), 4)
            m = rng.choice(FORBIDDEN_PATTERNS)
            okc = True
            clause = []
            for b, (i, j) in enumerate(_Q_PAIRS):
                u, v = pair(Q[i], Q[j])
                want = m >> b & 1
                x = inst.st[u][v]
                if x == VAR:
                    clause.append([-1, u, v] if want else [1, u, v])
                elif (x == FIX1) != bool(want):
                    okc = False
            if not okc or any(inst.fixdeg[v] >= LOWK for v in Q):
                continue
            made += 1
            dl = [[2, v, LOWK] for v in Q if inst.maxdeg(v) >= LOWK]
            cut = {'kind': 'gallai', 'Q': Q, 'pattern': m, 'clause': dl + clause}
            st_, msg, _ = validate_cut(inst, cut)
            T.ok(st_ == 'ok', 'gallai canonical %s %s' % (st_, msg))
            if dl:
                cut2 = dict(cut, clause=dl[1:] + clause)
                st_, msg, _ = validate_cut(inst, cut2)
                T.ok(st_ == 'UNSOUND', 'gallai dropped degree literal')
                cut3 = dict(cut, clause=[[2, dl[0][1], 11]] + dl[1:] + clause)
                st_, msg, _ = validate_cut(inst, cut3)
                T.ok(st_ == 'UNSOUND', 'gallai deg>=11 literal is not enough')
            for idx, lit in enumerate(clause):
                cut4 = dict(cut, clause=dl + clause[:idx] + clause[idx + 1:])
                st_, msg, _ = validate_cut(inst, cut4)
                # dropping a literal is still sound iff both completions are forbidden
                b = [bb for bb, (i, j) in enumerate(_Q_PAIRS) if pair(Q[i], Q[j]) == (lit[1], lit[2])][0]
                both = _forbidden4(m | (1 << b)) and _forbidden4(m & ~(1 << b))
                T.ok((st_ == 'noncanon') if both else (st_ == 'UNSOUND'),
                     'gallai dropped pair literal: %s both=%s' % (st_, both))
            if m != 0:
                cut5 = dict(cut, pattern=(m ^ 1))
                st_, msg, _ = validate_cut(inst, cut5)
                T.ok(st_ == 'noncanon', 'gallai inconsistent pattern field flagged')
        # a non-forbidden pattern (path P4) must be rejected
        Q = [16, 0, 17, 1] if name == 'h11' else [16, 2, 17, 3]
        clause = [[2, v, LOWK] for v in Q if inst.maxdeg(v) >= LOWK]
        pm = 0
        for b, (i, j) in enumerate(_Q_PAIRS):
            u, v = pair(Q[i], Q[j])
            if inst.st[u][v] == VAR:
                want = (i, j) in ((0, 1), (1, 2), (2, 3))
                clause.append([-1, u, v] if want else [1, u, v])
        st_, msg, _ = validate_cut(inst, {'kind': 'gallai', 'Q': Q, 'clause': clause})
        T.ok(st_ == 'UNSOUND', 'gallai non-forbidden pattern rejected (%s %s)' % (st_, msg))
        # ---------- survivor / unknown
        st_, _, _ = validate_cut(inst, {'kind': 'survivor', 'clause': [[1, 0, 16]]})
        T.ok(st_ == 'UNJUSTIFIED', 'survivor unjustified')
        st_, _, _ = validate_cut(inst, {'kind': 'mystery', 'clause': [[1, 0, 16]]})
        T.ok(st_ == 'UNJUSTIFIED', 'unknown kind unjustified')
        # ---------- trivial clauses
        v0 = inst.var_pairs[0]
        st_, _, _ = validate_cut(inst, {'kind': 'colour', 'colouring': [0] * 19,
                                        'clause': [[1, v0[0], v0[1]], [-1, v0[0], v0[1]]]})
        T.ok(st_ == 'trivial', 'tautology recognised')
    # ---------- header mutations
    h = dict(H['u15'])
    h['fixed_edges'] = h['fixed_edges'] + [[5, 6]]
    T.ok(bool(Instance(h).fatal), 'extra fixed edge in universal header is fatal')
    h = dict(H['u15'], fmin=42)
    T.ok(bool(Instance(h).assumptions), 'unjustified fmin flagged')
    h = dict(H['h11'], alpha3=1)
    T.ok(any('NOT justified' in a for a in Instance(h).assumptions), 'alpha3 with t=11 flagged')
    h = dict(H['h11'], s=4)
    T.ok(bool(Instance(h).fatal), 'wrong s is fatal')
    h = dict(H['h11'], fixed_edges=H['h11']['fixed_edges'] + [[0, 12]])
    T.ok(bool(Instance(h).fatal), 'fixed edge outside B in fixed mode is fatal')


def test_static_differential(T, rng, headers, n_models=6, flips=12):
    """Models of the rebuilt static CNF satisfy the direct specification, and single/double
    edge flips agree between the CNF (solved under assumptions) and the specification."""
    S = _pysat()
    if S is None:
        print('   (pysat unavailable: differential test skipped)')
        return
    for name, hdr in headers.items():
        for extra in ({}, {'alpha3': 1, 'gallai': 1}):
            h = dict(hdr, **extra)
            if extra and h['t'] == 11:
                h['alpha3'] = 0
            inst = Instance(h)
            enc = Encoding(inst)
            with S(name='cadical153', bootstrap_with=enc.cnf.clauses) as s:
                nv = len(inst.var_pairs)
                got_models = 0
                for trial in range(n_models * 3):
                    if got_models >= n_models:
                        break
                    assum = [v if rng.random() < 0.5 else -v for v in rng.sample(range(1, nv + 1), 6)]
                    if not s.solve(assumptions=assum):
                        continue
                    got_models += 1
                    model = {l for l in s.get_model() if l > 0}
                    adj = graph_from_model(inst, model)
                    viol = spec_violations(inst, adj)
                    T.ok(not viol, 'model of static CNF violates spec (%s %s): %s' % (name, extra, viol[:3]))
                    deg = [sum(r) for r in adj]
                    for v in range(N):
                        l = enc.deg_geq(v, LOWK)
                        if l not in (TRUE, FALSE):
                            T.ok((l in model) == (deg[v] >= LOWK), 'deg>=10 indicator wrong')
                            T.ok(not s.solve(assumptions=[p if p in model else -p for p in range(1, nv + 1)]
                                             + [-l if deg[v] >= LOWK else l]),
                                 'deg>=10 indicator not forced')
                    for _ in range(flips):
                        g = [row[:] for row in adj]
                        for _k in range(rng.choice((1, 1, 2))):
                            u, v = rng.choice(inst.var_pairs)
                            g[u][v] = g[v][u] = 1 - g[u][v]
                        want = not spec_violations(inst, g)
                        assum2 = [inst.vid[p] if g[p[0]][p[1]] else -inst.vid[p] for p in inst.var_pairs]
                        T.ok(s.solve(assumptions=assum2) == want,
                             'CNF/spec disagree after flips (%s %s)' % (name, extra))
                T.ok(got_models > 0, 'no model found for %s' % name)
            # random graphs repaired towards the spec: sort rows to satisfy W/I symmetry breaking
            with S(name='cadical153', bootstrap_with=enc.cnf.clauses) as s:
                for _ in range(6):
                    g = _random_graph(inst, rng, 0.55)
                    want = not spec_violations(inst, g)
                    assum2 = [inst.vid[p] if g[p[0]][p[1]] else -inst.vid[p] for p in inst.var_pairs]
                    T.ok(s.solve(assumptions=assum2) == want, 'CNF/spec disagree on random graph (%s)' % name)


# ---- synthetic end-to-end logs ---------------------------------------------------

def _synthetic_header(fixed_edges, t=16):
    return dict(kind='header', t=t, s=NBW - t, mode='fixed', U=-1, fmin=0, fdeg=0, hmin=0, hmax=1000,
                emax=102, alpha3=0, gallai=0, fixed_edges=[list(e) for e in fixed_edges])


def _write_log(path, header, cuts, result=None, truncate_tail=False):
    with open(path, 'w') as f:
        f.write(json.dumps(header, separators=(',', ':')) + '\n')
        for c in cuts:
            f.write(json.dumps(c, separators=(',', ':')) + '\n')
        if result is not None:
            f.write(json.dumps(result, separators=(',', ':')) + '\n')
        if truncate_tail:
            f.write('{"kind":"colour","colouring":[0,1,')


def mini_cegar(header, rng, max_iter=3000, time_budget=90.0):
    """A tiny CEGAR (pysat) producing a log with colour/k9/nosub/gallai/survivor cuts."""
    S = _pysat()
    inst = Instance(header)
    enc = Encoding(inst)
    cuts = []
    t0 = time.time()
    with S(name='cadical153', bootstrap_with=enc.cnf.clauses) as s:
        for it in range(max_iter):
            if time.time() - t0 > time_budget:
                return cuts, None
            if not s.solve():
                return cuts, {'kind': 'result', 'status': 'UNSAT', 'iters': it}
            model = {l for l in s.get_model() if l > 0}
            adj = graph_from_model(inst, model)
            C = find_clique(adj, 9)
            if C:
                C = sorted(C)
                clause = [[-1, u, v] for u, v in itertools.combinations(C, 2) if inst.st[u][v] == VAR]
                cut = {'kind': 'k9', 'C': C, 'clause': clause}
            else:
                col = colour_graph(adj)
                if col is not None:
                    clause = [[1, u, v] for u, v in inst.var_pairs if col[u] == col[v]]
                    cut = {'kind': 'colour', 'colouring': col, 'clause': clause}
                else:
                    dp = dominated_pair(adj)
                    gv = gallai_violation(adj)
                    if dp:
                        x, y = dp
                        clause = [[1, x, y]] if inst.st[x][y] == VAR else []
                        for z in range(N):
                            if z in (x, y):
                                continue
                            if not adj[x][z]:
                                if inst.st[x][z] == VAR:
                                    clause.append([1] + list(pair(x, z)))
                            elif inst.st[y][z] == VAR:
                                clause.append([-1] + list(pair(y, z)))
                        cut = {'kind': 'nosub', 'x': x, 'y': y, 'clause': clause}
                    elif gv:
                        Q, m = gv
                        clause = [[2, v, LOWK] for v in Q if inst.maxdeg(v) >= LOWK]
                        for b, (i, j) in enumerate(_Q_PAIRS):
                            u, v = pair(Q[i], Q[j])
                            if inst.st[u][v] == VAR:
                                clause.append([-1, u, v] if m >> b & 1 else [1, u, v])
                        cut = {'kind': 'gallai', 'Q': Q, 'pattern': m, 'clause': clause}
                    else:
                        clause = [[-1, u, v] if adj[u][v] else [1, u, v] for u, v in inst.var_pairs]
                        cut = {'kind': 'survivor', 'clause': clause}
            cuts.append(cut)
            status, msg, eff = validate_cut(inst, cut)
            if status not in SOUND_STATUSES and cut['kind'] != 'survivor':
                raise AssertionError('mini_cegar produced a cut its own validator rejects: %s' % msg)
            s.add_clause([enc.key_lit(k) for k in sorted(eff)] if eff else [])
    return cuts, None


def synthetic_base(rng):
    """t=16 base: K6 v C5 on 0..10, K5 on 11..15, each of 11..15 joined to two C5 vertices."""
    edges = set()
    k6 = list(range(6))
    c5 = list(range(6, 11))
    for a, b in itertools.combinations(k6, 2):
        edges.add((a, b))
    for a in k6:
        for b in c5:
            edges.add((a, b))
    for i in range(5):
        edges.add(pair(c5[i], c5[(i + 1) % 5]))
    for a, b in itertools.combinations(range(11, 16), 2):
        edges.add((a, b))
    for i, a in enumerate(range(11, 16)):
        edges.add(pair(a, c5[i]))
        edges.add(pair(a, c5[(i + 2) % 5]))
    return sorted(edges)


def test_end_to_end(T, rng, workdir, cadical, drattrim, real_dir=None):
    os.makedirs(workdir, exist_ok=True)

    def run(path, **kw):
        rep, inst, log, results = check_log(path)
        cert = certify(path, rep, inst, log, results, workdir, cadical, drattrim, kw.get('tl', 120),
                       force=kw.get('force', False))
        return rep, cert

    # (a) static UNSAT: dense base (e(H) = 80 => e(G) >= 107)
    dense = [e for e in itertools.combinations(range(16), 2)][:80]
    hdr = _synthetic_header(dense)
    p = os.path.join(workdir, 'syn_static_unsat.jsonl')
    _write_log(p, hdr, [], {'kind': 'result', 'status': 'UNSAT'})
    rep, cert = run(p)
    T.ok(cert['verdict'] == 'CERTIFIED UNSAT', 'static-UNSAT synthetic log: %s' % cert['verdict'])
    # (b) 8-colourable base: one colour cut with an empty clause closes everything
    k8k8 = [e for e in itertools.combinations(range(8), 2)] + \
           [e for e in itertools.combinations(range(8, 16), 2)] + [(i, 8 + i) for i in range(8)]
    hdr = _synthetic_header(k8k8)
    inst = Instance(hdr)
    col = [None] * N
    for i in range(8):
        col[i] = i
        col[8 + i] = (i + 1) % 8
    for v in ISET:
        col[v] = 8
    clause = [[1, u, v] for u, v in inst.var_pairs if col[u] == col[v]]
    T.ok(clause == [], 'K8-K8 colour cut clause is empty')
    p = os.path.join(workdir, 'syn_empty_colour.jsonl')
    _write_log(p, hdr, [{'kind': 'colour', 'colouring': col, 'clause': clause}], {'kind': 'result', 'status': 'UNSAT'},
               truncate_tail=True)
    rep, cert = run(p)
    T.ok(rep['totals']['ok'] == 1 and cert['verdict'] == 'CERTIFIED UNSAT', 'empty colour cut: %s' % cert['verdict'])
    T.ok(any('truncated' in n for n in rep['notes']), 'truncated tail ignored and noted')
    # (b') same log but the colouring is improper on a fixed edge -> UNSOUND -> not certified
    col2 = list(col)
    col2[8] = col2[0]
    p = os.path.join(workdir, 'syn_bad_colour.jsonl')
    _write_log(p, hdr, [{'kind': 'colour', 'colouring': col2, 'clause': []}], {'kind': 'result', 'status': 'UNSAT'})
    rep, cert = run(p)
    T.ok(rep['totals']['UNSOUND'] == 1 and cert['verdict'].startswith('NOT CERTIFIED'),
         'improper colouring rejected end to end: %s' % cert['verdict'])
    # (c) a genuine small CEGAR run
    S = _pysat()
    if S is None:
        print('   (pysat unavailable: mini-CEGAR end-to-end test skipped)')
    else:
        hdr = _synthetic_header(synthetic_base(rng))
        t0 = time.time()
        cuts, result = mini_cegar(hdr, rng)
        kinds = {}
        for c in cuts:
            kinds[c['kind']] = kinds.get(c['kind'], 0) + 1
        print('   mini-CEGAR: %d cuts %s, result %s, %.1fs' % (len(cuts), kinds, result, time.time() - t0))
        T.ok(result is not None, 'mini-CEGAR converged')
        if result is not None:
            p = os.path.join(workdir, 'syn_cegar.jsonl')
            _write_log(p, hdr, cuts, result)
            rep, cert = run(p)
            surv = kinds.get('survivor', 0)
            want = 'CERTIFIED UNSAT' + (' (CONDITIONAL)' if surv else '')
            T.ok(cert['verdict'] == want, 'mini-CEGAR log: %s (want %s)' % (cert['verdict'], want))
            # (d) remove the last non-survivor cut: the CNF must become SAT
            idx = max(i for i, c in enumerate(cuts) if c['kind'] != 'survivor')
            p2 = os.path.join(workdir, 'syn_cegar_missing.jsonl')
            _write_log(p2, hdr, cuts[:idx] + cuts[idx + 1:], result)
            rep2, cert2 = run(p2)
            T.ok(cert2['verdict'].startswith('NOT CERTIFIED: rebuilt CNF is SAT'),
                 'removing a needed cut breaks the certificate: %s' % cert2['verdict'])
            # (e) corrupt the last colour cut by dropping a literal: validator must reject it
            ci = [i for i, c in enumerate(cuts) if c['kind'] == 'colour' and len(c['clause']) >= 1]
            if ci:
                cc = [dict(c) for c in cuts]
                c = cc[ci[-1]]
                c['clause'] = c['clause'][1:]
                p3 = os.path.join(workdir, 'syn_cegar_corrupt.jsonl')
                _write_log(p3, hdr, cc, result)
                rep3, cert3 = run(p3)
                T.ok(rep3['totals']['UNSOUND'] == 1, 'corrupted colour cut detected')
                T.ok('excluded' in ' '.join(cert3.get('conditions', [])), 'excluded cut reported')
    # (f) a real, unfinished log with a fake UNSAT result line must not certify
    if real_dir:
        src = os.path.join(real_dir, 't15_0.jsonl')
        if os.path.exists(src):
            log = Log(src)
            p = os.path.join(workdir, 'fake_t15_0.jsonl')
            _write_log(p, log.header, [c for _, c in log.cuts], {'kind': 'result', 'status': 'UNSAT'})
            rep, cert = run(p, tl=100)
            T.ok(not cert['verdict'].startswith('CERTIFIED'), 'fake UNSAT on unfinished real log: %s' % cert['verdict'])
            print('   fake-UNSAT real t15_0: %s (%s cuts, %ss)' % (cert['verdict'], rep['cuts'],
                                                                cert.get('cadical_seconds')))


def test_real_logs(T, rng, real_dir, sample=300):
    paths = sorted(glob.glob(os.path.join(real_dir, '*.jsonl')))
    for path in paths:
        t0 = time.time()
        rep, inst, log, results = check_log(path)
        bad = rep['totals']['UNSOUND'] + rep['totals']['MALFORMED']
        print('   %-18s cuts %7d  %s  %.1fs' % (os.path.basename(path), rep['cuts'],
                                                 json.dumps({k: v for k, v in rep['totals'].items() if v}),
                                                 time.time() - t0))
        T.ok(not rep['fatal'], 'real log header fatal: %s' % rep['fatal'])
        T.ok(bad == 0, 'real log %s has %d unsound/malformed cuts' % (path, bad))
        # mutation sampling with a differential oracle
        colour = [(ln, c) for ln, c in log.cuts if c.get('kind') == 'colour']
        for ln, c in rng.sample(colour, min(sample, len(colour))):
            T.ok(_slow_colour_ok(log.header, c['colouring'], c['clause']), 'oracle rejects real cut line %d' % ln)
            m = dict(c)
            if c['clause']:
                cl = list(c['clause'])
                cl.pop(rng.randrange(len(cl)))
                m['clause'] = cl
                st_, _, _ = validate_cut(inst, m)
                T.ok(st_ == 'UNSOUND', 'dropped literal accepted (%s line %d)' % (path, ln))
            col = list(c['colouring'])
            v = rng.randrange(N)
            col[v] = rng.randrange(NCOL)
            m = dict(c, colouring=col)
            st_, _, _ = validate_cut(inst, m)
            want = _slow_colour_ok(log.header, col, c['clause'])
            T.ok((st_ in SOUND_STATUSES) == want, 'recolour mutation verdict differs from oracle (%s line %d)'
                 % (path, ln))


def selftest(args):
    rng = random.Random(args.seed)
    T = _T()
    t0 = time.time()
    steps = [('totalizer (exhaustive, n<=7)', lambda: test_totalizer(T)),
             ('lex encoding (exhaustive, m<=4)', lambda: test_lex(T)),
             ('symmetry-breaking theorem (brute force)', lambda: test_sb_theorem(T, rng)),
             ('validators + mutations', lambda: test_validators(T, rng)),
             ('static CNF vs specification (differential)',
              lambda: test_static_differential(T, rng, real_like_headers(), 4 if args.quick else 8,
                                               8 if args.quick else 16)),
             ('end-to-end certification', lambda: test_end_to_end(T, rng, args.workdir, args.cadical,
                                                                  args.drat_trim, args.real_logs))]
    if args.real_logs:
        steps.append(('real logs + mutation sampling', lambda: test_real_logs(T, rng, args.real_logs,
                                                                             100 if args.quick else 300)))
    for name, fn in steps:
        t1 = time.time()
        f0 = T.fail
        fn()
        print('[%s] %s (%.1fs)' % ('ok' if T.fail == f0 else 'FAIL', name, time.time() - t1))
    print('selftest: %d checks passed, %d failed, %.1fs' % (T.passed, T.fail, time.time() - t0))
    return 1 if T.fail else 0


# ----------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('validate', help='validate every cut of the given logs')
    a.add_argument('logs', nargs='+')
    a.add_argument('--bases', default=None, help='directory with base*_*.txt files to identify fixed bases')
    a.add_argument('--limit', type=int, default=None)
    a.add_argument('--json', default=None, help='write the reports as JSON to this file')
    c = sub.add_parser('certify', help='validate, rebuild the CNF and check UNSAT with CaDiCaL + drat-trim')
    c.add_argument('logs', nargs='+')
    c.add_argument('--bases', default=None)
    c.add_argument('--workdir', default=DEFAULT_WORKDIR)
    c.add_argument('--cadical', default=DEFAULT_CADICAL)
    c.add_argument('--drat-trim', default=DEFAULT_DRATTRIM)
    c.add_argument('--time-limit', type=int, default=3600)
    c.add_argument('--force', action='store_true', help='solve even without an UNSAT result line')
    c.add_argument('--keep-proof', action='store_true')
    c.add_argument('--json', default=None)
    w = sub.add_parser('cnf', help='write the rebuilt CNF (static + validated cuts)')
    w.add_argument('log')
    w.add_argument('-o', '--out', required=True)
    w.add_argument('--include-survivors', action='store_true')
    t = sub.add_parser('selftest', help='unit, differential, mutation and end-to-end tests')
    t.add_argument('--real-logs', default=None, help='directory with real *.jsonl logs')
    t.add_argument('--workdir', default=SCRATCH + '/support2/cert_checker/selftest')
    t.add_argument('--cadical', default=DEFAULT_CADICAL)
    t.add_argument('--drat-trim', default=DEFAULT_DRATTRIM)
    t.add_argument('--seed', type=int, default=20260924)
    t.add_argument('--quick', action='store_true')
    args = ap.parse_args(argv)

    if args.cmd == 'selftest':
        return selftest(args)
    if args.cmd == 'cnf':
        rep, inst, log, results = check_log(args.log)
        if inst is None or rep['fatal']:
            print_report(rep)
            return 2
        enc, used = build_encoding(inst, results, args.include_survivors)
        enc.cnf.dimacs(args.out, ['check_cuts.py CNF for %s' % args.log, 'log sha256 %s' % log.sha256] +
                       ['e %d %d %d' % (inst.vid[p], p[0], p[1]) for p in inst.var_pairs])
        print('wrote %s: %d vars, %d clauses (%d static, %d cut clauses)'
              % (args.out, enc.cnf.n, len(enc.cnf.clauses), enc.n_static, used))
        return 0
    reports = []
    rc = 0
    for path in args.logs:
        rep, inst, log, results = check_log(path, bases_dir=args.bases, limit=getattr(args, 'limit', None))
        cert = None
        if args.cmd == 'certify':
            cert = certify(path, rep, inst, log, results, args.workdir, args.cadical, args.drat_trim,
                           args.time_limit, force=args.force, keep_proof=args.keep_proof)
            rep['certificate'] = cert
        print_report(rep, cert)
        if rep.get('fatal') or rep['totals'].get('UNSOUND', 0) or rep['totals'].get('MALFORMED', 0):
            rc = 1
        reports.append(rep)
    if args.json:
        with open(args.json, 'w') as f:
            json.dump(reports, f, indent=1, default=lambda o: sorted(o) if isinstance(o, set) else str(o))
    return rc


if __name__ == '__main__':
    sys.exit(main())
