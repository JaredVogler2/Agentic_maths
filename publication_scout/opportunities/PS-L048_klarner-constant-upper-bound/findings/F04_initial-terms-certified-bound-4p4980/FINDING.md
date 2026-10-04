# F04 Exact initial terms in Bui's 17-type system: certified lambda <= 4.4980 (conditional on Bui's Lemma 'full')

Opportunity: PS-L048 · Date found: 2026-10-04 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Conditional on Lemma 'full' of Bui (arXiv:2511.00461v2, Sec. 4; proved there by hand, unrefereed) and on the exact
occurrence counts N_T(n), n <= 18 (F03), Klarner's constant satisfies

    lambda <= 2249/500 = 4.4980,

and more precisely A(n) <= G(n) <= v_G * 4.498^n with v_G = 463875146311/5*10^11 (about 0.9278) for all n >= 1.
With N = 14 the same method certifies lambda <= 4.5096 (and 4.5100). This is below the best published bound found,
4.5238 (F01). Status: computationally certified certificate + written proof sketch below (PROOF_DRAFT); not reviewed.

## Argument (proof sketch)
Let Phi_S (S in {C,...,Z}) be the right-hand sides of Bui's GF system (proof of his 4.5238 theorem), i.e.
polynomials with nonnegative coefficients in zeta and the 17 series, every series factor having zero constant term.
Fix N >= 2. Define integer sequences hat S(n) = S(n) (exact count) for n <= N, and for n > N, hat S(n) = the n-th
coefficient of Phi_S(hat), computed in the order C,D,E,Q,S,V,W,X,Y,Z,P,U then G,F,H,T,R (the same-index terms
F=G+P, G=E+Q, H=D+S, T=X+V, R=Y+W are acyclic; all convolution factors have index < n).
1. *Domination.* For n > N, Lemma 'full' gives S(n) <= [Phi_S(S)]_n <= [Phi_S(hat)]_n = hat S(n) by induction and
   monotonicity (nonnegative coefficients). Hence S(n) <= hat S(n) for all n, and A(n) <= G(n) <= hat G(n)
   (the lowest-leftmost cell of a polyomino has a type-G neighbourhood).
2. *Fixed-point form.* With P_S = sum_{n<=N} S(n) zeta^n: hat_S = P_S + [Phi_S(hat)]_{>N}. Since a product's
   coefficients of degree <= N depend only on the factors' coefficients of degree <= N,
   [Phi_S(hat)]_{<=N} = [Phi_S(P)]_{<=N} =: Q_S, a fixed polynomial. So hat_S = P_S - Q_S + Phi_S(hat).
3. *Iteration.* s^(0) = P, s^(k+1) = P + [Phi(s^(k))]_{>N}. The map is monotone coefficientwise, s^(1) >= s^(0), so
   s^(k) increases; every coefficient stabilises after finitely many steps (induction on degree and on the
   same-index order), so s^(k) -> hat coefficientwise.
4. *Evaluation.* Fix rational zeta > 0 and positive rationals v_S with (i) v_S >= P_S(zeta) and
   (ii) v_S >= P_S(zeta) - Q_S(zeta) + Phi_S(v) (Phi_S evaluated at the numbers v). By induction s^(k)(zeta) <= v:
   s^(k+1)(zeta) = P(zeta) - Q(zeta) + Phi(s^(k)(zeta)) <= P(zeta) - Q(zeta) + Phi(v) <= v (step 2 applied to
   s^(k), which agrees with P up to degree N; evaluation of products of convergent nonnegative series). By monotone
   convergence hat_S(zeta) <= v_S < infinity, so hat G(n) <= v_G zeta^{-n} and lambda <= 1/zeta.
   (Q_S - P_S has nonnegative coefficients by (1) at n <= N, so this is a strict strengthening of Bui's own
   certificate condition, which is the case N = 1.)
Certificate: zeta = 500/2249, N = 18, v in `work/A1_initial_terms/cert_N18_B4.4980.json` (denominators <= 10^12).

## Evidence
`work/A1_initial_terms/make_cert.py` (float fixed point at zeta, plus eta*(I-J)^{-1}1 push, rounded up to 1e-12,
checked exactly), `cert_N18_B4.4980.json`, `cert_N14_B4.5100.json`, `cert_N14_B4.5096.json`; counts from
`work/A2_enum/hist18.txt` (sha256 in `verification/manifest.sha256`).

## Verification
* `verification/check_cert.py`: independent exact checker (exact after the RT01 C1 fix, see Red team below); re-transcribes the 17 GF equations as printed in the paper,
  parses them with sympy, recomputes Q_S by symbolic expansion, checks (i), (ii) for all 17 types, re-checks Bui's
  inequalities on the supplied counts for n <= N, A(n) against the OEIS b-file and A(n) <= G(n): 376 conditions,
  0 failures for N = 18 (`check_cert_N18_B4.4980.out`); 300 for N = 14.
* Negative controls (`verification/negative_controls.py`): 11/11 mutated certificates rejected for both N = 14 and
  N = 18 (zeta raised to 1/4.49; a value lowered by 1e-6 for G, F, U, P, Z; a count changed; A(6) off by one; plus,
  added after RT01, two slack-scale controls: zeta raised by a relative 1e-11 and all values lowered by a relative
  1e-10, each rejected by failed conditions, not by a crash).
* Counts: two independent enumerators agree on all 306 counts for n <= 18 (RT01); see F03.
* The step 1-4 argument was re-derived on paper by the red team (RT01) and found correct.
* RT01 independently reproduced the boundary: its own generator certifies 4.4980 and fails at 4.4979 for N = 18;
  its own pure-Fraction checker accepts the discovery N = 18 and N = 14 certificates.
Not checked: Bui's Lemma 'full' beyond n = 20 (it is a hand proof; the appendix case analysis has not been read
line by line by anyone here).

## Novelty
Searched (2026-10-04): arXiv API (Klarner; polyomino AND growth; polyominoes AND "upper bound"; author Bui; author
Barequet), web search for "4.5238" and Klarner upper bound 2026. No bound below 4.5238 found; Bui does not use exact
initial terms (hat sequences start at n = 1). Partial prior art for the technique: exact counts inside a dominating
recurrence were used by Barequet-Rote-Shalah for polyiamonds (2019). Not searched: theses, citation lists, GitHub.
Novelty class (§10): new result (pending expert review; conditional on an unrefereed lemma). Not claimed as new.

## Caveats and open questions
* Dependency on Bui's Lemma 'full' (preprint). F03 checks it only for n <= 18.
* The improvement is incremental (0.026) and the technique is the obvious "computational assistance" Bui
  anticipated; risk that Bui posts the same or better first (competition HIGH).
* Float threshold of the N = 18 system is about 4.49796, so 4.4980 is essentially the limit at N = 18.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04, autonomous run (AI-core). Reproduce: `gcc -O2 -o redel_hist redel_hist.c &&
./redel_hist 18 > hist18.txt` (about 11 min, 1 core) in work/A2_enum; `python3 make_cert.py ../A2_enum/hist18.txt 18
4.4980 cert.json` in work/A1_initial_terms; `python3 check_cert.py <cert> A001168_bfile.txt` in verification/.
Private.

## Promotion
Not promoted. Candidate minimum publishable unit only if pushed further (F05) and after red team.

## Red team
RT01 (`red_team/RT01_20261004.md`, 2026-10-04): SURVIVES_WITH_CORRECTIONS; label stays `PROOF_DRAFT` (not to be upgraded until Bui's
Lemma 'full' appendix gets an independent line-by-line read).
* **C1 (verifier bug, fixed).** `check_cert.py` `ev()` passed exact rationals through `sympy.nsimplify`, which can
  replace a rational by a nearby "simpler" number (RT01: `nsimplify(Rational(5*10**30+7, 3*10**29+11))` -> 50/3), so
  the checker was not guaranteed exact. Fix (integrator, 2026-10-04): `ev()` now substitutes sympy Rationals, expands,
  asserts the result `is_Rational`, and converts `p/q` straight to `Fraction`. Old version kept as
  `verification/check_cert_v1_preC1.py.txt`.
  Before/after:
  - discovery N = 18 (4.4980): before PASS 376/0 -> after PASS 376/0, output byte-identical
    (`check_cert_N18_B4.4980_preC1.out` vs `check_cert_N18_B4.4980.out`);
  - discovery N = 14 (4.5100): before PASS 300/0 -> after PASS 300/0, byte-identical; N = 14 (4.5096): after PASS 300/0;
  - RT01 alternative N = 18 certificate (same bound, different v): before CRASH (an evaluation became the radical
    `5*2**(211/652)*...`, `check_cert_rtN18_alt_preC1.out`) -> after PASS 376/0 (`check_cert_rtN18_alt_postC1.out`);
  - negative controls: before 9/9 -> after 11/11 rejected for N = 14 and N = 18 (two slack-scale controls added).
  So the discovery's PASS was exact (as RT01 found by instrumentation), and the checker is now exact by construction.
* Counts for n <= 18 confirmed by a second, differently rooted enumerator (306/306).
* N = 19, 20 extensions are recorded in F05 and F06.
