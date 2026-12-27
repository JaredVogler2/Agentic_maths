# Independent check of the two-pair coloring rule

[Research log](README.md) · [Manuscript](MANUSCRIPT.md) · [Code](scripts/four_fitch.cjs) · [Output](results/four_fitch.csv)

**27 December 2026.** On four through nine leaves the test examined 1,392 proper internal-edge colorings in which any two outgoing internal edges at a vertex use different color pairs. Of these, 808 have global loads differing by at most one. All 1,392 systems were convex on exactly one labelled binary tree each. The experiment tests the recovery claim even when the load balance is dropped. It does not settle the general theorem.

## Coverage

Choose a cherry with taxa 0 and 1 and root at its neighbor. Generate all unordered binary shapes on the other taxa by recursively splitting the leaf count, ordering the two codes when their sizes agree. This gives 24 rooted shapes across the six sizes. Every choice of root cherry is represented up to relabelling, possibly with multiple rootings of the same unrooted shape. Color names are 0 through 3 with pairs {0,1} and {2,3}. Fix the root edge color to 0, since interchanging the pairs and swapping within them preserves the conditions. Enumerate the other edge colors, forbidding the incoming color and requiring two outgoing internal edges to use distinct pairs. Further symmetries are retained. Counts refer to colorings, not distinct systems.

## Competitors and convexity

For each size generate all labelled unrooted binary competitors by cutting at taxon 0. At each recursive bipartition of the remaining labels put the least label in the first part to generate each unordered split once. The implementation verifies the expected double factorial. At nine leaves there are 135,135 competitors.

For a character with s states, Fitch's unordered parsimony algorithm computes the minimum number of changes on a tree. The algorithm merges descendant state sets by intersection when possible, otherwise by union with one additional change. The score is at least s−1, and equality holds exactly for convex characters. Indeed removing changed edges leaves monochromatic components. With s−1 changes there is precisely one component per state. Conversely, disjoint state spans can be extended to cover all unassigned vertices by growing one connected state region at a time, leaving exactly s connected regions.

Thus testing every character for score s−1 checks all competitors without propagating partial splits or selecting branch witnesses. The source is binary and convex by construction. A different unresolved competitor would admit a binary refinement different from the source preserving convexity. In 24 negative controls, remove one of the complete set of internal splits of each shape. Each control admits exactly three binary resolutions.

The finite test uses small leaf counts to challenge the general coloring rule. At these sizes a four-character system need not be minimal. The run used a V8 JavaScript engine. Replay from the problem directory with Node.js 18 or later.

```bash
set -eo pipefail
node scripts/four_fitch.cjs | diff -u results/four_fitch.csv -
```
