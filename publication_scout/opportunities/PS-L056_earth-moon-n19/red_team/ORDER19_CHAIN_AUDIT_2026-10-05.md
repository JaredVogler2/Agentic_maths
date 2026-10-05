# PS-L056 — independent whole-chain hostile audit

**Date:** 2026-10-05 UTC  
**Audited headline:** every biplanar graph on 19 vertices is 9-colourable.  
**Method:** fresh reconstruction from the definitions and the frozen branch structure. Earlier audits were used only after the reconstruction to compare conclusions. No previous proof code was imported into the logical reconstruction.

## Verdict

**SURVIVES — no blocking logical gap found.**

The complete order-19 argument has four exhaustive branches after a short reduction. The two computational leaves have mutually different verification routes; the two proof leaves survive the repaired v2 argument. The theorem still has two external computer-assisted inputs, both explicitly pinned and exposed as review dependencies rather than hidden assumptions.

This verdict is correlated agent verification. It is sufficient for an expert-review handoff, not for a claim of peer review or independent human verification.

## 1. Fresh reduction

Let (G_0) be a biplanar graph on 19 vertices that is not 9-colourable.

### R1. Critical extraction really has order 19

Take a subgraph (Gsubseteq G_0) minimal under subgraph inclusion subject to not being 9-colourable. Then every proper subgraph of (G) is 9-colourable. Deleting one vertex and adding that vertex back with one new colour gives (chi(G)le10), hence (chi(G)=10): (G) is 10-critical.

The external small-order theorem through 18 rules out (|V(G)|le18), so (|V(G)|=19). This is the only point where the through-18 result is needed.

Consequences used below:
- (delta(G)ge9) by criticality;
- (e(G)le2(3cdot19-6)=102);
- (G) is (K_9)-free because (K_9) has thickness 3 and biplanarity is inherited by subgraphs.

No stronger consequence of the external through-18 computation is imported.

### R2. Independence-number split is exhaustive

If (alpha(G)le2), Szeider 2026 gives that (G) is 9-colourable, contradiction.

Otherwise choose an independent triple (I). Criticality makes (G-I) 9-colourable. If it were 8-colourable, assigning all of (I) one new colour would 9-colour (G); hence (chi(G-I)=9). Choose a 9-critical subgraph (Qsubseteq G-I), let (t=|V(Q)|), and set (W=V(G-I)setminus V(Q)), so (|W|=16-t).

A 9-critical graph has at least 9 vertices; (t=9) would give (Q=K_9), forbidden. There is no (k)-critical graph on (k+1) vertices, so (t
e10). Thus (11le tle16).

### R3. Independent-triple edge count

Gallai's bound gives
[
 f_9(t)=inom t2-(t-9)^2-1.
]
Every vertex of (I) contributes at least 9 incident edges. Every (win W) has degree at least 6 in (G-I); subtracting the maximum possible double count inside (W) gives
[
e(G)ge 27+f_9(t)+6(16-t)-inom{16-t}{2}.
]
For (t=11,dots,16) the lower bounds are
[
97, 101, 103, 103, 101, 97.
]
Since (e(G)le102), (t=13,14) are impossible. The exhaustive remaining set is therefore
[
oxed{tin{11,12,15,16}}.
]

This arithmetic is recomputed by the publication checker; it is not imported from a search log.

## 2. Leaf t=12 — fresh audit of repaired proof

Here (|W|=4) and (f_9(12)=56). Define the nonnegative slack variables
[
a=sum_{iin I}(d(i)-9),quad
b=sum_{win W}(d_{G-I}(w)-6),quad
c=e(G[V(Q)])-56,quad
d=6-e(G[W]).
]
Direct edge counting gives (e(G)=101+a+b+c+d), hence (a+b+c+dle1).

Therefore:
- at least two vertices of (I) have degree exactly 9;
- at least three vertices of (W) have (d_{G-I}=6), and each must be adjacent to all three vertices of (I), hence has degree exactly 9;
- (G[W]) misses at most one edge, so among those three special (W)-vertices an adjacent pair exists.

That adjacent pair together with two degree-9 vertices of (I) induces (K_4-e), with all four vertices of degree (9=k-1). The repaired diamond list-colouring lemma correctly excludes such a configuration in a 10-critical graph. The v2 repair explicitly trims the four lists to sizes (3,3,2,2), closing the only wording gap identified by the first referee. The exhaustive list check in `diamond.py` supplies a redundant finite check.

**Verdict t=12: VALID.**

## 3. Leaves t=13 and t=14

Already excluded by R3: lower bound 103 > 102.

**Verdict t=13,14: VALID.**

## 4. Leaf t=15 — fresh coverage audit

The v2 proof has (e(G)=101+a+b+c) with nonnegative (a,b,c). Thus the only possibilities are
[
(0,0,0), (1,0,0), (0,1,0), (0,0,1).
]
This is an exhaustive case list.

Gallai decomposition plus the edge bounds reduce (Q) to (K_2ee R), with (R) 7-critical on 13 vertices and 41 or 42 edges. The two (K_2) vertices must see all of (I); otherwise a 9-colouring after deletion extends back. The remaining blocking argument is therefore over the stated (R)-family.

Fresh checks of the four slack cases:

- **(0,0,0) and (0,0,1):** every (iin I) has degree 9 and is adjacent to (w). Singleton colourings of (R'-s) give at least three available colours; each degree-9 (i) blocks at most one. At least two blockers must contain (s), forcing (sum_s n(s)ge26), while the three neighbourhoods supply at most 24 incidences. Contradiction. In the (R+e) subcase, (K_7)-freeness is genuinely used through fact (E); v2 now says so.
- **(1,0,0):** one (i^*) has degree 10. If its neighbourhood is universally rainbow for some singleton choice, fact (K) yields a 6-clique and then a (K_9); otherwise the same blocking count forces too many incidences. The repaired v2 explicitly proves (n(s)ge1) for (sin U), closing the first referee's G3 gap.
- **(0,1,0):** (w) has at least two neighbours in (I), so the split “exactly two” / “all three” is exhaustive. The exactly-two case contradicts the neighbourhood-incidence budget. In the all-three case, the split W0/W1/W2 by adjacency of (w) to the two universal vertices is exhaustive. W0 and W1 close by the rainbow/clique counts. W2 forces a 5-clique (D), intersection sizes summing to 10, and therefore a unique (k_i=4) configuration; the repaired W2-k3 lemma supplies an explicit perfect matching in every remaining shape that violates the required matching condition. The new `g4_check.py` independently checks all 1000 concrete matching instances.

The earlier referee's independent scripts also reproduce the DG(7) facts, W2 exhaustion, non-edge orbits and the base identifications. The repaired proof has no remaining G1–G4 issue.

**Verdict t=15: VALID, with a specialist asked to scrutinize §2.6/W2.**

## 5. Leaf t=11 — evidence audit

The finite statement used by the theorem is stronger than necessary: no 19-vertex graph satisfying the fixed (K_6ee C_5) core, independent triple, (deltage9), (ele102), (K_9)-freeness and (chige10) exists.

Evidence frozen in the repository:
- 299 orbit representatives, covering all 68,406 labelled outside-edge sets;
- primary static SAT encoding: 299/299 UNSAT;
- CaDiCaL/DRAT log: 299/299 proofs recorded verified;
- independent CEGAR encoding with a separate colouring oracle: 299 unique cases UNSAT (300 records because one case is duplicated consistently);
- positive and negative controls;
- independent orbit-coverage and setup checks.

The publication checker verifies the counts, case coverage, agreement and frozen logs. It does not pretend that checking the log replays DRAT; that distinction is made explicit in the manuscript.

**Verdict t=11: COMPUTATIONALLY CERTIFIED WITH TWO ENCODINGS; acceptable for expert review.**

## 6. Leaf t=16 — evidence audit

The finite pipeline reduces the leaf to:
- 1,522 alpha=2 bases;
- 42 alpha=3 bases, obtained after the independent 500,000-core route;
- exact independent-triple attachment exclusion.

Current frozen evidence:
- alpha=2: 1,522/1,522 rows `ok`, zero extensions, each keyed by graph6;
- alpha=3: 42/42 rows `ok`, zero extensions;
- independent core enumeration: four geng+C shards retain 83,871 + 69,737 + 163,681 + 182,711 = 500,000 cores, matching the SMS set;
- prior hostile referee rebuilt the attachment using CEGAR and CP-SAT, regenerated all alpha=2 bases, and found no discrepancy; positive controls find witnesses when required constraints are relaxed.

The one residual limitation is that the referee sampled, rather than completely reran, the expensive attach-R mapping on roughly 497k alpha=3 cores. Completeness of the **core set** was independently reproduced, and every final alpha=3 base was independently checked; this limitation is therefore a correlated-verification caveat, not a logical gap.

**Verdict t=16: COMPUTATIONALLY CERTIFIED; acceptable for expert review.**

## 7. External inputs and exact trust boundary

### E1. Through order 18
Pinned source: `EpsilonPhoenix/earth_moon_small_order@47c8a9b928835365ae28e082f37263451a734805`.

The external package states the exact theorem needed. Its human argument was inspected through all branches; its committed verification record reports successful standard-library enumerations, independent MILP checks, exact SMT checks and a Lean build/axiom audit. The Lean theorem itself is conditional, so this audit **does not** describe E1 as “formally proved in Lean.” The publication gate attempts a clean pinned reproduction of the external package.

### E2. Alpha <= 2
Pinned bibliographic source: Stefan Szeider, arXiv:2609.28102, submitted 2026-09-23.  
Pinned supplement: Zenodo 22913639, v1 (2026-09-23/24), archive MD5 `1f3d3ffbe47c007970571323a3daaee6`.

The theorem is stronger than needed: every biplanar graph with independence number at most 2 is 9-colourable. Its computational part is Lean checked modulo three classical planar facts.

### E3. Classical inputs
Gallai critical-graph bounds/decomposition/extremal family; Kostochka–Yancey where used in the t=15 factor table; Euler planar edge bounds; and thickness((K_9))=3. The order-19 package cites modern full-text restatements where possible. These are human-readable theorem dependencies, not computational black boxes.

## 8. Final exhaustiveness check

The proof tree is

[
	ext{not 9-colourable on 19}
Rightarrow 	ext{10-critical on 19}
Rightarrow
egin{cases}
alphale2 &	o E2,\
alphage3 &	o tin{11,12,15,16}.
end{cases}
]

Each of 11, 12, 15, 16 is excluded above. There is no uncovered value of (t), no leaf convention, and no assumption that the chosen independent triple has a special property.

## 9. Referee attack questions that remain human-valued

1. Does E1's manuscript really establish its `GraphReductionInputs` and `FiniteCaseInputs` interfaces, notwithstanding that Lean does not instantiate them?
2. Is every invocation of Gallai's extremal/decomposition theorem under the correct criticality convention?
3. Is the W2 matching argument in t=15 as stated free of an implicit symmetry assumption?
4. Are the static SAT and CEGAR encodings for t=11 logically independent enough for the claimed level of confidence?
5. Is the leaf-16 reduction from 500,000 cores to the 42 final bases complete exactly as stated?
6. Is there any current literature result that already implies the all-order-19 theorem?

Those questions belong in expert review; none is an unresolved autonomous proof step discovered by this audit.
