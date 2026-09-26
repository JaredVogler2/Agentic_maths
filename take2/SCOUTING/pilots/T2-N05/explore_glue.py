"""Search for small quotients Q = (H1 + H2) / {a_i ~ b_{sigma(i)}} of two Petersen pieces (optionally with edges deleted
inside the merge sets) that have NO nowhere-zero Z2xZ2-flow and whose merge sets hit every cycle of length <= 6.
Q has a NZ Z2^2-flow  <=>  some boundary pattern is realisable in both pieces (beta_1 at a_i equals beta_2 at b_sigma(i))."""
import itertools, time, sys
import networkx as nx
from pysat.solvers import Solver
from snarklib import petersen

def boundary_patterns(n, E, S):
    """set of tuples beta in {0..3}^k (Z2^2 as 2 bits) with sum 0 realisable by a nowhere-zero Z2^2 function on E whose
    boundary is beta on S and 0 elsewhere."""
    m = len(E); P = lambda i: 2 * i + 1; Qv = lambda i: 2 * i + 2
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E): inc[u].append(i); inc[v].append(i)
    base = [[P(i), Qv(i)] for i in range(m)]
    nxt = [2 * m]
    def newv(): nxt[0] += 1; return nxt[0]
    acc_vars = {}
    def xor_acc(lits, cl):
        acc = lits[0]
        for l in lits[1:]:
            t = newv(); cl.extend([[-t, acc, l], [-t, -acc, -l], [t, -acc, l], [t, acc, -l]]); acc = t
        return acc
    cl = list(base); outs = {}
    for v in range(n):
        if not inc[v]: continue
        ap = xor_acc([P(i) for i in inc[v]], cl); aq = xor_acc([Qv(i) for i in inc[v]], cl)
        if v in S: outs[v] = (ap, aq)
        else: cl.append([-ap]); cl.append([-aq])
    res = set()
    with Solver(name='glucose4', bootstrap_with=cl) as s:
        for beta in itertools.product(range(4), repeat=len(S)):
            x = 0
            for b in beta: x ^= b
            if x: continue
            assum = []
            for v, b in zip(S, beta):
                ap, aq = outs[v]; assum += [ap if b & 1 else -ap, aq if b & 2 else -aq]
            if s.solve(assumptions=assum): res.add(beta)
    return res

def short_cycles(G, maxlen=6):
    out = []
    for c in nx.simple_cycles(G.to_directed()):
        if 3 <= len(c) <= maxlen: out.append(frozenset(c))
    return set(out)

n, E = petersen(); PG = nx.Graph(E); SC = short_cycles(PG)
k = int(sys.argv[1]) if len(sys.argv) > 1 else 3
maxD = int(sys.argv[2]) if len(sys.argv) > 2 else 99
tlim = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
t0 = time.time()
pieces = []   # (S tuple, D tuple, patterns)
for S in itertools.combinations(range(10), k):
    inner = [e for e in E if e[0] in S and e[1] in S]
    if time.time() - t0 > tlim: print('time limit hit at S =', S); break
    for r in range(min(len(inner), maxD) + 1):
        for D in itertools.combinations(inner, r):
            H = PG.copy(); H.remove_edges_from(D)
            # every cycle of length <= 6 in H must meet S (cycles of H are cycles of P avoiding D)
            if any(not (c & set(S)) for c in SC): continue
            HE = [e for e in E if e not in D]
            B = boundary_patterns(n, HE, S)
            pieces.append((S, D, frozenset(B)))
print('k=%d: transversal pieces (S,D) = %d, pattern-set sizes: %s  (%.1fs)' % (k, len(pieces), sorted(set(len(p[2]) for p in pieces)), time.time() - t0))
full = 4 ** (k - 1) - 1
from collections import Counter
print('pattern-set size distribution (size: count):', sorted(Counter(len(p[2]) for p in pieces).items()), ' max possible =', full)
print('pieces with |B| <= full/2 (necessary for a disjoint pair):', sum(1 for p in pieces if 2 * len(p[2]) <= full))
if min(len(p[2]) for p in pieces) * 2 > full: print('=> no two pieces can have disjoint pattern sets: every 2-piece gluing has a NZ Z2^2-flow'); sys.exit(0)
found = []
perms = list(itertools.permutations(range(k)))
for (S1, D1, B1), (S2, D2, B2) in itertools.product(pieces, repeat=2):
    for sg in perms:
        # merged vertex i: a = S1[i], b = S2[sg[i]]; need beta1[i] == beta2[sg[i]]
        mapped = set(tuple(b2[sg[i]] for i in range(k)) for b2 in B2)
        if not (B1 & mapped):
            found.append((S1, D1, S2, D2, sg))
print('gluings with no NZ4F: %d  (%.1fs)' % (len(found), time.time() - t0))
for f in found[:10]: print('  ', f)
