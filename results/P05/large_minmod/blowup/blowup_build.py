"""Build the fine cover of [1, T*t] from a block-level gadget list and check it literally."""
import sys, pickle, collections, json
def P1(t, i, j, ex, ey, dl): return [((i-1)*t + 1 + ex + s, j*t + ey - s, 2) for s in range(t + dl)]
def SP(t, xr, ex, dr, rho, c, ey, h):
    X = (xr-2)*t + 1 + ex; L = (3*t + dr - rho + 2)//3
    return [(X + rho + 3*s, (c-1)*t + 1 + ey + s, h) for s in range(L)]
def mirror(T, t, cls):
    N = T*t + 1; out = []
    for a, b, h in cls:
        m = b - a; last = a + (h-1)*m; out.append((N - last, N - last + m, h))
    return out
def build(T, t, sol):
    cl = []
    for k, a in sol:
        if k == "P1": c = P1(t, *a)
        elif k == "Q2": c = [(a[0]*t + 1, a[1]*t + 1, 2)]
        elif k == "Q3": c = [(a[0]*t + 1, a[1]*t + 1, 3)]
        else:
            c = SP(t, *a)
            if k == "Sm": c = mirror(T, t, c)
        cl += c
    return cl
def check(T, t, sol):
    n = T*t; cl = build(T, t, sol)
    cnt = collections.Counter(); mods = collections.Counter(); bad = 0
    for a, b, h in cl:
        m = b - a
        if not (1 <= a <= m) or a + (h-1)*m > n or a + h*m <= n: bad += 1
        for p in range(a, a + h*m, m): cnt[p] += 1
        mods[m] += 1
    unc = sum(1 for p in range(1, n+1) if cnt[p] == 0); dbl = sum(1 for p in cnt if cnt[p] > 1)
    dm = sum(1 for m in mods if mods[m] > 1)
    return dict(t=t, n=n, classes=len(cl), invalid=bad, uncovered=unc, double=dbl, dupmod=dm, minmod=min(mods)), cl
if __name__ == "__main__":
    T = int(sys.argv[1]); sol = pickle.load(open(sys.argv[2], "rb"))
    for t in [int(x) for x in sys.argv[3].split(",")]:
        r, cl = check(T, t, sol); print(r)
        if "--dump" in sys.argv:
            json.dump({"n": r["n"], "min_modulus": r["minmod"], "classes": sorted([[a, b - a] for a, b, h in cl], key=lambda x: x[1])}, open(f"cover_T{T}_t{t}.json", "w"))
