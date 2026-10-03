"""Exact table of E[W_n^k] (k=1..4, n=1..NMAX) for the certificate instances: ratio F/F0 and F/Fu."""
from fractions import Fraction as Fr
from exact import *
import sys
def lindley_all(F, G, nmax, ks):
    D = {}
    for v, pv in G.items():
        for u, pu in F.items(): D[v - u] = D.get(v - u, 0) + pv * pu
    W = {Fr(0): Fr(1)}; out = {}
    for n in range(1, nmax + 1):
        N = {}
        for w, pw in W.items():
            for d, pd in D.items():
                x = max(w + d, Fr(0)); N[x] = N.get(x, 0) + pw * pd
        W = N; out[n] = {k: sum(p * w ** k for w, p in W.items()) for k in ks}
    return out
INST = {
 "C1C2": dict(c2=Fr(1, 10), M=Fr(6, 5), G={Fr(0): Fr(1, 5), Fr(9, 8): Fr(4, 5)},
              Fs={"F_A": {Fr(2, 5): Fr(5, 23), Fr(7, 6): Fr(18, 23)}, "F_B": {Fr(1, 5): Fr(5, 37), Fr(9, 8): Fr(32, 37)}}),
 "C3": dict(c2=Fr(1, 10), M=Fr(7, 5), G={Fr(27, 50): Fr(19, 55), Fr(109, 100): Fr(36, 55)},
            Fs={"F_C": {Fr(0): Fr(511, 5661), Fr(51, 50): Fr(50, 459), Fr(111, 100): Fr(800, 999)}}),
}
if __name__ == "__main__":
    nmax = int(sys.argv[1]); ks = (1, 2, 3, 4)
    for name, I in INST.items():
        c2, M, G = I["c2"], I["M"], I["G"]
        r0 = lindley_all(F0(c2), G, nmax, ks); ru = lindley_all(Fu(c2, M), G, nmax, ks)
        print(f"== {name}: c2={c2} M={M} G={ {str(a): str(b) for a, b in G.items()} }  F0={ {str(a): str(b) for a, b in F0(c2).items()} } Fu={ {str(a): str(b) for a, b in Fu(c2, M).items()} }")
        print("   E[W_n(Fu)^k] <= E[W_n(F0)^k]?  n: " + " ".join(f"{n}:" + "".join("y" if ru[n][k] <= r0[n][k] else "N" for k in ks) for n in range(1, nmax + 1)))
        for fn, F in I["Fs"].items():
            assert in_P2(F, c2, M)
            r = lindley_all(F, G, nmax, ks)
            print(f"   {fn}={ {str(a): str(b) for a, b in F.items()} }")
            for n in range(1, nmax + 1):
                print(f"     n={n:2d} " + " ".join(f"k{k}: F/F0-1={float(r[n][k]/r0[n][k]-1):+.4e} F/Fu-1={float(r[n][k]/ru[n][k]-1):+.4e}" for k in ks))
