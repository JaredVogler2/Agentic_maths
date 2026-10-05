# Order 19 in the Earth–Moon problem: assembled conditional proof chain

**Status: ASSEMBLED CONDITIONAL PROOF DRAFT — not yet a theorem claim.**

This document assembles the existing PS-L056 reduction, the repaired hand proofs, and the two exact finite leaves into one auditable chain. It intentionally exposes every external or human-review dependency rather than hiding it.

## Target

Let (N_{10}) be the smallest order of a biplanar graph with chromatic number at least 10. The target is

[
N_{10}ge 20,
]

equivalently: every biplanar graph on 19 vertices is 9-colourable.

## External inputs used by the assembled chain

**E1 — orders at most 18.** Every biplanar graph on at most 18 vertices is 9-colourable. The repository currently treats the EpsilonPhoenix result as an unrefereed external input. This remains the most important upstream dependency.

**E2 — independence number at most two.** Szeider, arXiv:2609.28102, states that every biplanar graph with independence number at most 2 is 9-colourable. The exact public statement was rechecked on 2026-10-05; see `literature/SZEIDER_RECHECK_2026-10-05.md`.

**E3 — classical graph-theoretic inputs.** Euler edge bounds for the two planar layers; thickness(K9)=3; standard critical-graph facts; Gallai decomposition/edge bounds; Kostochka–Yancey bounds as cited in the component proofs.

The finite computations below do not prove E1–E3.

## Step 1 — reduce to a 10-critical 19-vertex graph

Assume for contradiction that a biplanar graph on 19 vertices is not 9-colourable.

Using E1, any 10-critical subgraph must use all 19 vertices. Therefore take (G) to be 10-critical on 19 vertices.

Then:
- (delta(G)ge 9);
- (e(G)le 2(3cdot 19-6)=102);
- (G) is K9-free because K9 has thickness 3.

If (alpha(G)le2), E2 gives a contradiction. Hence only the branch (alpha(G)ge3) remains.

## Step 2 — remove an independent triple

Choose an independent triple (I).

Criticality gives (chi(G-I)=9): it is at most 9 after deleting vertices from a 10-critical graph, and it cannot be at most 8 because then the three mutually nonadjacent vertices of (I) could share a ninth colour, producing a 9-colouring of (G).

Let (Qsubseteq G-I) be a 9-critical subgraph and put
[
t=|Q|,qquad W=V(G-I)setminus V(Q),qquad |W|=16-t.
]

The standard edge bounds recorded in `research/P03_SMALL_ORDER_NOTES.md` give
[
11le tle16
]
and the following candidate sizes:
[
tin{11,12,15,16},
]
because (t=13,14) force (e(G)ge103>102).

Thus the order-19 problem reduces to exactly four leaves.

## Step 3 — leaf t=12 is impossible

The repaired proof is `manuscript/T12_T15_PROOF_v2.md`.

For (t=12), (|W|=4). Introduce the four nonnegative slack variables
[
a=sum_{iin I}(d(i)-9),quad
b=sum_{win W}(d_{G-I}(w)-6),quad
c=e(G[Q])-56,quad
d=6-e(G[W]).
]

The edge count is
[
e(G)=101+a+b+c+dle102.
]

Consequently:
- at least three vertices of (W) have (G-I)-degree 6, hence total degree 9 and are adjacent to every vertex of (I);
- two of those three (W)-vertices are adjacent;
- at least two vertices of (I) have degree 9.

Those four vertices induce a diamond (K_4-e) all of whose vertices have degree (9=k-1) in a 10-critical graph. The diamond lemma rules this out.

Therefore (t
e12).

The v2 write-up incorporates the 2026-10-03 referee repairs. A human audit remains required.

## Step 4 — leaf t=15 is impossible

Again use `manuscript/T12_T15_PROOF_v2.md`.

For (t=15), (|W|=1), and the same edge accounting leaves only one unit of total slack. Gallai decomposition and the critical-graph edge bounds force the 9-critical core to have the form
[
Q=K_2ee R,
]
where (R) is a 7-critical graph on 13 vertices in a very small extremal family.

The proof then uses singleton colourings of (R), exact structural facts about the relevant Gallai extremal graphs, and the no-dominated-nonneighbour condition to show that every remaining slack case is impossible.

The 2026-10-03 hostile audit found repairable exposition gaps rather than a counterexample; v2 contains the repairs and a new exhaustive G4 check.

Therefore, conditional on the human audit of v2 and the cited classical inputs, (t
e15).

## Step 5 — leaf t=11 is impossible by exact finite certification

For (t=11), the unique relevant 9-critical core is
[
Q=K_6ee C_5.
]

The stronger finite statement in
`findings/F02_leaf11-no-counterexample/FINDING.md`
does not assume biplanarity directly. It proves there is no 19-vertex graph satisfying:
- a copy of (K_6ee C_5) disjoint from an independent triple;
- minimum degree at least 9;
- at most 102 edges;
- K9-free;
- chromatic number at least 10.

The exhaustive case split reduces the outside graph to 299 symmetry orbits. Current evidence:
- primary exact SAT: 299/299 UNSAT;
- second CEGAR/DSATUR implementation: 299/299 UNSAT;
- DRAT: 299/299 primary UNSAT certificates verified;
- orbit coverage and positive/negative controls checked.

Hence no order-19 counterexample can lie in leaf 11, conditional only on the upstream reduction placing it there.

## Step 6 — leaf t=16 is impossible by exact finite certification

The result is
`findings/F01_leaf16-no-counterexample/FINDING.md`
with the full derivation in
`research/P03_LEAF16_ALPHA3_2026-10-02.md`.

In the global leaf-16 branch, the 9-critical core has a universal apex, so
[
G=K_1ee J
]
with (J) 9-critical on 18 vertices.

The proof shows (alpha(J)le3), then reduces every candidate to finite 15-vertex bases and 12-vertex cores. The exact pipeline includes:
- 1,522 bases in the (alpha=2) branch;
- 500,000 independently reproduced 12-vertex cores in the (alpha=3) route;
- 42 resulting (alpha=3) bases;
- exact attachment checks yielding zero admissible (J).

An independent referee reconstruction found no blocking mathematical issue and independently reproduced the final attachment step with different methods.

Therefore leaf 16 is empty, conditional on the upstream reduction chain.

## Step 7 — combine the leaves

Under E1–E3 and the correctness of the repaired t=12/t=15 hand proof:

- (alpha(G)le2) is impossible by E2.
- If (alpha(G)ge3), the critical-core order (t) must lie in ({11,12,15,16}).
- (t=12) is impossible by the diamond argument.
- (t=15) is impossible by the Gallai/singleton-colouring argument.
- (t=11) is impossible by F02.
- (t=16) is impossible by F01.

No branch remains. Therefore the assembled chain would imply
[
N_{10}ge20.
]

## What is still missing before this can be promoted as a theorem

1. **E1 decision/reproduction.** Independently verify the n≤18 result or explicitly accept/cite it as an external unrefereed input.
2. **Human audit of t=12/t=15 v2.** The agent referee found no fatal flaw after repairs, but this is still not independent human review.
3. **Full-source check of Szeider.** The public abstract exactly matches E2; read the full preprint/Lean statement.
4. **Leaf-11 human review.** The finite computation is now doubly implemented and DRAT-certified, but the encoding/reduction deserves a human or genuinely independent referee read.
5. **Whole-chain specialist review.** Verify that the case split is exhaustive and that no external theorem is being used outside its hypotheses.

Until these are complete, use the wording **“assembled conditional proof of the order-19 bound”**, not “proved” or “solved.”
