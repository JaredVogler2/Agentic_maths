# A proposed seven-state critical leaf number of 22

[Problem](README.md) · [Independent counts](SEVEN_COUNTS.md) · [Induction](SEVEN_TAIL.md) · [Full census log](results/seven.txt)

**Computer-assisted proof draft · 27 December 2026.** With the [same tree and convexity definitions](ARGUMENT.md), every unrooted binary phylogenetic tree on n ≥ 22 labelled leaves can, subject to the checks below, be defined by ⌈(n−3)/6⌉ characters of at most seven states. This is the r = 7 case of the conjecture attributed to [Li and Long](https://arxiv.org/abs/2606.06905). The earlier six-state argument and this extension require external review. Publication priority is unknown.

## Both directions of the threshold

Each character distinguishes at most six internal edges by the [state-span forest argument](LOWER.md). Every internal edge must be distinguished. This proves the character count is minimal wherever the construction succeeds. At n = 21 choose the six rooted branches of the snowflake in that argument with leaf counts 3,3,3,4,4,4. Three seven-state characters would have to saturate all 18 edges. The same branch rearrangement preserves each partition and changes a labelled split. Thus the threshold cannot be below 22. This part recovers an existing lower bound.

Write c for the number of cherries and p for the number of pairs of cherry parents sharing a neighbor. At 28 leaves and above, whenever c−p ≥ 6 we may reduce to n−6 leaves. Select six mutually separated cherries and apply the [lift with six pairs](SEVEN_TAIL.md). Each new leaf inherits its mate's states. A single additional character, with six two-leaf states and one remaining state, forces all six attachments. The identity ⌈(n−9)/6⌉ + 1 = ⌈(n−3)/6⌉ closes this step.

It remains to check every tree at 22–27 and those with c−p ≤ 5 at 28–33. For n ≥ 34 the [structural argument](SEVEN_TAIL.md) handles the same low-score class using six colors around bare vertices and capacity six per color. Its only exceptional template needs one reserved edge on an external chain. These cases exhaust the induction.

## The finite part

| Leaves | Required shapes | Needed all state pairs in the split check | Discarded assignments after split checks stalled |
|---:|---:|---:|---:|
| 22 | 52,233 | 1 | 0 |
| 23 | 114,796 | 0 | 0 |
| 24 | 254,371 | 4 | 0 |
| 25 | 565,734 | 4 | 1 |
| 26 | 1,265,579 | 17 | 10 |
| 27 | 2,841,632 | 63 | 14 |
| 28 | 161,087 | 0 | 0 |
| 29 | 222,430 | 0 | 0 |
| 30 | 302,556 | 0 | 0 |
| 31 | 405,608 | 0 | 0 |
| 32 | 536,904 | 0 | 0 |
| 33 | 702,082 | 0 | 0 |
| **Total** | **7,425,012** | **89** | **25** |

The [generator](scripts/seven_generate.cpp) enumerates unordered branches around the leaf centroid using the [earlier encoding](ARGUMENT.md). For orders 28–33 it counts cherry and double-cherry substrings within each branch. Neither pattern can straddle a centroid at these orders. Their combined contribution c−p filters the triples and equal halves. Colorings are proper and contain at most six edges of each color. Removing the edges of one color partitions the taxa into at most seven states.

**Coverage.** The [verifier](scripts/seven_verify.cpp) parses canonical branch order and centroid inequalities, rejects duplicates, and for the restricted orders counts terminal neighbors directly in the internal tree. Its totals must equal the [separate dissymmetry recurrence](SEVEN_COUNTS.md). For 22–27 the sum of the labelled orbit sizes also equals (2n−5)!! at each order. Any labelling is a transport of a witness for its shape.

**Uniqueness.** The generator counts compatible binary realizations by [exhaustive leaf insertion](ARGUMENT.md). It also requires the [partial split proof](CLOSURE.md) to force every internal split. The verification program reruns the split test from the text files. Generation shares that code. The independent evidence comes from insertion versus split propagation, and centroid enumeration versus the dissymmetry recurrence. They share the underlying problem definitions.

**Failure retained.** The first 25-leaf run stopped at shape 182,128. For that assignment even the full state-pair closure stalled. In the revised search such an assignment is logged and another coloring is tried. This happened 25 times across all sizes. Every affected shape obtained a witness passing both tests. A stalled closure alone does not disprove uniqueness. The finite result does not rely on the search always finding a certificate.

## Reproduce

From this folder use Bash, GNU coreutils, Python 3.12, G++ 14 with C++17, the GMP development headers and assertions enabled. Allow about 1 GB for temporary witness files plus memory for duplicate detection. To check one order, append it to the shell command and compare only that order's log. All checks are offline.

```bash
set -euo pipefail
python3 scripts/seven_counts.py | diff -u results/seven_counts.txt -
python3 scripts/seven_tail.py | diff -u results/seven_tail.txt -
d=$(mktemp -d)
bash scripts/seven.sh "$d" | diff -u results/seven.txt -
```

The output includes witness file SHA-256 values, discarded assignments, every case requiring all state pairs, and each order's total. For external review, prioritize an independent reconstruction of the seven-vertex exception, the lift for unresolved competitors, and the exact source statement. The argument gives no claim for arbitrary state counts.
