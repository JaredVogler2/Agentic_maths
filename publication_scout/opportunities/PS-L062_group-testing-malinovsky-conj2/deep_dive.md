# PS-L062 deep dive: Malinovsky (2020) Conjecture 2 (GPTA optimal among all nested procedures)

Written 2026-10-03. Sections 1-2 (novelty gate) were written before any computation beyond a smoke test.

## 1. Frozen statement

**Setting (GGTP).** Units u_1..u_N independent, u_i defective with known p_i in (0,1), q_i = 1 - p_i. A group test of
a set is positive iff it contains a defective. Objective: classify all units, minimising the expected number of tests.

**Nested class (verbatim, Malinovsky 2020, arXiv:1805.01345v3 p.3, quoting Sobel-Groll 1959).**
"(a) At each stage t ... the set S is partitioned into disjoint sets B_t, C_t, and D_t, where set C_t is a set of
classified units, set B_t is a binomial set, and set D_t is a defective set. ... If at any stage during the process
|D_t| = 1, then ... this sole defective item should be moved from set D_t into set C_t.
(b) At each stage t of the algorithm execution, if D_{t-1} is not empty, then a proper subset D'_{t-1} of D_{t-1} is
tested. If the outcome of testing D'_{t-1} is positive, then C_t = C_{t-1}, D_t = D'_{t-1} and B_t = N - C_t - D_t
(follows from Result 1 below); if the outcome of testing D'_{t-1} is negative, then C_t = C_{t-1} + D'_{t-1},
D_t = D_{t-1} - D'_{t-1}, and B_t = B_{t-1}. Otherwise, if D_{t-1} is empty and B_{t-1} is not empty, then a subset
B'_{t-1} of B_{t-1} is tested. [positive: D_t = B'_{t-1}, B_t = B_{t-1} - B'_{t-1}; negative: C_t = C_{t-1} + B'_{t-1}]."
Choices may depend on the whole history (a procedure is a decision tree). Result 1 (Sobel-Groll, generalised): given
a defective set I and a defective proper subset I_1, the posterior of I - I_1 equals the prior.

**GPTA (verbatim, Malinovsky 2020 Definition 1, p.9).** "Let u_1,...,u_N be the fixed initial order of units to test
... (a) Test the pair {u_1,u_2}. If the outcome is negative, then continue by testing the next pair unless only one
unit is left, in which case we test that unit. (b) If the outcome is positive, then test the unit with the greater
probability of being good ... If unit u_j1 is found to be good, then the other unit u_j2 ... is defective by
deduction. Otherwise, if the tested unit u_j1 is defective, then ... units u_j2, u_3, ..., u_n remain to be tested.
Continue with testing the next pair of units." Malinovsky-Skorniakov 2025 (arXiv:2506.15797v1, Def. 2) say the same:
"if this unit is defective, add it to the classified set and return the other unit to the binomial set", with Step 1
"Select the first two units from the binomial set". Reading used here (consistent with the 2020 worked GPTA tree for
order 2 of Example 1, p.11): the returned unit is placed at the FRONT of the remaining order. Ambiguity noted: if the
returned unit were placed elsewhere the GPTA family changes; we also compute the fully adaptive pairwise optimum,
which lower-bounds every such variant.

**Conjecture 2 (verbatim, Malinovsky 2020, p.12).** "For all integer positive values of N and all p_i, i = 1,...,N in
the interval [1 - 1/sqrt2, (3 - sqrt5)/2], the generalized pairwise testing algorithm is the optimal nested procedure
(at the boundary values, GPTA is an optimal nested algorithm); that is, within the class of nested procedures, this
approach minimizes the expected total number of tests with respect to all possible testing orders."
Restatement in Malinovsky-Skorniakov 2025 (Conjecture 2, p.7): "For every positive integer n and for every set of
defect probabilities p_1,...,p_n lying in the interval [1 - 1/sqrt2, (3 - sqrt5)/2], the GPTA, when applied to the
units u_1,...,u_n arranged in the (as-yet unknown) optimal order, is an optimal nested procedure."

**Operational form tested here.** For fixed N and p in the range: OPT_nested(p) := min over all nested procedures of
E[#tests]; GPTA*(p) := min over the N! initial orders of E_GPTA(order). Conjecture 2 asserts OPT_nested(p) = GPTA*(p).
A counterexample is a p vector in the range with OPT_nested(p) < GPTA*(p), confirmed in exact rational arithmetic.

## 2. Prior-art audit (§12), 2026-10-03

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes (via secondary) | Sobel-Groll 1959 (nested class), Yao-Hwang 1990 (pairwise optimal for common p iff p in R-range), Kurtz-Sidi 1988 (O(N^3) DP for order-preserving nested). All UNVERIFIED_FROM_MEMORY / known only through the full-text restatements in Malinovsky 2020 and M-S 2025. | Homogeneous case settled by Yao-Hwang 1990; heterogeneous order-free case open. |
| strongest current work | yes | Malinovsky & Skorniakov, "The Optimality of a Nested Generalized Pairwise Group Testing Procedure", arXiv:2506.15797v1 (18 Jun 2025), full text read 2026-10-03 (PDF sha256 in literature/pdf_SHA256SUMS); published IEEE Trans. Inf. Theory 72 (2026, Feb.) 1142-1148, doi:10.1109/TIT.2025.3647637 (Crossref metadata only; published text NOT read). | Proves Conjecture 1 (order-preserving). Comment 1(a): "Conjecture 2 remains open. However, the main part of our proof applies in this case as well: the only missing components are an explicit formula for the expected number of tests and a proof that the optimal procedure cannot begin by testing a single unit." Also: "the optimal nested procedure never begins with more than two units" in the range. |
| papers citing the strongest work | yes | Semantic Scholar citations API 2026-10-03: citers of 2506.15797 = {Skorniakov, "On the Optimal Nested Ordered Algorithm", MCAP 27 (2025), doi:10.1007/s11009-025-10211-4 (metadata only; paywalled)}. Citers of 1805.01345: Skorniakov MCAP 2025; M-S 2025; Cizikoviene-Skorniakov BJPS 2024 (arXiv 2207.10331, homogeneous pairwise moments); Malinovsky-Albert 2021 StatsRef (arXiv 2102.03652, full text grepped: cites the 2020 paper, no statement on Conj. 2); "Application-oriented mathematical algorithms for group testing" 2020. OpenAlex rate-limited. | No citer claims a resolution of or counterexample to Conjecture 2. The MCAP 2025 paper (O(n^2) ordered DP, per M-S 2025) is about order-preserving procedures; its text was not read (gap). |
| exact equations / distinctive numbers searched | partial | Example 1 numbers (3.8454, 3.7977344) used as reproduction targets (Section 3); web search for "generalized pairwise testing algorithm" conjecture counterexample (2026-10-03, snippet level). | Nothing beyond the papers above. |
| equivalent formulations / older terminology | partial | "generalized binomial group testing", "heterogeneous population", "nested procedure" + "unequal probabilities"; Kurtz-Sidi multi-access framing; alphabetic-tree / Hu-Tucker framing (M-S 2025 Lemma 2). | No order-free nested optimum computation found. |
| recent preprints (last 24 months) | yes | WebSearch (extended) x2, arXiv listing search (arXiv API rate-limited 2026-10-03), Semantic Scholar. | Only M-S 2025 and Skorniakov MCAP 2025. |
| theses / dissertations | no | Not searched in depth (Vilnius University theses of Cizikoviene would be the candidate). | Gap. |
| code and data repositories | partial | GitHub search not done; no code linked from the papers. | Gap (minor). |
| author pages / errata | partial | arXiv abs page of 2506.15797: only v1 (2026-10-03). | No erratum seen. |
| negative results that could rule out the idea | yes | Malinovsky 2020 p.13: reviewer's interleaving order guess optimal for N=4 but "not optimal for N=6"; Remark 1 of M-S 2025: increasing order is not optimal. | These concern the best order for GPTA, not GPTA vs nested optimum. Malinovsky 2020 abstract: "we were only able to empirically verify the first one" -- i.e. Conjecture 2 was NOT computationally checked in print. |
| source that poses the question verbatim (quote it) | yes | See Section 1 (both papers, full text). | Posed 2020, reaffirmed open June 2025. |
| competition (AI-assisted preprints, problem lists) | partial | Web searches 2026-10-03; no problem-list entry known. | None found. |
| "assume it is already solved" | partial | Read in full: Malinovsky 2020 (arXiv v3), M-S 2025 (arXiv v1); grepped Malinovsky-Albert 2021 survey. NOT read: published IEEE TIT version, Skorniakov MCAP 2025, Malinovsky-Albert 2025 encyclopedia entry (doi:10.1007/978-3-662-69359-9_262). | Gap: the published TIT version (Feb 2026) or the 2025 encyclopedia entry could update the status of Conjecture 2. |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` -- with the caveat that the confirmation rests on the June 2025
arXiv text ("Conjecture 2 remains open") plus searches; the Feb 2026 published version and two 2025 paywalled items
were not read.

Note on the interval: the 2020 paper uses the closed interval [1-1/sqrt2,(3-sqrt5)/2] ~ [0.29289, 0.38197]; the task
statement uses the open interval. All tests below use rational p strictly inside.

## 3. Feasibility pilot (2026-10-03; about 25 CPU-minutes in total, single core)

* Implementation A `work/nested_dp.py`: exact DP over nested states (B, D) as bitmasks (generic number type), GPTA
  recursion for a given order, brute-force min over orders, and the adaptive GPTA-structured optimum.
* Baseline: all 12 GPTA values of Malinovsky 2020 Table 1 and the Huffman bound 3.7977344 reproduced exactly
  (`work/repro_example1.out`, `work/huffman_bound.out`); Yao-Hwang homogeneous optimality reproduced N = 2..9
  (`verification/negative_controls.out`). Finding F04.
* Screen (`work/scan_float.py`, `work/random_scan.py`): N <= 6 no violation on 4,950 grid + 2,000 random float
  instances and on 5,205 exact grid + 1,400 exact random instances (F02). N = 7: 3,432 / 6,435 grid and 500/500
  random instances violate; N = 8: 60/60 random violate.
* Counterexample (F01): p = (3/10 x4, 3/8 x3): OPT_nested = 33126821/5120000 < GPTA* = 33135893/5120000, gap
  567/320000. Confirmed by an independent exhaustive simulator (`verification/verify_counterexample.py`, B) on an
  explicit decision-tree certificate, OPT reproduced by a multiset DP (C), robust to four readings of where GPTA
  puts the returned unit (`work/gpta_readings.out`). Negative controls 44/44.
* Side observation (F03): OPT_nested = best adaptive pairwise procedure in every instance checked (N up to 10).
* Not done: piecewise-polynomial certification in p; non-nested (fully general) optimum; part (b) of the lead
  (homogeneous general optimum tables).

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Conjecture 2 is stated open in M-S 2025 (arXiv v1, Comment 1(a)) and never computationally tested in print (Malinovsky 2020 abstract), but the Feb 2026 published TIT text and two 2025 paywalled items were not read. |
| Significance | 5 | Disproves a published conjecture (Malinovsky 2020, ASMBI 36:1029-1036, Conjecture 2, p.12 of arXiv v3), reaffirmed open by Malinovsky-Skorniakov 2025 (Comment 1(a)), subject to the statement-fidelity check on the fixed-order reading. |
| Agent comparative advantage | 4 | The violation needs N = 7 with heterogeneous p and an order-free nested DP that neither paper ran; it took minutes of exact computation. |
| Verification strength | 5 | A 7-unit decision tree plus 5040 GPTA orders is checked exhaustively in exact rationals in about 3 s by a definition-level simulator. |
| Compute feasibility | 5 | The whole pilot used about 25 CPU-minutes on one core. |
| Data accessibility | 5 | Pure probability; no data. |
| Time to first falsifiable result | 5 | The first violation appeared in the first timing run (minutes). |
| Path to minimum publishable unit | 4 | A short note (counterexample + smallest N + corrected adaptive-pairwise conjecture with evidence) stands on its own even without proofs. |
| Prior-art saturation (5 = low risk) | 4 | Small community (Malinovsky, Skorniakov and coauthors); the main risk is that the authors themselves noticed this in the 2026 published version or later work. |
| Venue fit | 4 | Statistics & Probability Letters, Sequential Analysis, MCAP, or a comment to IEEE TIT / ASMBI fit a counterexample note. |
| Reproducibility | 5 | One command reproduces the certificate check from a clean checkout in seconds, pure Python standard library. |
| Human-expert dependency (5 = low) | 3 | The reading of "GPTA in the optimal order" (fixed vs adaptive pairing) must be confirmed by a group-testing expert, ideally the conjecture's author. |

Lead class (brief §5.1): published conjecture with a finite, exactly checkable counterexample (falsification of a
small-community conjecture). Track-P gates: comparative advantage 4 >= 3, verification 5 >= 3: PASS.
EV per run (ordinal): high -- P(correct and novel) is moderately high (exact certificate; risks are statement
fidelity and an unread 2026 version), value is significance 5, and the remaining work to EXPERT_REVIEW_READY is a few
runs (red team, published-version read, manuscript). Agreement among the three code paths is correlated evidence
(one agent, one reading of the definitions).

## 5. Decision

Gates: safety PASS (pure mathematics of pooled testing); data ethics N/A; IP/employment: no IP angle; licenses: own
code only.

High-ceiling test: significance 5, but the problem is small and nearly finished; it belongs in the main portfolio,
not the high-ceiling lane.

**GO.** Reason: an exact, independently checked counterexample to a published, explicitly-open conjecture exists at
N = 7, the novelty gate shows no prior resolution in the sources read, and the remaining work is short. Next gates:
(1) read the published IEEE TIT 72 (2026) 1142-1148 version, Skorniakov MCAP 2025 and the 2025 encyclopedia entry
for any change in the status of Conjecture 2; (2) statement-fidelity memo on the fixed-order reading; (3) hostile
red team plus a second agent re-implementing from the definitions; (4) find the minimal violating configurations
(smallest N proof that N <= 6 never violates, or a violation at N <= 6), and the region of violation at N = 7.
Kill criteria: KILL (or PRIOR_ART_COLLISION) if a published source already reports this counterexample or states a
definition of GPTA under which the order may adapt to history; RETIRE_OR_REFRAME if the author's intended reading is
the adaptive one (then pursue F03 as the reframed question).
