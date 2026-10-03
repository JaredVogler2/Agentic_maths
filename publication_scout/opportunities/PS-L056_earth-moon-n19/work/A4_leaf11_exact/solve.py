"""Leaf 11 of the P03 n = 19 programme: exact attachment SAT over a fixed G[O].

G on 19 vertices: H = G[0..10] = K6 v C5 induced (K6 = 0..5, C5 = 6-7-8-9-10-6), O = W u I = 11..18
(O-index o = vertex - 11; W = o 0..4, I = o 5..7 independent).  G[O] is fixed per case (cases.txt: K8 minus the
I-triangle minus M).  Free variables: the 88 cross edges x[o][h].
Constraints (all necessary for a leaf-11 counterexample):
  * delta(G) >= 9;  e(G) <= 102  (i.e. #cross edges <= 52 - e(G[O]));
  * K9-free (every 9-set S u T, S a clique of G[O], T a clique of H, misses a cross edge);
  * chi(G) >= 10, EXACTLY: every 9-colouring of H is, up to colour names, the 6 K6 singletons plus one of the 5
    partitions of C5 into {v},{pair},{pair}.  For each such partition j and each proper colouring c_W of G[W] by the 9
    labelled classes, either some w is adjacent to class c_W(w), or some i in I is adjacent to every class still
    available to it (not used on its W-neighbours).  This is exactly "no extension of the H-colouring j to G".
  * optional symmetry breaking: K6 columns lex non-increasing (S6 acts on K6; valid).
Optional extra constraints (flags): --nodom (no dominated non-neighbour; fact (a)).
Output: one JSON line per case.
"""
import sys, json, time, argparse
from itertools import combinations, product
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

K6 = list(range(6)); C = [6, 7, 8, 9, 10]
H_EDGES = set()
for u, v in combinations(range(11), 2):
    if u < 6 or v < 6:
        H_EDGES.add((u, v))
for k in range(5):
    a, b = C[k], C[(k + 1) % 5]; H_EDGES.add((min(a, b), max(a, b)))
assert len(H_EDGES) == 50
HADJ = {h: set() for h in range(11)}
for u, v in H_EDGES:
    HADJ[u].add(v); HADJ[v].add(u)
W = list(range(5)); I = list(range(5, 8)); O = list(range(8))


def h_cliques(m):
    out = []
    for T in combinations(range(11), m):
        if all((min(a, b), max(a, b)) in H_EDGES for a, b in combinations(T, 2)):
            out.append(T)
    return out


def partitions_H():
    """the 5 partitions: list of 9 classes (tuples of H-vertices)."""
    P = []
    for j in range(5):
        cls = [(h,) for h in K6]
        cls.append((C[j],))
        cls.append(tuple(sorted((C[(j + 1) % 5], C[(j + 3) % 5]))))
        cls.append(tuple(sorted((C[(j + 2) % 5], C[(j + 4) % 5]))))
        for cl in cls:
            for a, b in combinations(cl, 2):
                assert (min(a, b), max(a, b)) not in H_EDGES
        P.append(cls)
    return P


def build(M, symbreak=True, nodom=False, extra_edges_slack=0, drop_k9=False):
    Mset = set(tuple(p) for p in M)
    OE = set(p for p in combinations(O, 2) if not (p[0] in I and p[1] in I) and p not in Mset)
    OADJ = {o: set() for o in O}
    for a, b in OE:
        OADJ[a].add(b); OADJ[b].add(a)
    y = len(OE)
    pool = IDPool()
    x = {(o, h): pool.id(("x", o, h)) for o in O for h in range(11)}
    cl = []
    # pair aux
    def lit(o, cls):
        if len(cls) == 1:
            return x[(o, cls[0])]
        p = pool.id(("p", o, cls))
        return p
    pairs_defined = set()
    P = partitions_H()
    for cls9 in P:
        for c in cls9:
            if len(c) == 2:
                for o in O:
                    if (o, c) not in pairs_defined:
                        pairs_defined.add((o, c))
                        cl.append([-pool.id(("p", o, c)), x[(o, c[0])], x[(o, c[1])]])
    # colouring clauses
    zdef = set()
    ncol = 0
    WE = [(a, b) for a, b in OE if a in W and b in W]
    for j, cls9 in enumerate(P):
        for cw in product(range(9), repeat=5):
            if any(cw[a] == cw[b] for a, b in WE):
                continue
            clause = [lit(w, cls9[cw[w]]) for w in W]
            for i in I:
                A = tuple(sorted(set(range(9)) - {cw[w] for w in OADJ[i]}))
                z = pool.id(("z", i, j, A))
                if (i, j, A) not in zdef:
                    zdef.add((i, j, A))
                    for k in A:
                        cl.append([-z, lit(i, cls9[k])])
                clause.append(z)
            cl.append(clause); ncol += 1
    # degrees
    for o in O:
        need = 9 - len(OADJ[o])
        if need > 0:
            enc = CardEnc.atleast([x[(o, h)] for h in range(11)], bound=need, vpool=pool, encoding=EncType.seqcounter)
            cl.extend(enc.clauses)
    for h in C:
        cl.append([x[(o, h)] for o in O])
    maxcross = 52 - y + extra_edges_slack
    enc = CardEnc.atmost([x[(o, h)] for o in O for h in range(11)], bound=maxcross, vpool=pool, encoding=EncType.seqcounter)
    cl.extend(enc.clauses)
    # K9-free
    nk9 = 0
    if not drop_k9:
        for s in range(1, 7):
            Sc = [S for S in combinations(O, s) if all((a, b) in OE for a, b in combinations(S, 2))]
            if not Sc:
                continue
            Tc = h_cliques(9 - s)
            for S in Sc:
                for T in Tc:
                    cl.append([-x[(o, h)] for o in S for h in T]); nk9 += 1
    # no dominated non-neighbour (fact (a)), optional
    if nodom:
        # vertex sets: H vertices and O vertices; adjacency literal
        def adjlit(u, v):  # u, v in 0..18 ; returns True/False/literal
            if u > v: u, v = v, u
            if v < 11:
                return (u, v) in H_EDGES
            if u < 11:
                return x[(v - 11, u)]
            return (u - 11, v - 11) in OE
        allv = range(19)
        for u in allv:
            for v in allv:
                if u == v: continue
                a = adjlit(u, v)
                if a is True: continue
                # forbid: u !~ v and N(u) subset N(v)
                # clause: (u~v) or OR_{w != u,v} (u~w and not v~w)
                d = []
                if a is not False: d.append(a)
                ok = False
                for w in allv:
                    if w in (u, v): continue
                    au = adjlit(u, w); av = adjlit(v, w)
                    if au is False or av is True: continue
                    if au is True and av is False: ok = True; break
                    if au is True: d.append(-av)
                    elif av is False: d.append(au)
                    else:
                        t = pool.id(("dm", u, v, w)); d.append(t)
                        cl.append([-t, au]); cl.append([-t, -av])
                if not ok:
                    cl.append(d)
    if symbreak:
        # Double-lex (valid jointly): the lex-largest matrix x (row-major, rows o = 0..7, columns h = 0..10) in
        # an orbit has (i) non-increasing K6 columns (S6 on K6) and (ii) non-increasing rows inside each block of
        # interchangeable O-vertices (twins of G[O] on the same side W or I: the transposition fixes G[O]).
        def lexge(a, b, tag):
            e = [pool.id(("lex", tag, t)) for t in range(len(a) + 1)]
            cl.append([e[0]])
            for t in range(len(a)):
                cl.append([-e[t], a[t], -b[t]])
                cl.append([-e[t], -a[t], -b[t], e[t + 1]])
                cl.append([-e[t], a[t], b[t], e[t + 1]])
        for side in (W, I):
            for k in range(len(side) - 1):
                for k2 in range(k + 1, len(side)):
                    o1, o2 = side[k], side[k2]
                    if OADJ[o1] - {o2} == OADJ[o2] - {o1}:
                        # o1 < o2 twins: only consecutive members of a class are needed, but all pairs are valid
                        lexge([x[(o1, h)] for h in range(11)], [x[(o2, h)] for h in range(11)], ("row", o1, o2))
        for h in range(5):
            a = [x[(o, h)] for o in O]; b = [x[(o, h + 1)] for o in O]
            e = [pool.id(("lex", h, t)) for t in range(9)]
            cl.append([e[0]])
            for t in range(8):
                cl.append([-e[t], a[t], -b[t]])
                cl.append([-e[t], -a[t], -b[t], e[t + 1]])
                cl.append([-e[t], a[t], b[t], e[t + 1]])
    return cl, x, OE, ncol, nk9, maxcross


def decode(model, x, OE):
    ms = set(l for l in model if l > 0)
    edges = set(H_EDGES)
    for a, b in OE:
        edges.add((a + 11, b + 11))
    for (o, h), v in x.items():
        if v in ms:
            edges.add((h, o + 11))
    return sorted(edges)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cases"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--end", type=int, default=10**9)
    ap.add_argument("--nosym", action="store_true"); ap.add_argument("--nodom", action="store_true")
    ap.add_argument("--slack", type=int, default=0); ap.add_argument("--dropk9", action="store_true")
    ap.add_argument("--solver", default="cadical153"); ap.add_argument("--maxmodels", type=int, default=1)
    args = ap.parse_args()
    lines = open(args.cases).read().split("\n")
    lines = [l for l in lines if l.strip()]
    for ci in range(args.start, min(args.end, len(lines))):
        case = json.loads(lines[ci])
        t0 = time.time()
        cl, x, OE, ncol, nk9, maxcross = build(case["M"], symbreak=not args.nosym, nodom=args.nodom,
                                               extra_edges_slack=args.slack, drop_k9=args.dropk9)
        models = []
        with Solver(name=args.solver, bootstrap_with=cl) as s:
            while len(models) < args.maxmodels and s.solve():
                m = s.get_model()
                models.append(decode(m, x, OE))
                s.add_clause([-v if v in set(m) else v for v in x.values()])
        print(json.dumps({"case": ci, "r": case["r"], "M": case["M"], "colclauses": ncol, "k9clauses": nk9,
                          "maxcross": maxcross, "nclauses": len(cl), "sat": len(models) > 0,
                          "models": models, "sec": round(time.time() - t0, 2)}), flush=True)
