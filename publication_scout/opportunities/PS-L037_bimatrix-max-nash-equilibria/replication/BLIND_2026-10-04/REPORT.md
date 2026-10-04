# Blind independent replication: maximum number of Nash equilibria in a nondegenerate 4x6 bimatrix game

Role: BLIND INDEPENDENT REPLICATOR (§9.4). Date 2026-10-04. I read nothing in the opportunity folder outside
this subfolder. All code here was written from scratch in this session.
Caveat: the agent that made the claim and this replicator are the same model family, so their agreement is correlated evidence.

**Result: the maximum is 29.** It agrees with the claimed value of 29, which I was told only at the end.
Label: `INDEPENDENTLY_VERIFIED_CANDIDATE`. It rests on the stable-set bound theorem as published; I did not re-prove that theorem.

## Sources and inspection levels
| Source | sha256 | Inspection |
|---|---|---|
| arXiv:2411.12385 (Ickstadt–Theobald–von Stengel, stable-set bound) | 9e7d66d4…f901d4 | Read Thm 3 (stable-set bound), Lemma 6 (ILP) and the 5x5 data remarks; did not check proofs line by line |
| arXiv:2609.24878v1 (non-square games) | cbee474f…355d6a6b | Read §2, Thm 3, Lemmas 1–2, §4 (4x4, 4x5, Thm 9), §5.1 (Thm 8, 10, (9),(10),(16)); rest skimmed |
| Firsching data `polytopalsimplicialspheres10_4.txt.xz` (github.com/mo271/polytope-data release v1.0; linked from firsching.ch/polytopes, the old FU Berlin page is dead) | xz af16da60854d8f7934e53773b3ac296944f28f65919c81db5ab35e1df4c86119; decompressed 9a770e1534d987931cef533e3728d79e41d235ab42ad0e8d5e01254607c7442a | Fully processed: 162004 lines of rational coordinates |
| `polytopalsimplicialspheres9_4.txt` | a15bcf242b2a2ff36610e125194bdeb0d671b286c29bbdd21c9a182c03cd5f76 | Fully processed: 1142 lines |
| `polytopalsimplicialspheres8_4.txt` | c93aacabfba74b5dd384c6a95d079d9ca6cf2f51c6bd2425a90c9030ae954a0e | Fully processed: 37 lines |

## Method
1. **Reduction** (from the papers). For a nondegenerate 4x6 game, P = {x>=0, B^T x<=1} is a simple 4-polytope with at most 10 facets.
   Equilibria, counting the artificial one, are at most 2k. Here k is the largest size of two disjoint, equal-size stable sets in the graph of P.
   The dual of P is a simplicial 4-polytope with at most 10 vertices, and the graph of P is its facet–ridge graph.
2. **`hull.c`** (C, using GMP by hand-written prototypes because no gmp.h is installed). It does the following for each polytope:
   - Scales each point to homogeneous integer coordinates.
   - Computes the sign of all 252 5x5 determinants with exact Bareiss elimination.
   - Takes as facets the 4-sets whose other 6 points have one nonzero sign.
   - Validates the result: every point is a vertex, every triangle lies in 0 or 2 facets, f0-f1+f2-f3=0, and every ridge has a neighbour.
   - Computes a canonical form: BFS relabelling from all 24·f3 facet flags, keeping the lexicographic minimum.
     I checked it is invariant under random point permutations.
3. **`ssb.c`** (exact). k* >= K holds iff some set D with |D| <= V-2K makes G-D bipartite and some orientation of the components puts >= K vertices on each side.
   The search branches on the vertices of a shortest odd closed walk; this is complete because every odd cycle transversal hits it. Orientations are checked by subset-sum.
4. **`ilp_check.py`** is an independent check: the CP-SAT ILP of Lemma 6 in 2411.12385, exact and optimal.
5. **`game.py`** builds the game:
   - P = C4(10)^Δ and Q = C6(10)^Δ, with t_i = i and centroid centring, in exact rationals. Q is labelled by the swap π(i) = i±1.
   - An affine change of coordinates makes one completely labelled pair the artificial equilibrium, which gives integer (A,B).
   - Equilibria are counted twice: (a) by support enumeration with exact Fractions; (b) by vertex enumeration of the best-response polytopes, with a nondegeneracy check (no feasible point with more than dimension-many tight constraints).

## Numbers
- 10 vertices: 162004 types parsed; all are valid simplicial 3-spheres; 162004 distinct canonical forms (pairwise non-isomorphic, so the count is confirmed). The f3 distribution runs from 20 up to 35, with 431 types at f3=35, which matches the 431 neighborly types.
  20 inputs have some zero 5-point determinant, but none has a degenerate facet.
- 9 vertices: 1142 valid, distinct. 8 vertices: 37.
- **Stable-set bound, 10 vertices:** k=15 (bound 30) for exactly **3** types: i190611, i202437 and i242395. i242395 is isomorphic to C4(10) by canonical form.
  No type has k >= 16. Types with V <= 29 have k <= 14 trivially.
  For all 87015 types with V >= 30, the B&B and CP-SAT results agree (87015/87015). The ILP distribution is k=10:3505, 11:52799, 12:28641, 13:2030, 14:37, 15:3.
- P with <= 9 facets gives a bound of at most 20 (see the controls below).
- Global maximum of the bound: **30** completely labelled pairs, so at most **29** Nash equilibria.
- **Construction** (`game_swap.out`): |V(P)|=35, |V(Q)|=50, 30 completely labelled pairs.
  Support enumeration finds **29** Nash equilibria. Vertex enumeration finds 30 pairs including the artificial one. The game is nondegenerate (True). The integer A and B are in `game_swap.out`.

## Controls
- 4x5 data: the max bound is 20, attained by 39 types. This reproduces Thm 9's preprocessing claim, and ILP and B&B agree on 1142/1142.
- 8 facets: the max bound is 16, attained by 3 types (cube plus two with V=20). This is consistent with §4.1 of 2609.24878.
- Cyclic C4(8)^Δ gives 16 and C4(9)^Δ gives 20.
- The 4x4 identity coordination game gives 15 NE.
- A constant 4x6 game is flagged as degenerate.
- 30 random 4x6 games: all counts are odd, and the two enumerators agree.
- 4x6 cyclic with the identity labelling instead of the swap gives only 19 NE, so the result is sensitive to the labelling.

## Commands
```
gcc -O2 -o hull hull.c -l:libgmp.so.10 ; gcc -O2 -o ssb ssb.c
./hull 2 0 < p10.txt > h10_0.out ; ./hull 2 1 < p10.txt > h10_1.out   # ~8 min on 2 cores
./ssb 15 < h10.out > t10.out ; ./ssb < h9.out > s9.out
python3 ilp_check.py h10.out n30.txt ; python3 game.py swap ; python3 controls.py
```
Intermediate h10.out (sha256 611300d8…cfdb6) is in the scratchpad and is not stored here; t10.out is stored as `stableset_10facets_all_decisions.txt.xz`.

## Final
My computation gives **29**. It **agrees** with the claimed 29.
