"""Independent plain-Python check of every surviving template in fp_exact.pkl / fpq5.pkl.

For each survivor T with template (L, classes) it checks, without CP-SAT:
  * the classes r mod d (d | L, d >= 2) partition Z/L exactly;
  * every single modulus d lies in T and singles are pairwise distinct;
  * every lane (d, U) has U alive, d*U inside T (cells and residues) and d*mu(U) >= mu(T);
  * lifted lane sets are pairwise disjoint and contain no single modulus, tested on explicit moduli
    d*2^x*3^y*c for x, y <= 8 and c in a set of cofactors prime to 6 (and to 5 for the residue version).
"""
import pickle, sys, itertools
sys.path.insert(0, '.')
import typesys, typesys_q

def members(T, mod, bound):
    """All moduli <= bound in type T."""
    return {q for q in range(2, bound + 1) if mod.in_type(q, T)}

def check(pkl, mod):
    alive, found = pickle.load(open(pkl, 'rb'))
    bound = 20000
    mem = {}
    def M(U):
        if U not in mem:
            mem[U] = members(U, mod, bound)
        return mem[U]
    for T in alive:
        L, res = found[T]
        cov = [0] * L
        singles, lanes = [], []
        for kind, d, r, U in res:
            assert L % d == 0 and d >= 2 and 0 <= r < d
            for s in range(r, L, d):
                cov[s] += 1
            if kind == 'S':
                assert mod.in_type(d, T), (T, d)
                singles.append(d)
            else:
                assert U in alive
                lanes.append((d, U))
        assert all(c == 1 for c in cov), T
        assert len(set(singles)) == len(singles)
        lifted = []
        for d, U in lanes:
            S = {d * q for q in M(U) if d * q <= bound}
            assert all(mod.in_type(q, T) for q in S), (T, d, U)
            assert d * U[-1] >= T[-1]
            lifted.append(S)
        for a, b in itertools.combinations(lifted, 2):
            assert not (a & b)
        for S in lifted:
            assert not (S & set(singles))
    return len(alive), max(T[-1] for T in alive)

print('valuation library:', check('fp_exact.pkl', typesys))
print('mod-5 residue library:', check('fpq5.pkl', typesys_q))
