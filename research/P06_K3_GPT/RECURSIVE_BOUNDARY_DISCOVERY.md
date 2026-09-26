# P06 independent k=3 search — recursive boundary stratum

Branch: `gpt/p06-k3-bijection-search`

This directory is intentionally isolated from the primary P06 implementation so another agent can work concurrently. Existing `src/p06/gogmagog.py` is treated as read-only infrastructure.

## Discovery 1: recursive k=3 boundary stratum

For a Zeilberger-coordinate `(n,3)` Gog trapezoid `D=(d_{i,j})`, `d_{2,1}` is either 1 or 2. For a `(n,3)` Magog trapezoid `C=(c_{i,j})`, `c_{3,2}` is either 1 or 2 for n>=4.

Exact enumeration:

| n | total #(n,3) | d21=2 | c32=2 | residual |
|---|---:|---:|---:|---:|
| 4 | 42 | 7 | 7 | 35 |
| 5 | 387 | 42 | 42 | 345 |
| 6 | 4862 | 387 | 387 | 4475 |
| 7 | 76505 | 4862 | 4862 | 71643 |

The value-2 stratum has size exactly `#(n-1,3)`, and there are explicit reductions.

### Gog reduction
If `d21=2`, interlacing with fixed top row `(1,2,3)` forces row 2 to `(2,3,4)`. Delete the top row and subtract 1 from every remaining entry. The result is an arbitrary `(n-1,3)` Gog trapezoid. The inverse adds 1 everywhere and inserts `(1,2,3)`.

### Magog reduction
If `c32=2`, monotonicity and `c_i2<=2` force the second-column entries present in rows 1,2,3 to equal 2; the first column is forced to 1. Delete the first entry of each row and subtract 1 from all remaining entries. The result is an arbitrary `(n-1,3)` Magog trapezoid. The inverse adds 1 everywhere and prepends 1 to each row.

### Verification
Full-set equality of both reductions with the corresponding `(n-1,3)` families was exhaustively checked for n=4,5,6,7, including inverse round trips.

Thus any bijection `F_(n-1)` induces a bijection on this whole stratum. The unresolved part can be restricted to
`d21=1 <-> c32=1`.

## Discovery 2: residual statistic lead
Inside those residual strata, for n=5,6,7:
- exactly 7 Gog objects satisfy `d_(n-2),3 = 3`;
- exactly 7 Magog objects satisfy `c_3,3 = c_1,n`.

This is experimental evidence only and is recorded as a lead.

## Literature-guided negative information
Bettinelli's 2016 paper explicitly reports that the simple (n,2) row-sliding construction does not naively extend to (n,3): a third row can make the slide violate the defining rules. This branch therefore emphasizes recursive decomposition and a compensating third-row move.

## Claim discipline
Discovery 1 has a short proof directly from the defining inequalities, but has not been checked for novelty as a stated lemma. Treat it as a derived recursive lemma, not a novel theorem. Discovery 2 is computational evidence only.

## Next attack
1. Factor the known k=2 bijection through the residual strata.
2. Characterize the exact local obstruction caused by the third row.
3. Search for an invertible correction move supported near the first obstruction.
4. Train on n=5,6 and reserve n=7 for falsification.
5. Require an explicit inverse; arbitrary rank matching is prohibited.
