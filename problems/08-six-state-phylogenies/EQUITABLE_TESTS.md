# Reproducing the equitable construction

[Manuscript](MANUSCRIPT.md) · [Research log](README.md) · [Fitch competitor test](FOUR_FITCH.md)

**27 December 2026.** The constructor returns a list of partitions of the taxa. A separate verifier checks what can be deduced from those partitions and the input tree. The proof in the manuscript does not depend on either program.

## Try one tree at two state limits

Start in this problem directory with Bash and Node.js 18 or newer. These scripts use only standard modules. Both inputs describe the same 18-taxon tree. Here and in the manuscript a load is one less than the number of states.

| State cap | Characters | State counts | Separated cherries used | Saved partitions |
|---|---|---|---|---|
| [5](examples/equitable_18_r5.json) | 4 | 5, 4, 5, 5 | 0 | [Direct](results/equitable_18_r5.json) |
| [4](examples/equitable_18_r4.json) | 5 | 4, 4, 4, 4, 4 | 3 | [Reduction](results/equitable_18_r4.json) |

```bash
set -eo pipefail
for r in 5 4; do
  node scripts/equitable.cjs < "examples/equitable_18_r$r.json" | diff -u "results/equitable_18_r$r.json" -
  node scripts/equitable.cjs < "examples/equitable_18_r$r.json" | node scripts/verify_equitable.cjs
done
node scripts/test_equitable.cjs | diff -u results/equitable.csv -
node scripts/four_fitch.cjs | diff -u results/four_fitch.csv -
```

Both examples should print `All internal splits verified in 3 passes.` The last two comparisons are silent on success.

## Interface

Supply [the constructor](scripts/equitable.cjs) with a JSON object containing `edges`, an array of undirected pairs of distinct safe integer vertex IDs, and **one** of the following.

- `m` requests a specific number of characters, from 4 through n−3.
- `r` requests a state limit of at least 4. This mode requires n ≥ 3r+1 and chooses m = ⌈(n−3)/(r−1)⌉.

The graph must be a tree. Degree-one IDs are taxa and all other vertices have degree three. The order of edges can affect the chosen solution. In the returned object, `characters[i][j]` lists the taxa of state j in character i. The variable `removedCherryParents` lists the parents suppressed in the reduction. The program records their stems as cuts of the last color and computes all partitions directly on the original tree. This assigns equal states to both partners in every earlier character.

## What the verifier establishes

[The verifier](scripts/verify_equitable.cjs) reads only `edges` and `characters`. It ignores root choice, colors, reported loads and reduction history. It checks the following sufficient conditions.

1. Each character is a partition. At any internal vertex a state spans the vertex exactly when its taxa meet at least two of the three branches. Require exactly one such state per character there.
2. For each edge whose endpoint states differ, record those two states as known subsets of the two sides of a split. Require that every internal edge is distinguished once, that the number of changes equals each load and that the loads differ by at most one.
3. In any convex competitor a witness split separates each recorded pair. At a common vertex let A and B denote two outward sides and let a and b denote their respective complements. If known taxa witness intersections A∩b, a∩B and a∩b, compatibility forces A∩B to be empty. All taxa known in A can now be added to b, and all known in B to a. Repeat over adjacent edges until nothing changes.
4. Require that both inferred sides of every split are complete and agree with the source tree. This forces the same topology by the split argument in Section 2.5.

The tests use this implication without following the manuscript's family paths. The verifier has a narrower scope than a general decision procedure for defining collections. Failure could mean the conditions or the propagation rule were insufficient. It does not check a requested cap or count against an input specification. The [driver](scripts/test_equitable.cjs) performs those comparisons separately.

## Captured runs

The [recorded table](results/equitable.csv) splits each group according to whether a reduction was used. The deterministic generator starts at seed 42063. A pass is one scan of the adjacent pairs, including the final scan with no changes.

| Group | Trials | Splits recovered | How trees were chosen |
|---|---:|---:|---|
| Sizes | 6,648 | 179,488 | One generated tree per triple with 4 ≤ W ≤ 35, 0 ≤ 2H < W and 4 ≤ m ≤ W |
| State caps | 1,008 | 105,192 | 16 selected caps from 4 through 100, seven sizes per cap, three fork counts and three growth rules, up to 597 taxa |
| Shapes | 19,575 | 278,629 | All unordered binary shapes beneath a designated cherry for 13 through 18 taxa at r = 4 |
| Total | **27,231** | **563,309** | **221** trials used the odd-case reduction |

Here W is the number of internal edges and H the number of forks. The shape counts are 207, 451, 983, 2,179, 4,850 and 10,905. Different rootings can represent the same unrooted tree, and generated trees can repeat. Seven controls were rejected, covering invalid parameters, a damaged tree, missing or repeated characters and a taxon repeated between states.

The [separate parsimony test](FOUR_FITCH.md) constructs its own colorings and scores labelled competitors directly. It needs neither the constructor nor the split verifier. It is exhaustive within the stated small cases only.

The captured computations used V8 JavaScript with in-memory module and input/output bindings. The Node.js shell commands are provided for fresh replay. These are internal checks. Neither finite testing nor content hashes establish the theorem or its priority.
