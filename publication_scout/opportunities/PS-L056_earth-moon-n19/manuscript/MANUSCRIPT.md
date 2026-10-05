# Every biplanar graph on 19 vertices is 9-colourable

**Status:** proposed new result, prepared for independent expert review.  
**Project:** PS-L056.  
**Disclosure:** the research, proof development, computation and drafting were substantially AI-assisted. Authorship and journal-specific AI disclosure are human decisions before submission.

## Abstract

A graph is biplanar if its edge set is the union of two planar graphs on the same vertex set. The Earth–Moon problem asks for the maximum chromatic number of a biplanar graph; the classical bounds are (9lechi_2le12). Recent work proves that every biplanar graph of independence number at most two is 9-colourable. We give a computer-assisted exclusion of the remaining order-19 case and conclude, subject to independent expert review of the proof and computational package, that every biplanar graph on 19 vertices is 9-colourable. Equivalently, if (N_{10}) denotes the minimum order of a 10-chromatic biplanar graph, then (N_{10}ge20).

The argument first uses a separately packaged computer-assisted theorem through order 18 to reduce a hypothetical order-19 counterexample to a 10-critical graph (G). Szeider's 2026 theorem disposes of (alpha(G)le2). For (alpha(G)ge3), deletion of an independent triple yields a 9-critical core of order (tin{11,ldots,16}). A Gallai edge bound eliminates (t=13,14). The cases (t=12,15) are treated by structural critical-graph arguments; the cases (t=11,16) are finite computer-assisted exclusions with independent encodings and adversarial controls. All committed evidence used by the order-19 result is frozen by a publication manifest and checked by a clean-checkout CI gate.

## 1. Introduction

A finite simple graph is **biplanar** (or of thickness at most two) if its edges can be partitioned between two planar spanning subgraphs. Ringel's Earth–Moon problem asks for the largest chromatic number (chi_2) of a biplanar graph. Sulanke's construction gives (chi_2ge9), while the Euler edge bound gives (chi_2le12).

This note concerns a finite-order frontier rather than the full Earth–Moon problem. Let
[
N_{10}=min{|V(G)|: G	ext{ is biplanar and }chi(G)ge10},
]
with (N_{10}=infty) if no such graph exists.

### Theorem A
**Every biplanar graph on 19 vertices is 9-colourable. In particular, (N_{10}ge20).**

The result combines two external inputs with a new (alphage3) order-19 exclusion:

- a computer-assisted theorem that every biplanar graph on at most 18 vertices is 9-colourable, pinned at
  `EpsilonPhoenix/earth_moon_small_order@47c8a9b928835365ae28e082f37263451a734805`;
- Szeider's theorem that every biplanar graph with independence number at most two is 9-colourable;
- the order-19 critical-graph analysis and finite certificates in this repository.

The first input has a human proof and several finite verification routes, but its Lean theorem is conditional on explicit graph-reduction and finite-case interfaces. We therefore cite it as a computer-assisted theorem, not as an end-to-end formal theorem. The second input has a separately archived Lean-checked computational supplement, modulo three classical facts about planar graphs.

## 2. Preliminaries

A graph is (k)-critical if it has chromatic number (k) and every proper subgraph is ((k-1))-colourable. We use the standard facts:

1. every (k)-critical graph has minimum degree at least (k-1);
2. a biplanar (n)-vertex graph has at most (6n-12) edges for (nge3);
3. (K_9) is not biplanar;
4. Gallai's edge bound: for (k+2le nle2k-1),
   [
   e(H)ge f_k(n):=inom n2-(n-k)^2-1
   ]
   for every (k)-critical (H) on (n) vertices;
5. no (k)-critical graph has (k+1) vertices.

The more specialized Gallai decomposition/extremal results used in the (t=15) branch are stated in the companion proof file `T12_T15_PROOF_v2.md`, with modern full-text references.

## 3. Reduction to six core orders

Assume for contradiction that a biplanar graph (G_0) on 19 vertices is not 9-colourable. Choose a subgraph (Gsubseteq G_0) minimal under subgraph inclusion subject to not being 9-colourable.

The through-18 theorem rules out (|V(G)|le18), hence (G) uses all 19 vertices. Since every proper subgraph is 9-colourable and a deleted vertex can always be restored using one additional colour, (chi(G)=10). Thus (G) is 10-critical. Consequently
[
delta(G)ge9,qquad e(G)le102,
]
and (G) is (K_9)-free.

If (alpha(G)le2), Szeider's theorem gives a 9-colouring, contradiction. Hence assume (alpha(G)ge3), and choose an independent triple (Isubseteq V(G)).

Because (G-I) is a proper subgraph, it is 9-colourable. It cannot be 8-colourable, since one new colour assigned to all three independent vertices of (I) would then 9-colour (G). Therefore (chi(G-I)=9). Choose a 9-critical subgraph (Qsubseteq G-I), put
[
t=|V(Q)|,qquad W=V(G-I)setminus V(Q),
]
so (|W|=16-t).

We have (tge11): order 9 would force (Q=K_9), and order 10 is impossible for a 9-critical graph. Trivially (tle16).

Since the three vertices of (I) have degree at least 9, and each vertex of (W) has at least (9-3=6) neighbours inside (G-I),
[
e(G)ge 27+f_9(t)+6(16-t)-inom{16-t}{2}.
	ag{1}
]
For (t=11,ldots,16), the right-hand side is
[
97, 101, 103, 103, 101, 97.
	ag{2}
]
The bound (e(G)le102) therefore excludes (t=13,14). It remains to exclude
[
tin{11,12,15,16}.
	ag{3}
]

The publication checker recomputes (1)–(3) from the formulas.

## 4. The leaf t = 12

Here (|W|=4) and (f_9(12)=56). Define
[
egin{aligned}
a&=sum_{iin I}(d(i)-9),\
b&=sum_{win W}(d_{G-I}(w)-6),\
c&=e(G[V(Q)])-56,\
d&=6-e(G[W]).
end{aligned}
]
All four quantities are nonnegative. Counting each type of edge once gives
[
e(G)=101+a+b+c+d,
]
so
[
a+b+c+dle1.
	ag{4}
]

At least two vertices (i,i'in I) therefore have degree 9. At least three vertices of (W) have (d_{G-I}=6). Each such vertex must be adjacent to all three vertices of (I), and hence has total degree 9. Since (dle1), (G[W]) omits at most one pair; among three chosen degree-9 vertices of (W), two, say (w,w'), are adjacent.

The four vertices (w,w',i,i') induce (K_4-e): (ww') is present, (ii') is absent, and all four cross edges are present. All four vertices have degree 9.

### Diamond lemma
In a (k)-critical graph, an induced (K_4-e) cannot have all four vertices of degree (k-1).

Indeed, colour the graph after deleting the diamond with (k-1) colours. The two adjacent centres retain lists of at least three colours and the two nonadjacent tips lists of at least two. Trim to list sizes (3,3,2,2). If the tip lists intersect, give the tips a common colour and colour the centres greedily. If they are disjoint, their union has four colours, so one tip has a colour outside the first centre's three-colour list; use it, colour the other tip, then the second centre, then the first. In either case the colouring extends, contradicting criticality.

Applying the lemma with (k=10) contradicts (4). Hence (t
e12).

A separate exhaustive list check covers all 243,000 trimmed list assignments used in this argument.

## 5. The leaf t = 15

This branch is the only long structural proof. The complete detailed proof is frozen as
`manuscript/T12_T15_PROOF_v2.md`; here we state its architecture and the points on which the order-19 theorem depends.

Now (W={w}), (f_9(15)=68), and
[
e(G)=101+a+b+c,
	ag{5}
]
where
[
a=sum_{iin I}(d(i)-9),quad
b=d_{G-I}(w)-6,quad
c=e(G[V(Q)])-68.
]
Thus precisely four slack triples are possible:
[
(a,b,c)in{(0,0,0),(1,0,0),(0,1,0),(0,0,1)}.
	ag{6}
]

Gallai decomposition and the critical-graph edge bounds show that every relevant (Q) has
[
Q=K_2ee R,
	ag{7}
]
where (R) is 7-critical on 13 vertices and has 41 or 42 edges. In the 41-edge extremal case, (R) is one of the three Gallai (DG(7)_m) graphs, (m=1,2,3).

The proof studies 9-colourings obtained by deleting a vertex (s) from the 13-vertex component. The two vertices of the (K_2) and (s) are made singleton colour classes. A vertex (iin I) must then **block** every colour left available to (w); otherwise the colouring extends to (G). This converts non-9-colourability into incidence requirements between the three neighbourhoods (N(i)cap V(Q)) and the singleton-colouring family.

For the (DG(7)_m) graphs, 6-colourings of (R-s) are equivalently perfect matchings of the complement (R^c-s). This makes the “always-rainbow” sets explicit and gives four finite structural facts: forced pairs, the complete list of always-rainbow 6-sets, a five-set clique criterion, and a one-edge augmentation lemma.

The four slack cases in (6) are then exhaustive.

- In ((0,0,0)) and ((0,0,1)), each vertex of (I) can block at most one available colour. Summing the singleton-colouring constraints over the 13 choices of (s) forces at least 26 neighbourhood incidences, while at most 24 are available.
- In ((1,0,0)), the unique degree-10 vertex either fails to be universally rainbow, giving the same incidence contradiction, or is universally rainbow for some (s), which forces a 6-clique and hence a forbidden (K_9).
- In ((0,1,0)), (w) is adjacent to at least two vertices of (I). If it is adjacent to exactly two, the incidence requirements already exceed the two available neighbourhood budgets. If it is adjacent to all three, the proof splits according to adjacency of (w) to the two universal vertices of (7). The first two subcases close by the forced-rainbow counts. In the final W2 subcase, the incidence count is tight: it forces a 5-clique (D) and intersection sizes ({4,3,3}). The repaired W2-k3 lemma explicitly constructs, for every remaining shape, a perfect matching of (R^c-s) contradicting the matching condition. A standard-library checker verifies all 1000 concrete matchings.

The first hostile referee pass found four repairable expository gaps and no mathematical error. Version 2 repairs all four: the diamond lists are explicitly trimmed; the K9-use statement is corrected; the missing (n(s)ge1) line is proved; and the W2 perfect matching is supplied by an explicit four-case construction. The fresh whole-chain audit of 2026-10-05 found no remaining blocking issue.

Hence (t
e15).

## 6. The leaf t = 11

For (t=11), the 9-critical core is (K_6ee C_5). The finite reduction produces 299 orbit representatives for the possible missing-edge sets outside the core, covering all 68,406 labelled cases compatible with the derived budget.

Two algorithmically different exact encodings exclude all 299 cases:

1. a static SAT encoding incorporating the five core 9-colourings, degree, edge-budget and (K_9)-freeness constraints;
2. a CEGAR encoding with a separate exact colouring oracle, adding colouring cuts only as needed.

The primary SAT run records all 299 cases UNSAT. CaDiCaL-generated DRAT certificates were checked for all 299 generated CNFs; their verification metadata and CNF SHA-256 values are frozen in the repository. The independent CEGAR logs cover all 299 cases and agree everywhere. Orbit coverage is separately reconstructed by group-generator closure. Positive controls produce non-9-colourable witnesses after appropriate constraints are relaxed; negative controls reject mismatched or weakened evidence.

Thus (t
e11).

### Verification boundary

The compact CI gate validates the complete committed case coverage and the recorded DRAT verification metadata; it does not store and replay the transient multi-gigabyte DRAT corpus. An expert who wants proof-object replay should regenerate those CNFs and DRAT files using the documented command. This is a limitation of the review package, not concealed as stronger evidence.

## 7. The leaf t = 16

The (t=16) leaf is reduced to attaching the deleted independent triple to 8-critical 16-vertex configurations. The pipeline separates bases with independence number two and three.

The frozen final base sets contain

- 1,522 alpha-two bases;
- 42 alpha-three bases.

Every one of the 1,564 final bases has zero admissible attachment under the exact encoding. The alpha-two result log is keyed by graph6 and contains 1,522 distinct `ok` records; the alpha-three log contains 42.

The expensive alpha-three base generation has an independent route. SMS generated 500,000 12-vertex cores. Separately, four shards of `geng` followed by a C filter retain
[
83,871+69,737+163,681+182,711=500,000
]
cores; the earlier referee verified canonical agreement of the sets, not merely equality of the count. That referee also rebuilt the attachment stage using CEGAR and CP-SAT, regenerated the alpha-two bases, and exercised positive controls.

The remaining caveat is that the referee reran the expensive intermediate attach-(R) transformation on a sample rather than on every approximately 497,000 alpha-three core. The two independent routes agree on the complete core universe, and every **final** alpha-three base is independently checked. We therefore treat this as a correlated-verification limitation appropriate for human review, not as an unmentioned proof gap.

Hence (t
e16).

## 8. Proof of Theorem A

Assume a non-9-colourable biplanar graph on 19 vertices exists. Section 3 extracts a 10-critical order-19 graph (G).

If (alpha(G)le2), Szeider's theorem is a contradiction. If (alpha(G)ge3), Section 3 reduces to (tin{11,12,15,16}). Sections 4–7 exclude those four values. This contradiction proves Theorem A, conditional only on the explicitly cited external mathematical inputs. (square)

## 9. Computational reproducibility

The exact repository paths and hashes are frozen in `verification/manifest.sha256`.

A clean checkout runs

```bash
bash publication_scout/opportunities/PS-L056_earth-moon-n19/verification/verify_publication.sh
```

The gate:

1. verifies the frozen manifest;
2. recomputes the order-19 branch arithmetic;
3. verifies complete leaf-11 agreement among primary SAT, DRAT metadata and CEGAR records;
4. verifies the 1,522/42 keyed leaf-16 terminal base sets and the 500,000 independent core count;
5. runs five deliberate negative controls;
6. reruns the lightweight (t=12/15) referee checks;
7. clones the through-18 repository at its exact commit and executes its required verification, including its Lean audit;
8. checks that the publication-scout index is current.

The GitHub Actions workflow is `.github/workflows/ps-l056-publication.yml`. The expert packet records the exact green run and frozen commit once CI succeeds.

## 10. Novelty

A fresh 2026-10-05 search found no source claiming the all-order-19 theorem. The strongest adjacent current results are the through-18 computer-assisted package and Szeider's alpha-at-most-two theorem. Several groups are actively working on the Earth–Moon problem, so the priority risk is high.

Accordingly the novelty claim is deliberately modest:

> **Apparently new; specialist bibliographic confirmation required.**

The result should not be described as resolving the Earth–Moon problem or establishing (chi_2=9).

## 11. Limitations and trust boundary

1. All internal verification and hostile-agent audits are correlated: they were produced by AI systems from the same broad model ecosystem. Independent human verification remains essential.
2. The through-18 external package is not an end-to-end Lean proof; its Lean assembly theorem is conditional on explicit reduction and finite-case interfaces. Its human proof and finite checkers are part of the trust base.
3. Szeider's alpha-two theorem is a 2026 preprint at the time of this package. Its computational supplement is unusually strong but is still an external dependency.
4. The leaf-11 DRAT proof files are regenerated rather than permanently committed; the frozen repository stores their verification records and CNF digests.
5. The leaf-16 expensive intermediate transformation has only sampled second-implementation replication, although the core universe and all final bases have independent checks.
6. Novelty can change rapidly because multiple 2026 groups are active on this problem.

These limitations are the principal targets for independent expert review.

## 12. Data and code availability

All new order-19 source, finite result logs, hostile audits and the publication gate are in the private project repository under
`publication_scout/opportunities/PS-L056_earth-moon-n19/`, with the historical leaf-16 sources/results at
`src/p03/leaf16/` and `results/P03/leaf16/`.

No public release is authorized by this manuscript.

## 13. AI-use disclosure draft

> Large-language-model agents were used extensively for literature scouting, proof development, code generation, finite computation, adversarial proof review, reproducibility engineering and manuscript drafting. The computational evidence is supplied with independently structured encodings, exact certificates where retained, negative controls and a clean-checkout gate. All claims remain subject to independent human mathematical and bibliographic review. The human author will determine final authorship, disclosure wording and submission responsibility under the target venue's policy.

## References

- M. Kirchweger, M. Scheucher, S. Szeider, **SAT-Based Generation of Planar Graphs**, SAT 2023, LIPIcs 271, Article 14. DOI 10.4230/LIPIcs.SAT.2023.14.
- S. Szeider, **Biplanar graphs with independence number two are 9-colorable**, arXiv:2609.28102, 2026. Supplement: Zenodo 22913639.
- J. von Postel, T. Schweser, M. Stiebitz, **Point partition numbers: decomposable and indecomposable critical graphs**, arXiv:1912.12654v2, 2021.
- A. Kostochka, M. Yancey, **Ore's conjecture on color-critical graphs is almost true**, J. Combin. Theory Ser. B 109 (2014), 73–101; arXiv:1209.1050.
- EpsilonPhoenix, **earth_moon_small_order**, public computer-assisted proof repository, commit `47c8a9b928835365ae28e082f37263451a734805`, accessed 2026-10-05.
- A. Trivedi, **Biplanar clique blow-ups of C5 are 9-colourable**, Zenodo 22074335, 2026.

Classical sources for Gallai's critical-graph theorems and the thickness of complete graphs are identified in the detailed proof and should be checked against bibliographic databases before submission.
