# PS-L037 deep dive (2026-10-04, claude/jolly-faraday-ydip6g)

## 1. Frozen statement
For integers d, n, let M(d,n) be the maximum number of Nash equilibria (artificial equilibrium excluded) of a
nondegenerate d x n bimatrix game ("no mixed strategy has more pure best responses than the size of its support",
S1 §2.1). Target sizes from the lead: M(4,6), M(5,6), M(6,6), M(4,n). Source wording: S1 Conjecture 16 ("for any even
d and n ... the maximum number of equilibria is obtained for dual cyclic polytopes P and Q with Q labeled with the
swap permutation"), and S1 after Thm 10 ("One may therefore conjecture that Theorem 10 describes games with the
maximum possible number of equilibria. However, this conjecture is near-impossible to prove ..."). Ambiguity: S1
counts "equilibria" including the artificial one; M counts Nash equilibria (S1 Thm 9 uses "Nash equilibria" = 17 for
4x5). A solution = exact value with proof/certificate; partial = new bounds.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Quint–Shubik 1994/97, Keiding 1997, McLennan–Park 1999, von Stengel 1999 (as cited in S1; not read) | 4x4 = 15, 4xn <= (n^2+5n+2)/2, 6x6 >= 75 |
| strongest current work | yes | S1 arXiv:2609.24878v1 (full_text, 2026-10-04); S2 arXiv:2411.12385v3 (full_text) | 4x5 = 17 (Thm 9); 4x6, 6x6 open; Conj. 15, 16 |
| papers citing the strongest work | partial | S1 is 13 days old; arXiv API newest "Nash equilibria"+"bimatrix" abstracts (metadata, 2026-10-04) | nothing citing/extending S1 found |
| exact equations / distinctive numbers searched | yes | web search "4 x 6 ... 29" (snippet) | nothing |
| equivalent formulations / older terminology | partial | "completely labeled vertex pairs", "Quint-Shubik", "best-response polytopes" in S1/S2 bibliographies | covered by S1's related work |
| recent preprints (last 24 months) | yes | arXiv listing; S1 v1 only; S2 v3 | no 4x6 result |
| theses / dissertations | no | Ickstadt PhD (Frankfurt) may exist; not found/read | owner task |
| code and data repositories | yes | github.com/mo271/polytope-data (data, full); S1 code "will be made public" (not yet found) | data used |
| author pages / errata | no | von Stengel LSE page not checked | owner task (5 min) |
| negative results that could rule out the idea | yes | S1: Conj. 16 "near-impossible to prove" in general; stable-set bound not tight at 4x5 (20 vs 18) | at 4x6 it is tight (F03) |
| source that poses the question verbatim | yes | S1 Conjecture 16 (quoted §1) | (4,6) is a named case of it |
| competition | yes | single active group (S1, S2 within 12 months), date checked 2026-10-04 | high priority risk |
| "assume it is already solved" | yes | S1 read in full: 4x6 not settled, no table of d x n maxima beyond 4x5 | open as of 2026-10-04 |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` (F01).

## 3. Feasibility pilot
`work/A1_exact_enumerator/` (exact enumerators; 9 games, seconds) reproduced every published count (F02).
`work/A2_stable_set_4x6/` (Firsching data; hulls 5.3 min on 2 cores; CP-SAT 3 min on 2 cores) reproduced S1's
stable-set statistics for 8 and 9 facets, then gave max bound 30 over 10 facets (F03): the pilot settled 4x6,
conditional on the published stable-set theorem and the published classification.

## 4. Scores (0–5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | S1 (2026-09-21) does not state M(4,6); F03 fills it, but it is S1's method one step up |
| Significance | 4 | proves the (4,6) case of S1's Conjecture 16 (Ickstadt–Theobald–von Stengel 2026, §5.4, p.29), a substantial special case of a published conjecture, not the conjecture itself |
| Agent comparative advantage | 4 | exhaustive check over 162,004 public polytopes took about 10 CPU-minutes (F03) |
| Verification strength | 4 | exact lower-bound game (two enumerators) + two independent solvers for the bound; depends on S2 Thm 3 and S3 data |
| Compute feasibility | 5 | whole pipeline < 15 min on 2 cores |
| Data accessibility | 5 | public GitHub data with hashes recorded |
| Time to first falsifiable result | 5 | obtained within this run |
| Path to minimum publishable unit | 3 | a short note (or a contribution acknowledged by S1's authors); the unit is small |
| Prior-art saturation / competition (5 = low) | 2 | single expert group actively extending exactly this table, with the same pipeline |
| Venue fit | 3 | short note: Int. J. Game Theory, Optimization Letters, Economic Theory Bulletin, or arXiv note |
| Reproducibility | 5 | `verify_upper_bound.sh` + `verify_game.py` from a clean checkout |
| Human-expert dependency (5 = low) | 3 | the reduction is a paragraph, but an expert should confirm the use of Thm 3 and data completeness |

Lead class (brief §5.1): blocked by tedium / computation stopped early. Gates for track P: comparative advantage 4 >= 3,
verification 4 >= 3: pass. EV per run: P(correct and novel) moderate-high (~0.6: correctness looks solid; novelty
threatened mainly by the S1 group posting first) × value (significance 4, one small unit) × P(terminal) high (little
work left) / ~2-3 remaining runs: high EV per run, short horizon.

## 5. Decision
Gates: safety pass, data ethics n/a, IP n/a, licenses: Firsching data public on GitHub (licence not checked; we only
read and hash it, not redistribute).
High-ceiling test: significance 4 but tiny remaining scope; not a high-ceiling candidate (larger sizes need
unavailable classifications).

**GO** (signal, §9.6): red team F03 next run, statement-fidelity check, then owner decision on priority (contact S1
authors or a short note). Kill criteria: K1-K3 in STATUS.md.
