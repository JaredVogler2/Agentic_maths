# PS-L071 deep dive (2026-10-03, high-ceiling probe, brief §8.5)

## 1. Frozen statement

**System.** Kuramoto equilibria on the complete graph K4 = lossless 4-bus power flow with all buses PV, unity voltage
magnitudes (Molzahn–Niemerg–Mehta–Hauenstein 2016, eq. (3)):

    P_i = sum_{k != i} b_ik sin(theta_i - theta_k),   i = 1..4,   sum_i P_i = 0,   theta_4 = 0 (mod global phase).

Couplings b_ik = b_ki (6 parameters), injections / natural frequencies P_i (3 free). Equilibria are counted as points
of the torus T^3 (angles mod 2 pi, theta_4 = 0). Algebraic form: x_i = cos theta_i, y_i = sin theta_i, x_i^2 + y_i^2 = 1,
sum_k b_ik (y_i x_k - x_i y_k) = P_i (i = 1..3). Generic complex root count = Baillieul–Byrnes bound C(2n-2, n-1)
= C(6,3) = **20** for n = 4 (not 14; see the correction below).

**Correction to the lead/task wording (important).** The task asked whether "14 = C(6,3)" real equilibria are
possible. C(6,3) = 20. The number 14 is the degree of the elimination polynomial for the *uniform-coupling* (standard)
Kuramoto model with n = 4 (Xin–Kikkawa–Liu 2016, as reported by Coss et al. 2018), and also the max real count in a
restricted susceptance family of Baillieul–Byrnes (as reported by Molzahn et al. 2016). For **arbitrary (signed)
couplings**, 16 real equilibria were published in 2016 (explicit parameters) and 18 were reported numerically in 2020.
So the question "can 14 real equilibria occur for arbitrary couplings" is answered in the prior art (yes, 16 at least).

**Questions actually frozen for this probe.**
* Q-A (signed couplings, the power-flow version; open): is the complex bound 20 attained by real equilibria for K4?
  Equivalently: can all 12 non-trivial solutions at P = 0 (or all 20 at some P) be real? Known: 16 (MNMH 2016,
  explicit), 18 (Lindberg–Zachariah–Boston–Lesieutre 2020, distribution table only, no parameters printed, not
  certified). Conjecture "at most 16" (MNMH 2016) is in tension with the 18 report.
* Q-B (positive couplings = Kuramoto proper, k_ij > 0, arbitrary frequencies): maximum number of real equilibria
  for n = 4. Uniform coupling: max 10 (Xin et al. 2016 conjecture; proved by Harris–Hauenstein–Szanto, Thm 4.1).
  Arbitrary positive coupling: no published maximum found in this probe.

**What counts.** A positive result: exact rational parameters plus an exact certificate that the system has exactly
N distinct real solutions (and 20 complex solutions), N > 16 for Q-A (18 would certify the 2020 numerical report and
contradict the MNMH conjecture; 20 would settle Baillieul–Byrnes Question 5.1 for n = 4 positively), N > 10 for Q-B.
A negative result needs a real-algebraic proof (out of scope for a probe).

## 2. Openness and competition check (30-minute probe check; §12 steps 2, 3, 6, 11; done 2026-10-03)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partial | Baillieul & Byrnes, "Geometric critical point analysis of lossless power system models", IEEE Trans. Circuits Syst. 29 (1982): NOT read; known through Coss et al. 2018 and MNMH 2016 (full text) which quote its Question 5.1 | complex bound C(2n-2,n-1); Question 5.1 asks whether it is attained by real solutions |
| strongest current work (Q-A) | yes | Molzahn, Niemerg, Mehta, Hauenstein, "Investigating the maximum number of real solutions to the power flow equations: analysis of lossless four-bus systems", arXiv:1603.05908 (full text via academicweb.nd.edu/~jhauenst/preprints/mnmh4bus.pdf, pdftotext, read Sec. I-III, 2026-10-03) | explicit signed susceptances with 16 real solutions at P = 0 (Table I: b12 = 1.612, b13 = -4.649, b14 = -5.472, b23 = -7.504, b24 = 10.05, b34 = -13.571); Galois group at P = 0 degenerate, reduction to a sextic; conjecture "at most 16 real solutions" |
| strongest current work (Q-A, later) | yes | Lindberg, Zachariah, Boston, Lesieutre, "The distribution of the number of real solutions to the power flow equations", arXiv:2010.03069v1 (full text, pdftotext, Sec. II, IV-B, Table XII read, 2026-10-03) | lossless, P = 0, susceptances uniform on the unit sphere, >= 1.4 million samples; K4 table: 10 non-trivial real solutions with frequency "4e-6" percent (i.e. 18 total); text: "For n = 4, this bound says we have at most 20 real solutions but so far we have only found examples of at most 18 real solutions. It is open as to whether or not this bound is tight for any case n >= 4." No parameters for the 18 example printed; MNMH 2016 not cited (grep) |
| strongest current work (Kuramoto, uniform) | yes | Coss, Hauenstein, Hong, Molzahn, arXiv:1705.06568v2 (full text, Sec. 1 and 4.1, 2026-10-03); Harris, Hauenstein, Szanto, "Smooth points on semi-algebraic sets", arXiv:2002.04707 (full text grep, Sec. 4, 2026-10-03) | uniform coupling n = 4: max 10 (Theorem 4.1 of Harris et al.); Coss et al.: "It is an open question (first posed in [2, Question 5.1]) whether the upper bound of C(2n-2,n-1) can be achieved for n >= 4." |
| papers citing the strongest work | yes | Semantic Scholar citations API (metadata) for arXiv:1603.05908 (8 citers) and arXiv:1708.09246 (41 citers), 2026-10-03; lead scout checked citers of arXiv:1705.06568 (25) on 2026-10-02 | no title claims 20 real for K4 or a proof of a max; 2026 citer arXiv:2609.23238 (Barnhart, Brysiewicz, Burr, Yahl, "Restricted monodromy containing transpositions", abstract + grep) uses power flow only as an example of monodromy |
| exact equations / distinctive numbers | yes | web searches "four-bus" "16 real solutions" "18 real"/"20 real"; "Kuramoto" "14" n = 4 sharp (snippets, 2026-10-03) | only the papers above |
| equivalent formulations | partial | Chen–Davis–Mehta, "Counting equilibria of the Kuramoto model using birationally invariant intersection index", SIAM J. Appl. Algebra Geom. 2 (2018) 489-507 (full text grep, 2026-10-03): complex counts for trees/cycles; real maximum for complete graphs not addressed. Breiding et al., "Numerical elimination ...", arXiv:2601.04383v3 (Sep 2026; full text grep): Kuramoto case study is n = 3 uniform only. Garijo–Gómez–Arenas arXiv:2604.14772v3 (Jul 2026; first page + grep): phase-locked existence, not counting. | no collision |
| recent preprints (24 months) | partial | searches above; arXiv:2601.04383, 2604.14772, 2609.23238 inspected | nothing on max real count for K4 |
| theses | no | Lindberg PhD thesis (Wisconsin, ~2022) not located | GAP: may contain the 18 example's parameters |
| code / data repositories | no | — | GAP |
| competition (last 24 months) | partial | above; no AI-assisted preprint found on this question | low visible competition |

**Openness labels (2026-10-03).**
* Task question as worded ("14 real for arbitrary couplings"): `PRIOR_ART_COLLISION` (16 is published, MNMH 2016).
* Q-A (20 real for K4, signed couplings): `OPEN_CONFIRMED_AS_OF_20261003` at the level of this 30-minute check
  (Lindberg et al. 2020 state it open; no later resolution found). Certification of 18 appears not to be in print.
* Q-B (positive couplings): `OPENNESS_UNCONFIRMED` (no paper found stating the max; not a stated open question
  in the sources read, except as the n >= 4 case of Question 5.1, which BB posed for lossless systems with signed
  susceptances allowed? — UNVERIFIED_FROM_MEMORY whether BB required positive susceptances).

## 3. Feasibility pilot / probe compute
See section "Probe results" below (filled in after compute).

### Probe results (2026-10-03)
* Verifier: `verification/exact_count.py` (exact: Groebner basis over Q, multiplication matrix, squarefree integer
  charpoly, Sturm count; #real solutions = #real roots for a squarefree separating form). Confirmed on MNMH 2016
  Table I: 16 real of 20 (`verification/mnmh_table1_reproduction.out`), ~2 s per instance.
* Independent check: `verification/krawczyk_angles.py` (interval Krawczyk in angle variables, independent of the
  Groebner basis; plus arb ball isolation of a second charpoly).
* Screener: `work/homotopy.py` (vectorised parameter homotopy, all 20 complex solutions), 12/12 agreement with
  exact counts (`work/test_screen.out`). Search: `work/search.py`; logs in `work/runs/`.
* Results: F02 (certified 18, signed, P = 0), F04 (certified 16, positive couplings), F03 (no 20; null).
* Compute: about 45 CPU-minutes on one core.

## 4. Scores (probe-level)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | 20 is stated open (Lindberg et al. 2020); 18 already reported, so only 20 or a proof is a clear gap. |
| Significance | 3 | Baillieul–Byrnes Question 5.1 for n = 4; small community. |
| Agent comparative advantage | 3 | Found and certified 18 in minutes; 20 did not appear with local search. |
| Verification strength | 5 | Exact certificates in seconds (F02, F04). |
| Compute feasibility | 4 | ~1000 evaluations/s with local tracking on one core. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 5 | Hours. |
| Path to minimum publishable unit | 2 | Certified 18 alone is thin; needs 20 or a P = 0 cap proof. |
| Prior-art saturation risk | 3 | Hauenstein/Mehta/Lindberg community active; thesis not checked. |
| Venue fit | 3 | SIAGA / IEEE letters if 20 or a bound is obtained. |
| Reproducibility | 5 | One-command scripts. |
| Human-expert dependency | 4 | Reviewable from certificates. |

## 5. Decision
Gates: safety PASS, no data ethics, no IP issue. Decision: **PARK** the high-ceiling target (no signal for 20 in the
probe); recommended next probe is the exact P = 0 sextic analysis (A2), which either yields 20 or a proof of an 18
cap at P = 0. F02/F04 kept as certified side results pending novelty audit.
