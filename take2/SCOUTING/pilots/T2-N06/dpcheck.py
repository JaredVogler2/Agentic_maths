"""dpcheck.py -- pure-Python subset-DP containment test (third implementation, used for cross-checks).
universal(n, word) -> (is_universal, g_full). word: list of ints in 1..n."""
def universal(n, word):
    L = len(word)
    nxt = [[L] * (n + 1) for _ in range(L + 1)]
    for p in range(L - 1, -1, -1):
        nxt[p] = nxt[p + 1][:]
        nxt[p][word[p]] = p
    INF = L + 1
    g = [0] * (1 << n)
    for S in range(1, 1 << n):
        best = 0
        for x in range(n):
            if S >> x & 1:
                pv = g[S ^ (1 << x)]
                q = INF if pv >= L or nxt[pv][x + 1] >= L else nxt[pv][x + 1] + 1
                best = max(best, q)
        g[S] = best
    return g[-1] <= L, g[-1]
def parse(s):
    return [int(c) if c.isdigit() else ord(c) - ord('a') + 10 for c in s.strip()]
if __name__ == '__main__':
    import sys
    n = int(sys.argv[1]); w = parse(sys.argv[2])
    print(n, len(w), universal(n, w))
