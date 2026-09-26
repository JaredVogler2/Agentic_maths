# take2 T2-R06 audit: read-only check of the GPT "recursive boundary" strata vs FROZEN 7.2 s-fibres (k=3, m=0).
import sys; sys.path.insert(0, '/home/user/Agentic_maths/src')
from p06 import gogmagog as gm
k = 3
def s_gog(d, n):   # FROZEN 4.2: #{i in [1,n+1-k] : d_{i,k} = k+i-1}
    return sum(1 for i in range(1, n+2-k) if d[i-1][k-1] == k+i-1)
for n in range(4, 8):
    G = list(gm.iter_gog_trapezoids(n, k)); M = list(gm.iter_magog_trapezoids(n, k))
    prev = gm.count_dp('gog', n-1, k)
    S1 = [d for d in G if s_gog(d, n) == 1]
    D2 = [d for d in G if d[1][0] == 2]
    C2 = [c for c in M if c[2][1] == 2]
    # FROZEN 7.2 Gog map: delete row 1 (no subtraction); GPT map: delete row 1, subtract 1
    img_s1 = {tuple(d[1:]) for d in S1}
    img_d2 = {tuple(tuple(v-1 for v in r) for r in d[1:]) for d in D2}
    ok_s1 = all(gm.is_gog_trapezoid(y, n-1, k) for y in img_s1) and len(img_s1) == prev
    ok_d2 = all(gm.is_gog_trapezoid(y, n-1, k) for y in img_d2) and len(img_d2) == prev
    row2_s1 = {tuple(d[1]) for d in S1}
    s_on_D2 = sorted({s_gog(d, n) for d in D2})
    print(f"n={n} #Gog={len(G)} #Magog={len(M)} #(n-1,3)={prev} | s=1:{len(S1)} row2 set {row2_s1} map-ok {ok_s1} | d21=2:{len(D2)} map-ok {ok_d2} s-values on d21=2 stratum {s_on_D2} | c32=2:{len(C2)} | overlap(s=1,d21=2)={len(set(map(tuple,S1)) & set(map(tuple,D2)))}")
