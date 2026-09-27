"""Probe (not a verifier): at p = 1/2, sign(I_n(i) - I_n(j)) = sign(N(i-1)N(n-i) - N(j-1)N(n-j)), where N(m) = number of
binary strings of length m with no k consecutive zeros (N(m) = 2^m for m < k, N(m) = N(m-1)+...+N(m-k) for m >= k).
(1) k = 2: test (2.34) exhaustively for n <= 600.  (2) k = 3: extend beyond the n <= 91 cap of the original run: for which
j = 3t+1 does I_n(i) < I_n(j) occur with i = floor(n/2), n <= 600."""
def Nseq(k, M):
    N = [2 ** m for m in range(min(k, M + 1))]
    for m in range(k, M + 1):
        N.append(sum(N[m - k:m]))
    return N
for k in (2,):
    N = Nseq(k, 700); fails = 0; checks = 0
    for n in range(2 * k + 1, 601):
        h = n // 2
        for t in range(2, n // k + 1):
            j = t * k + 1
            for i in range(j + 1, h + 1):
                checks += 1
                if not N[i - 1] * N[n - i] > N[j - 1] * N[n - j]:
                    fails += 1
    print(f"k={k}: (2.34) checks {checks}, failures {fails} (n <= 600, i <= floor(n/2))")
k = 3; N = Nseq(k, 700)
fail_js = {}
for n in range(10, 601):
    i = n // 2
    for t in range(2, n // k + 1):
        j = t * k + 1
        if j < i and N[i - 1] * N[n - i] < N[j - 1] * N[n - j]:
            fail_js.setdefault(t, []).append(n)
for t in sorted(fail_js):
    ns = fail_js[t]
    print(f"k=3, t={t:3d} (j={3*t+1}): fails at i=floor(n/2) for {len(ns)} n in [{ns[0]}, {ns[-1]}]; "
          f"all n from {ns[0]} to 600? {ns == list(range(ns[0], 601))}")
