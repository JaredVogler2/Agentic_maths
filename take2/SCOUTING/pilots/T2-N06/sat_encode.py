"""sat_encode.py -- CNF for "exists a word of length L over [n] containing every permutation of [n] as a subsequence".
Variables X[q][c] (letter c at position q, q = 1..L). R[S][p] => every ordering of S embeds in w[1..p].
T[S][x][p] => some q <= p has w[q] = x and R[S\\x][q-1].  Clauses encode only the needed direction:
  R[S][p] -> T[S][x][p] (x in S);  T[S][x][p] -> T[S][x][p-1] v X[p][x];  T[S][x][p] -> T[S][x][p-1] v R[S\\x][p-1].
Pruning (sound given the published lower bounds A[k] = a(k), k < n): R[S][p] is false for p < a(|S|); a universal word
has g(S) <= L - a(n-|S|) for every S (all orderings of the complement must fit after the worst ordering of S), so we
assert R[S][L - a(n-|S|)] for every S and treat R[S][p] as true above that point.
Symmetry breaking: first occurrences appear in order 1, 2, ..., n.  Optional: fix letters (dict pos->letter).
Usage: python3 sat_encode.py n L out.cnf [fixfile]   (fixfile lines: 'pos letter', 1-based, letters 1..n)"""
import sys
A = [0, 1, 3, 7, 12, 19, 28, 39, 52, 66]
def encode(n, L, fixed=None, symbreak=True):
    nv = [0]; clauses = []
    def new():
        nv[0] += 1; return nv[0]
    X = [[None] * n for _ in range(L + 1)]
    for q in range(1, L + 1):
        for c in range(n): X[q][c] = new()
        clauses.append([X[q][c] for c in range(n)])
        for c in range(n):
            for d in range(c + 1, n): clauses.append([-X[q][c], -X[q][d]])
    if fixed:
        for q, c in fixed.items(): clauses.append([X[q][c]])
    full = (1 << n) - 1
    lo = lambda S: A[bin(S).count('1')] if bin(S).count('1') < n else 0
    hi = lambda S: L - A[n - bin(S).count('1')]
    R = {}
    for S in range(1, full + 1):
        for p in range(max(lo(S), 1), hi(S) + 1): R[(S, p)] = new()
        clauses.append([R[(S, hi(S))]])
    def Rlit(S, p):          # returns literal, True or False
        if S == 0: return True
        if p < lo(S) or p < 1: return False
        if p > hi(S): return True
        return R[(S, p)]
    for S in range(1, full + 1):
        for x in range(n):
            if not S >> x & 1: continue
            Sp = S ^ (1 << x)
            pmin = (lo(Sp) if Sp else 0) + 1      # earliest q with R[S\x][q-1] possibly true
            T = {}
            for p in range(pmin, hi(S) + 1): T[p] = new()
            for p in range(max(lo(S), 1), hi(S) + 1):
                clauses.append([-R[(S, p)], T[p]] if p >= pmin else [-R[(S, p)]])
            for p in range(pmin, hi(S) + 1):
                prev = T.get(p - 1)
                c1 = [-T[p], X[p][x]] + ([prev] if prev else [])
                clauses.append(c1)
                r = Rlit(Sp, p - 1)
                if r is True: continue
                if r is False: clauses.append([-T[p]] + ([prev] if prev else [])); continue
                clauses.append([-T[p], r] + ([prev] if prev else []))
    if symbreak:   # F[q][c]: letter c occurs in w[1..q]; first occurrence of c+1 after first occurrence of c
        F = [[None] * n for _ in range(L + 1)]
        for q in range(1, L + 1):
            for c in range(n):
                F[q][c] = new()
                clauses.append([-X[q][c], F[q][c]])
                if q > 1: clauses.append([-F[q - 1][c], F[q][c]]); clauses.append([-F[q][c], F[q - 1][c], X[q][c]])
                else: clauses.append([-F[q][c], X[q][c]])
        for q in range(1, L + 1):
            for c in range(1, n):
                clauses.append([-X[q][c], F[q - 1][c - 1]] if q > 1 else [-X[q][c]])
    return nv[0], clauses, X
if __name__ == '__main__':
    n, L, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    fixed = None
    if len(sys.argv) > 4:
        fixed = {}
        for line in open(sys.argv[4]):
            if line.strip() and not line.startswith('#'):
                q, c = line.split(); fixed[int(q)] = int(c) - 1
    nvars, cls, X = encode(n, L, fixed)
    with open(out, 'w') as f:
        f.write(f"p cnf {nvars} {len(cls)}\n")
        f.write('\n'.join(' '.join(map(str, c)) + ' 0' for c in cls)); f.write('\n')
    print(f"n={n} L={L} vars={nvars} clauses={len(cls)}", file=sys.stderr)
