# PS-L071 Maximum number of real equilibria of the K4 Kuramoto / lossless 4-bus PV power-flow system

**Status:** active (high-value signal) · **Track(s):** P · **Ladder level:** 7 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE` · **Portfolio role:** secondary

## The question
Equilibria of P_i = sum_k b_ik sin(theta_i - theta_k) on K4 (= lossless 4-bus PV power flow, |V| = 1). The complex
(Baillieul–Byrnes) bound is C(6,3) = **20** (the lead's "14 = C(6,3)" was an arithmetic slip; 14 belongs to the
uniform-coupling elimination polynomial). Open: can all 20 be real (signed couplings)? What is the maximum for
positive couplings (Kuramoto proper)? Verbatim: "For n = 4, this bound says we have at most 20 real solutions but so
far we have only found examples of at most 18 real solutions. It is open as to whether or not this bound is tight for
any case n >= 4." (Lindberg, Zachariah, Boston, Lesieutre, arXiv:2010.03069, Sec. IV-B).

## Why it matters
Baillieul–Byrnes Question 5.1 (1982): are complex root counts of lossless power flow attained by real operating
points? Bounds on operating points matter to power-system stability analysis and to real algebraic geometry.

## Why an agent can win here (§5)
Discovery is a cheap-to-verify search: exact certificate (Groebner + Sturm, interval Krawczyk) in seconds per instance.

## Where things stand
* **2026-10-03 (run 4236np): all 20 equilibria real.** F05: an exactly certified K4 instance with all couplings
  positive and small nonzero natural frequencies has 20 real equilibria out of 20 (Groebner+Sturm, Krawczyk, arb,
  msolve, independent Singular/PARI/msolve red team). F08: integer family b = N^3 + N·(-7,7,-8,7,-7,8), P = (6,9,-27),
  certified 20/20 for N = 18..30 and larger samples (N = 20: b = (7860, 8140, 7840, 8140, 7860, 8160)); mechanism: blow-up
  of the three crossing points of uniform K4's balanced set. Answers the open question in the NNA survey (arXiv:2302.08585)
  and refutes the MNMH ≤ 16 conjecture; the zero-injection version (Lindberg et al.) stays open (F06: exact conic ∩ cubic
  reduction; F07: positive couplings reach 18 at P = 0).
* **2026-10-03 (run tnc5k0): Part C C4–C6.** Standard-library definition-level checker (`verification/minimal_checker.py`,
  spec `verification/SPEC.md`) re-certifies F05 20/20 real and F08 N = 18, 20, 30 (F09); negative controls give their
  recorded 16/18/16/14; tampered certificates rejected. One-command gate `verification/verify_publication.sh` passes
  locally; CI workflow `ps-l071-publication.yml` written (green run on GitHub not yet observed).
* Earlier:
* Question as worded: prior art (F01). 16 real published (MNMH 2016), 18 reported numerically (Lindberg et al. 2020).
* F02: exactly certified 18-real instance at P = 0 (three methods), contradicting the MNMH "at most 16" conjecture.
* F04: positive couplings: certified 16 real (uniform coupling max is 10).
* F03: no 20 (and no positive-coupling 18) in ~40 CPU-min of screening.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | PRIOR_ART_COLLISION | question as worded answered in print; real target is 20 |
| F02 | CANDIDATE_COUNTEREXAMPLE | certified 18 real at P = 0 (signed couplings) |
| F03 | OBSERVED_PATTERN | screening null for 20 |
| F04 | CANDIDATE_CONSTRUCTION | certified 16 real with all couplings positive |
| F05 | INDEPENDENTLY_VERIFIED_CANDIDATE | **certified 20/20 real, all couplings positive** |
| F06 | PROOF_DRAFT | P = 0: exact conic ∩ cubic reduction + Heron admissibility test |
| F07 | INDEPENDENTLY_VERIFIED_CANDIDATE | positive couplings reach 18 at P = 0 |
| F08 | VERIFIED_FINITE_RESULT | integer family with 20/20 real; blow-up mechanism |
| F09 | VERIFIED_FINITE_RESULT | stdlib definition-level checker reproduces F05/F08 exactly; controls behave |

## Next gate
Level 8: owner bibliographic checks (BB 1982 Q5.1 wording; TPWRS 2023 version of Lindberg et al.; MathSciNet). Part C: C4–C6 done locally (CI green on GitHub pending); remaining: F08 red team, rigorous blow-up proof, short note. Priority risk: active competitors.
