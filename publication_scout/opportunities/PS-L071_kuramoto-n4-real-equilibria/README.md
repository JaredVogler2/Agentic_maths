# PS-L071 Maximum number of real equilibria of the K4 Kuramoto / lossless 4-bus PV power-flow system

**Status:** parked · **Track(s):** P · **Ladder level:** 3 · **Label:** `CANDIDATE_COUNTEREXAMPLE` · **Portfolio role:** none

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

## Next gate
Exact study of the P = 0 sextic (MNMH): can it have 6 positive roots? Plus a novelty audit of F02/F04 (Lindberg thesis).
