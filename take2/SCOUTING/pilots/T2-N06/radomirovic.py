"""radomirovic.py -- Radomirovic (EJC 19(4) 2012 #P31) construction, ported line by line from the Maple code of
Yuxuan Yang (Zeilberger EM22 course file https://sites.math.rutgers.edu/~zeilberg/EM22/YuxuanYangSasa.txt, fetched
2026-09-26), which fixes a typo in the paper's main theorem. completeseq(m) returns a word over {0..m-1}."""
import math
def ins(sq, k, v):            # Maple ins(sq,k,n): insert v at 1-based position k
    return sq[:k-1] + [v] + sq[k-1:]
def completeseq(m):
    assert m >= 7
    n = 3 * math.ceil((m - 1) / 3) - 1
    sig = [None, list(range(n)), list(range(n))]            # 1-based: sig[1], sig[2]
    for i in range(3, n):                                    # sig[3..n-1]
        sig.append([(j - i) % n for j in range(3, n + 2)])
    sig.append(list(range(3, n)) + [0, 1, 2])               # sig[n]
    sig.append(list(range(3, n)) + [0, 1, 2])               # sig[n+1]
    x, y = n, n + 1
    med = []
    for j in range(2, (n + 1) // 3):                         # j = 2..(n+1)/3-1
        med += ins(sig[3*j-2], n-1, y) + [x] + sig[3*j-1] + [x] + ins(sig[3*j], 2, y) + [x]
    tau = [x] + sig[1] + [y, x] + sig[2] + [x, y] + sig[3] + [x] + med + sig[n-1] + [y, x] + sig[n] + [x, y] + sig[n+1] + [x]
    if m % 3 == 1:
        return tau
    def drop(t, c):          # Maple loop: delete letter c, shift larger letters down, drop prefix before first c
        out = []; k0 = 0
        for k in range(len(t) - 1, -1, -1):
            if t[k] > c: out.insert(0, t[k] - 1)
            elif t[k] < c: out.insert(0, t[k])
            else: k0 = k
        return out[k0:]
    tau1 = drop(tau, n - 1)
    if m % 3 == 0:
        return tau1
    return drop(tau1, n - 2)
def tostr(word):   # letters 0..m-1 -> '1'..'9','a','b',...
    return ''.join(str(c + 1) if c < 9 else chr(ord('a') + c - 9) for c in word)
if __name__ == '__main__':
    for m in range(7, 14):
        w = completeseq(m)
        bound = math.ceil(m * m - 7 * m / 3 + 19 / 3 - 1e-9)
        print(m, len(w), bound, tostr(w))
