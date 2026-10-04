# Summarize rt_check output for the 10-vertex data: counts, flags, pair tests, facet histogram, distinctness,
# and comparison with the discovery's per-type list and histogram.
import sys, collections, re
files = sys.argv[1:-1]; disc = sys.argv[-1]   # disc = discovery's hulls.out (histogram line)
rows = [l.split() for f in files for l in open(f)]
n = len(rows); print("polytopes checked:", n)
flags = [r for r in rows if r[3] != '0']; print("flagged (degenerate / non-vertex / ridge / Euler / degree):", len(flags))
hist = collections.Counter(int(r[2]) for r in rows); print("facet histogram (exact):", dict(sorted(hist.items())))
p16 = [r[0] for r in rows if r[4] == '1']; print("types with two disjoint stable sets of size 16:", len(p16), p16[:5])
p15 = sorted(r[0] for r in rows if r[5] == '1'); print("types with two disjoint stable sets of size 15 (bound 30):", len(p15), p15)
print("  of which facet counts:", collections.Counter(int(r[2]) for r in rows if r[5] == '1'))
print("types with >= 32 facets:", sum(1 for r in rows if int(r[2]) >= 32))
canon = collections.Counter((r[1], r[6]) for r in rows); dup = [c for c, k in canon.items() if k > 1]
print("distinct canonical forms:", len(canon), " duplicated forms:", len(dup))
txt = open(disc).read(); m = re.search(r"facet-count histogram: (\{.*\})", txt)
dh = eval(m.group(1)); print("discovery float-hull histogram equals exact histogram:", dh == dict(hist))
