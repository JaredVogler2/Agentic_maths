import collections, sys
from cw_search import main
found = []
for seed in range(1, 6):
    found += main(seed, 400)
cnt = collections.Counter()
for f in found:
    line, n, k, which, a, b, c = f[:7]
    side = "lower" if b < a else "upper"
    cnt[(line, side, k)] += 1
for key in sorted(cnt): print(key, cnt[key])
ns = collections.Counter((f[0], f[1]) for f in found)
print("by (line, n):", sorted(ns.items()))
