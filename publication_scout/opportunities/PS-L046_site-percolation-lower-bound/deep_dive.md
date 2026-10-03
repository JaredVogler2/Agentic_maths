# PS-L046 deep dive: rigorous lower bound for the square-lattice site percolation threshold

Automated workflow run, 2026-10-03. Template: `templates/deep_dive.md`. Brief §8.1, §8.2, §12.

## 1. Frozen statement
Source wording (van den Berg & Ermakov 1996, RSA 8:199–212; full text read in Ermakov's thesis Ch. 2):
"Theorem 2.1 The critical probability for site percolation on the square lattice is larger than 0.556." Here p_c =
inf{p : θ(p) > 0} for independent site percolation on Z^2 with nearest-neighbour adjacency.
Earlier records listed in the same paper: 1/2 (Hammersley/Harris; strict, Higuchi 1982), 0.503478 (Tóth 1985),
0.522105 (Zuev 1988), 0.5416 (Menshikov–Pelikh 1989).

Question (lead PS-L046): prove p_c^site(Z^2) ≥ 0.556 + δ for some δ > 0, with exact, checkable verification.
* Counts as a solution: any rigorous bound above 0.556.
* Counts as partial: a reproduction plus a quantified route.
* Ambiguity: none in the definition. Note that the vdBE method itself certifies 0.5560829, not just 0.556 (F02), so
  a meaningful improvement must exceed 0.5560829.
* Numerical target: 0.5927460 (UNVERIFIED_FROM_MEMORY for the digits).
* Out of scope for this pilot: the hexagonal-site bounds in the lead (0.656246 < p_c < 0.739695), which were not
  checked (UNVERIFIED).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | vdBE §1 history (full text), 2026-10-03 | Chain 1/3 → 1/2 → 0.503 → 0.522 → 0.5416 → 0.556; all Harris/Fisher-type comparisons. |
| strongest current work | yes | vdBE 1996 full text (thesis Ch. 2, incl. figures), 2026-10-03 | Record 0.556 (method's exact value 0.5560829, F02). Remark (iv): more conditioning information would help but "not sufficient to justify the extra amount of work". |
| papers citing the strongest work | **partial** | OpenAlex and Semantic Scholar both rate-limited (no citing list obtained); WebSearch hits citing it: Don 2015 (fractal percolation), Malarz et al. 2025, Riordan–Walters 2007 | No citing work with a new Z^2 site lower bound found; forward-citation list INCOMPLETE (red-team item). |
| exact equations / distinctive numbers searched | yes | "0.556" + site percolation + square lattice; "0.5416"; "lower bound" phrases (WebSearch standard + extended) | All hits still quote 0.556 as the best rigorous lower bound (e.g. Malarz et al. 2025 intro via snippet). |
| equivalent formulations / older terminology | yes | "critical probability" vs "percolation threshold"; matching lattice / Fisher inequality; "1-independent"; "substitution method"; "lattice animals/interfaces" (arXiv API, `literature/arxiv_query.sh`) | Georgakopoulos–Panagiotis 2021 (interfaces ⇒ ṗ_c(Z^3) > 0.2522; Z^2 version weak); Virchenko–Cherkashin 2025 (0.34/0.38). |
| recent preprints (last 24 months) | yes | arXiv API queries (10 queries, results in `literature/arxiv_results.txt`), WebSearch 2024–2026 | Only upper-bound work (Oberly–Wierman 2024 chapter; 2025 talk) and Monte Carlo estimates. |
| theses / dissertations | partial | Ermakov thesis (full text, the record's own source); Oberly (JHU) poster not fetchable (TLS) | Nothing newer on lower bounds. |
| code and data repositories | yes (light) | none referenced; GitHub not searched beyond web search | — |
| author pages / errata | partial | van den Berg CWI pages (lecture notes hit, not read) | no erratum known. |
| negative results that could rule out the idea | yes | vdBE Remark (ii) (μ̂ is optimal for their 8-vertex window: confirmed, F02); Riordan–Walters on difficulty of rigorous intervals | Our F03: full-history single-parent method stops at 0.5567881; the exact-BBW route needs s ≈ 80 boxes. |
| source that poses the question verbatim | partial | vdBE Remark (iv) poses the extension; Riordan–Walters: "it seems to be hard to obtain narrow intervals between rigorous upper and lower bounds" | No problem list poses "improve 0.556" verbatim. |
| competition (date checked 2026-10-03) | yes | Wierman group (JHU: Oberly–Wierman 2024, 2025 talk) works on upper bounds by substitution; no AI-assisted preprints on this constant found | Low competition for the lower bound. |
| "assume it is already solved" | yes | Read vdBE in full; Riordan–Walters §I–II; Georgakopoulos–Panagiotis §2, §4; Virchenko–Cherkashin §6–7 | None contains a bound above 0.556. Bollobás–Riordan (2006) and Grimmett (1999) books not checked (memory: both cite 0.556). |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003`, with the caveat that the forward-citation list of vdBE was not
obtained (APIs rate-limited) and the specialist databases (MathSciNet/zbMATH) were not checked.

## 3. Feasibility pilot (about 15 CPU-minutes in total)
* **A0 reproduction** (`work/A0_reproduce_vdbe.py`, 1 min). All 13 vdBE table entries match to 6 digits. The brute
  force of Prop. 2.6 (1728 inequalities) gives the exact critical value 1 − p* = 0.5560829132 (F02).
* **A1/A2 full-history method** (`work/A1_tree_bp_box.py`, `work/A2_certify_box.py`, under 1 s each).
  * The history of the vdBE growth process is η on a tree's edges, so the posterior of the selected vertex is an
    exact belief-propagation product.
  * Box outer approximation of all reachable beliefs, plus an exact-rational post-fixed-point certificate.
  * **Certified p_c ≥ 0.556788** (also 0.55678 with slack 1.6e-5). Not certified at 0.5568, which is the control
    (F01).
* **A3 exact convex hulls** (`work/A3_tree_bp_polygon.py`). The same critical value 0.5567880904, so this is the
  method's optimum (F03.1).
* **A4 Monte Carlo of p_c(L)** gives ≈ 0.424, so the L-route ceiling is ≈ 0.576 (F03.2, not rigorous).
* **A5 BBW-route gauge.** The box size needed at q = 0.443 is s ≈ 80, so the exact route is infeasible (F03.3).
* **Independent check** (`verification/check_histories_bruteforce.py`). Real growth-process histories on Z^2 are
  analysed by brute-force enumeration (no BP). The beliefs stay inside the certified box and domination holds (see
  `verification/check_histories_bruteforce.out`).
* **Not done:** multi-parent / adaptive exploration schemes (the Menshikov–Pelikh feature), larger comparison
  lattices, and the hexagonal lattice.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | No rigorous improvement of 0.556 found in 30 years across arXiv, web and the record's own thesis (§2), but the forward-citation list could not be pulled (APIs rate-limited). |
| Significance / impact if correct | 3 | A pushed bound on a classical constant that books and papers cite (vdBE 1996; Riordan–Walters 2007 §I lists rigorous bounds as a type of result), but the certified gain so far is +0.0008. Reaching about 0.56–0.57 would make it a clearer 3+. |
| Agent comparative advantage (§5) | 4 | vdBE did the local comparison by hand and explicitly skipped richer conditioning as "not justified by the work" (Remark iv). Automated exact search over comparison schemes is exactly what an agent does cheaply (A2 runs in under 1 s). |
| Verification strength | 4 | The finite part is an exact-rational certificate checkable in seconds, plus an independent brute-force history check. The reduction lemma (tree-structured history) is short but still needs a human-checked written proof. |
| Compute feasibility | 5 | Everything so far ran in seconds to minutes on 1 core. |
| Data accessibility | 5 | Purely mathematical; no data. |
| Time to first falsifiable result | 5 | The first certified improvement came inside the pilot (F01). |
| Path to minimum publishable unit | 3 | 0.556788 alone is a thin note. Partial results (F01 plus the reduction lemma plus the scheme ceiling) could form a short paper, more convincingly with a multi-parent extension. |
| Prior-art saturation risk (5 = low risk) | 4 | A tiny community; the only active rigorous group (Wierman/JHU) targets upper bounds by substitution. Small residual risk from unread forward citations. |
| Venue fit | 3 | Short notes on percolation bounds fit Electron. Commun. Probab., Random Struct. Alg., J. Stat. Phys. or Experimental Math. (none checked for current scope). |
| Reproducibility | 5 | One command, under 1 s, standard Python only (`python3 A2_certify_box.py 443212 1000000`). |
| Human-expert dependency (5 = low) | 3 | The coupling argument reuses vdBE verbatim, but the new step (exactness of tree belief propagation for the history) should be checked by a probabilist before any claim leaves the repository. |

Competition (checked 2026-10-03): low. JHU's Oberly–Wierman work on upper bounds; no AI-assisted work on this bound
was found.

Lead class (brief §5.1): C (rigorous numerics / certified constant bounds). The track-P gates pass (comparative
advantage 4 ≥ 3, verification 4 ≥ 3).
EV per run (ordinal): P(correct and novel) is moderately high (≈ 0.6, limited by the unreviewed lemma and the
incomplete citation check). Value is moderate (a 30-year-old record, small gain) with upside if multi-parent schemes
add ≥ 0.002. P(terminal) is high (cheap, exact). Remaining runs are about 4–8. That gives EV above the median
tier-C lead, but below any project near handoff.

## 5. Decision
Gates: safety pass (pure mathematics); data ethics n/a; IP/employment n/a (track P); licenses: standard-library
Python only.
High-ceiling test: no. Significance is 3; this is a steady, verifiable improvement, not a high-ceiling problem.

**GO** (to the GO queue; `portfolio_role` stays `none` until the orchestrator assigns a slot). Reason: a certified
improvement already exists, and a clear next attack has a pre-registered done-criterion. The next attack is A6:
exploration with several parents per child and adaptive edge tests, where the conditioning is localised by
vdBE-style mixtures over separator ε's. The pilot shows the single-parent scheme is exhausted at 0.5567881 and the
L-route ceiling is ≈ 0.576.

Kill / reframe criteria (pre-registered 2026-10-03):
* **K1:** any flaw found in the F01 reduction by a red-team pass ⇒ withdraw F01 and PARK.
* **K2:** a prior-art collision in the forward-citation check of vdBE ⇒ `PRIOR_ART_COLLISION`.
* **K3:** if A6 (multi-parent or adaptive schemes) does not certify ≥ 0.5575 within 3 work blocks, stop extending.
  Either finish F01 plus the lemma as a short note (finish slot, if the owner wants it) or PARK.
