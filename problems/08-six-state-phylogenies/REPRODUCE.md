# Reproduce the pilot for six-state phylogenetic trees

[Problem](README.md) · [Sources](SOURCES.md)

For the general threshold and the latest manuscript, see [construction and verification](EQUITABLE_TESTS.md) and the [parsimony check](FOUR_FITCH.md). The pilot below reproduces the original shape counts.

Use Python 3.12 with assertions enabled. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
python3 scripts/tree_counts.py > "$d/trees.txt"
diff -u results/tree_counts.txt "$d/trees.txt"
```

Weight leaves by one and internal vertices by zero. Walking toward any branch with more than half the leaves ends at the centroid. A tie corresponds to an edge splitting the leaves equally. The degree-three condition prevents two such edges. Each unordered pair of rooted branches gives a rooted branch, gaining a cherry exactly when both are leaves. At a vertex centroid combine unordered triples of smaller branches. At an edge centroid combine two half-sized branches. This counts shapes only. The code checks the earlier 19–21 totals. A separate enumeration agreed on every cherry bin at 22 and 23.

All checks here are computational, with correlated agent authorship. None has had independent specialist review.
