"""Discovery (exhaustive, exact integers): for each k, the smallest n at which conjecture (2.34) fails, and one witness
(i, t) at that n. At p = 1/2, I_n(i) - I_n(j) = (P_n(i) - P_n(j)) / 2^(n-2) with P_n(i) = N(i-1) N(n-i) (PROOF_DRAFT §0).
(2.34) fails at n iff there are t >= 2 and j = tk+1 < i <= floor(n/2) with P_n(i) <= P_n(j); for each n we use suffix
minima of P_n over i, so every (t, i) pair is covered. Writes certificates/first_counterexamples.json.
First-half convention (Yao 2011, Ch. 2 preamble, p. 10, states both): 'floor' = n >= 2i (default), 'ceil' = i <= ceil(n/2)
(differs for odd n: the middle component is admissible only under 'ceil').
Usage: python3 verify/find_first.py KMIN KMAX [floor|ceil] [OUT_JSON]"""
import sys, json, time, math
kmin, kmax = int(sys.argv[1]), int(sys.argv[2])
conv = sys.argv[3] if len(sys.argv) > 3 else "floor"
assert conv in ("floor", "ceil")
out_path = sys.argv[4] if len(sys.argv) > 4 else ("certificates/first_counterexamples.json" if conv == "floor"
                                                  else "certificates/first_counterexamples_ceil.json")
try:
    certs = {c["k"]: c for c in json.load(open(out_path))}
except FileNotFoundError:
    certs = {}
for k in range(kmin, kmax + 1):
    t0 = time.time()
    N = [2 ** m for m in range(k)]
    n = 2 * k + 1
    while True:
        while len(N) <= n:
            N.append(sum(N[-k:]))
        h = n // 2 if conv == "floor" else (n + 1) // 2
        P = [None] + [N[i - 1] * N[n - i] for i in range(1, h + 1)]       # P[i], 1 <= i <= h
        # suffix minima: best[i] = (min P over i' >= i, argmin)
        best = [None] * (h + 2); cur = None
        for i in range(h, 0, -1):
            if cur is None or P[i] <= cur[0]:
                cur = (P[i], i)
            best[i] = cur
        hit = None
        for t in range(2, n // k + 1):
            j = t * k + 1
            if j + 1 > h:
                break
            m, i = best[j + 1]
            if m <= P[j]:
                hit = (t, j, i, m < P[j]); break
        if hit:
            t, j, i, strict = hit
            # relative gaps as exact log10 values (floats underflow for large k):
            # g_P = (P_j - P_i)/P_j ; g_I = (I_j - I_i)/I_j with 2^(n-1) I_x = 2 P_x - N(n)  (Lemma 0 at p = 1/2)
            lg = lambda a, b: math.log10(a) - math.log10(b)
            gP = lg(P[j] - P[i], P[j]) if strict else None
            gI = lg(2 * (P[j] - P[i]), 2 * P[j] - N[n]) if strict else None
            certs[k] = dict(k=k, n=n, i=i, t=t, j=j, strict=strict, convention=conv, log10_rel_gap_P=gP, log10_rel_gap_BI=gI)
            print(f"k={k}: first failure n={n}, i={i}, t={t}, j={j}, strict={strict}, log10 rel gap (BI) {gI:.2f} "
                  f"({time.time() - t0:.1f}s)", flush=True)
            break
        n += 1
json.dump([certs[k] for k in sorted(certs)], open(out_path, "w"), indent=1)
