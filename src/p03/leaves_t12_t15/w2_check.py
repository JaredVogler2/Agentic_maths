"""Check of Steps 3-5 of case (0,1,0), sub-case A, W2 (w ~ z1, z2 and all of I; D = N(w) n R a 5-clique).
For every 5-clique D of R and every s outside D, list the 6-sets C of R with s in C and C not containing D such that
  (alpha)  for every 6-colouring M of R - s, the colour sets M(C - s) and M(D) coincide (both rainbow).
Then test whether three sets C_1, C_2, C_3 can exist with: each C_i satisfies (alpha) for every s in C_i - D,
each vertex outside D lies in exactly one C_i, each vertex of D in exactly two.  Expected: impossible."""
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lemmas_t15 import dg7, adjacency, partitions, cliques

for m in (1, 2, 3):
    E, P = dg7(m); V = list(range(13)); A = adjacency(V, E)
    cols = {}
    for s in V:
        Vs = [v for v in V if v != s]
        cols[s] = [{v: j for j, c in enumerate(Pm) for v in c} for Pm in partitions(Vs, adjacency(Vs, E), 6)]
    K5 = cliques(V, A, 5)
    total_alpha, feasible = 0, 0
    for D in K5:
        out = [v for v in V if v not in D]
        # D must be rainbow in every 6-colouring of R - s, s outside D (it is a clique, so automatic)
        valid = []        # sets C (size 6, not containing D, meeting V1) valid for all s in C - D
        for C in itertools.combinations(V, 6):
            C = set(C)
            if D <= C or not (C - D): continue
            ok = True
            for s in C - D:
                for M in cols[s]:
                    if {M[v] for v in C - {s}} != {M[v] for v in D} or len({M[v] for v in C - {s}}) != 5:
                        ok = False; break
                if not ok: break
            if ok: valid.append(frozenset(C))
        total_alpha += len(valid)
        for T in itertools.combinations_with_replacement(valid, 3):
            mult = {v: sum(v in C for C in T) for v in V}
            if all(mult[v] == (2 if v in D else 1) for v in V): feasible += 1
    print(f'm={m}: {len(K5)} 5-cliques D; {total_alpha} (D, C) with C valid for all its V1-vertices; '
          f'feasible triples: {feasible}', flush=True)
