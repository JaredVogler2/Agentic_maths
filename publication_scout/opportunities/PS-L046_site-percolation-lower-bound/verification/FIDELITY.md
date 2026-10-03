# Statement-fidelity memo: PS-L046 F01 against van den Berg–Ermakov 1996

Date: 2026-10-03. Source re-read today: A. Ermakov, PhD thesis (CWI), Chapter 2, pp. 23–38, a reprint of
J. van den Berg and A. Ermakov, "A new lower bound for the critical probability of site percolation on the square
lattice", Random Structures and Algorithms 8(3) (1996) 199–212 (the journal reference is from the thesis footnote,
p. 23). Source: https://ir.cwi.nl/pub/25488/Thesis_AErmakov.pdf, sha256
596ec4145af87f72daa7ec1229c509a673b995e7985962381cb6626e8c376e5f. Text extracted with pdftotext. The quotations
below are verbatim up to OCR artefacts, and words I have restored are marked [ ].

## 1. The published statement (quoted)

* p. 24: "**Theorem 2.1** The critical probability for site percolation on the square lattice is larger than
  0.556." The introduction calls it "Theorem 1.1 below", so this is the journal numbering. I have not seen the
  journal page with the statement: UNVERIFIED_FROM_MEMORY.
* Definitions, pp. 24–25: "Let G be a vertex transitive, countably infinite graph … Suppose each vertex is,
  independently of all others, open (usually denoted by 1) with probability p and closed (0) with probability 1 − p.
  An open cluster is a maximal connected subgraph of which all vertices are open. Let v be any vertex of G and define
  the percolation probability θ(p) = P(v belongs to an infinite open cluster). (2.1) Next we define the critical
  probability p_c = inf{p : θ(p) > 0}. (2.2)"
* p. 25: "The square lattice, which we denote by S in this paper, is the graph whose vertices can be viewed as points
  with integer coordinates in the plane, and where two vertices v and w share an edge … iff their Euclidean distance
  ‖v − w‖ equals 1."
* Abstract: the best lower bounds before theirs, to three digits, were "0.503 [Tót85], 0.522 [Zue88] and … 0.541
  [MP89]".

## 2. The new statement

F01 / `../findings/F01_full-history-bound-0556788/PROOF_reduction.md`, Theorem A and its Corollary:

> For independent site percolation on Z^2 with nearest-neighbour adjacency, p_c^site(Z^2) := inf{a : θ(a) > 0} ≥
> 139197/250000 = 0.556788, where θ(a) is the probability that the origin lies in an infinite open cluster.

## 3. Same quantity? Item-by-item check

| item | vdBE | F01 | same? |
|---|---|---|---|
| graph | S: Z^2, edges at Euclidean distance 1 | S = Z^2, nearest-neighbour (PROOF §0) | yes |
| model | site percolation, i.i.d. vertices, open with probability p | site percolation, i.i.d. Bernoulli(a) | yes |
| θ | P(a fixed vertex is in an infinite open cluster) | same (PROOF §0); translation invariance makes the vertex irrelevant | yes |
| p_c | inf{p : θ(p) > 0} | inf{a : θ(a) > 0} | yes |
| direction of the bound | lower bound, strict: "> 0.556" | lower bound, non-strict: "≥ 0.556788". It implies p_c > 0.556 and p_c > 0.5567, so the new bound is strictly stronger | stronger, same kind |
| auxiliary objects | L, S\*, Fisher's inequality (Thm 2.2), growth process | the same L, S\* and Fisher's inequality, the same growth process (PROOF §1–2) | same framework |

**Parameter naming.** The two documents use the letter p in opposite roles; there is no mismatch in substance.
* In vdBE, p is the parameter of the auxiliary lattice L, and the bound is 1 − p with p = 0.444.
* In F01 the certificate is at p = 0.443212 for L, giving 1 − p = 0.556788 for S.
* PROOF_reduction.md writes q = 1 − p for the S-parameter, following vdBE.

**Other definitions of p_c.** Some books define p_c through the a.s. existence of an infinite cluster, or through
the expected cluster size (p_T). For Z^2 site percolation the first coincides with p_c = p_H by Kolmogorov's 0–1
law. The equality of p_T and p_H is a separate theorem (Menshikov 1986; Aizenman–Barsky 1987; both
UNVERIFIED_FROM_MEMORY). The bound concerns p_H, which is the quantity vdBE bound.

## 4. Not covered by this memo

* The digits of the numerical estimate 0.5927460 are UNVERIFIED_FROM_MEMORY. They are irrelevant to the bound.
* The hexagonal-lattice bounds mentioned in the lead are out of scope.
* Whether any later work (after 1996) improved 0.556 is a novelty question. It is tracked separately in the deep
  dive (§2), and the forward-citation check is still incomplete.

**Verdict:** the new statement is about exactly the quantity vdBE bound (site percolation, Z^2 nearest-neighbour,
p_c = inf{p : θ(p) > 0}), and it is strictly stronger (0.556788 > 0.556).
