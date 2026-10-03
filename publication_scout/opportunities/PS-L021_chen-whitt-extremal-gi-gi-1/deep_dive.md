# PS-L021 deep dive (2026-10-02)

## 1. Frozen statement
Line 1 of display (1) of Chen & Whitt (preprint 2021-04-04, restating Theorems 1 and 3 of QUESTA 97 (2021)): for
GI/GI/1 with W_0 = 0, F ∈ P_2(1, c², [0, M]), bounded-support G with mean ρ < 1, all 1 <= n <= ∞ and k >= 2,
E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k], with F_0, F_u as in STATUS.md. A solution is an explicit
(F, G, n, k) violating either inequality, certified exactly (finite n) or with rigorous enclosures (n = ∞); a partial
result is a proof for a restricted class (n = 1 is done, F03).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partial | Daley–Kreinin–Trengove 1992, Whitt 1984, Wolff–Wang 2003 known only via S3/S4 citations (not read) | k = 1 extremal problem; not about k >= 2 orderings |
| strongest current work | yes | Correction 2022 (full text, 2026-10-02); preprint S3 (full text); S4 (full text) | Theorems 1–3 are conjectures; only Lemma 5 has a published counterexample |
| papers citing the strongest work | yes (S2 API) | 15 citers of QUESTA 97 paper (metadata/abstracts, 2026-10-02); 0 citers of the correction returned | no claimed resolution |
| exact equations / distinctive numbers | yes | web searches for the orderings / counterexamples (snippets) | nothing |
| equivalent formulations / older terminology | partial | "extremal queues", "tight bounds given two moments", "Tchebycheff systems" | nothing beyond the Chen–Whitt line and MAD-dispersion papers (different dispersion measure) |
| recent preprints (arXiv 2024–2026) | partial | arXiv 2409.17962, 2310.09995, 2503.21678 (abstracts via S2) | not about these orderings |
| theses / dissertations | no | Yan Chen's Columbia thesis (doi:10.7916/jev0-cy73) blocked by an anti-bot page | GAP |
| code and data repositories | no | — | — |
| author pages / errata | partial | Whitt's page behind Cloudflare; correction read | the 2021b and 2022 cumulants working papers not accessed: GAP |
| negative results that could rule out the idea | yes | n = 1 is a theorem (F03); k = 1 failures known | consistent with our findings |

Openness label: `OPEN_CONFIRMED_AS_OF_2026-10-02` for "is display (1) line 1 true for k >= 2", with the gaps above
(not a novelty claim for our counterexamples).

## 3. Feasibility pilot
Pilot (2026-09-27, `DEEP_DIVES/pilots/chen_whitt/cw.py`, to move to work/A0_pilot/): 76 exact comparisons, no violation.
Today: float screens (work/A1_exact_lindley/screen.py, seeds 1–3, 12 000 instances, ~5 min each on one core) found
violations; exact grid searches confirmed; steady-state enclosures take ~20 s per law (work/A2_steady_state).

## 4. Scores
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Correction (2022) explicitly leaves Theorems 1–3 open; no resolution found in the citation graph (2026-10-02); unread working papers keep this below 5. |
| Significance / impact | 3 | Settles a withdrawn published theorem in extremal queueing; niche community (QUESTA/OR). |
| Agent comparative advantage | 5 | Counterexamples were found within an hour of exact search (F01). |
| Verification strength | 5 | Exact rationals, three implementations, checkable in seconds (verification/). |
| Compute feasibility | 5 | Everything ran on one core in minutes. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 5 | Same day. |
| Path to minimum publishable unit | 4 | A short note "counterexamples to the k >= 2 orderings" is publishable even without a positive theorem; strength depends on the original hypotheses. |
| Prior-art saturation risk (5 = low) | 4 | Essentially one group; unread working papers are the risk. |
| Venue fit | 4 | Queueing Systems (which published the theorem and the correction), OR Letters, Stochastic Models. |
| Reproducibility | 5 | `bash verification/verify_publication.sh` (~3 min). |
| Human-expert dependency (5 = low) | 3 | Needs the published theorem text and an expert to confirm the hypotheses are met. |

## 5. Decision
Gates: safety pass (§3.1, pure queueing math); data ethics n/a; IP/employment: none apparent (owner to confirm field);
licences: source PDFs not stored in the repo.

**GO** (portfolio role secondary). Reason: the done-criterion is met (exact counterexamples, independently verified;
steady-state certificates), and the residual risk is a reading gap, not a mathematical one.
Kill criteria: (a) the published Theorems 1–3 have hypotheses excluding all constructible counterexamples (including
smoothed ones), or (b) a prior explicit counterexample is found → PRIOR_ART_COLLISION.
