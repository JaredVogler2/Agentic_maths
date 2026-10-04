# F07 Three-state environments never reverse at second order in light traffic (proof draft, computer-assisted)

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For every irreducible 3-state CTMC environment X, every f ≥ 0 (F = f(X)), and every IID service law with finite
second moment, the light-traffic coefficient A_B(c) of Shmalo (arXiv:2609.25084v1, eq. (1.8)) is nonincreasing in
c > 0. Hence (Shmalo Prop. 7.1 / Cor. 7.2) no 3-state environment yields a counterexample to Leskelä's Problem 1 *at
second order*, i.e. for any fixed c1 < c2 the ratio (w_ε(c2) − w_ε(c1))/ε² has a nonpositive limit as ε ↓ 0.
**Not claimed:** anything at fixed positive traffic (a 3-state reversal at moderate traffic is not excluded; F08).
Status: written proof with one computer-assisted step (arb interval branch-and-bound, 439 boxes).

## Proof
0. *Service reduction (F06).* It suffices to treat unit deterministic service, i.e. to show
   D(c) := ∫₀ᶜ(2v − c)K(v)dv ≤ 0 for all c > 0, K(t) = Cov(F(0), F(t)) (Shmalo Prop. 7.3).
1. *Spectrum.* Q has eigenvalues 0, λ₂, λ₃ with Re < 0 (irreducible). K(t), t ≥ 0, is a combination of the modes of
   λ₂, λ₃; K(0) = Var f > 0 (f constant is trivial).
2. *Real distinct eigenvalues.* Time-scale so K(t) = α₁e^{−t} + α₂e^{−γt}, α₁ > 0 WLOG. If α₂ ≥ 0, K is nonincreasing,
   D ≤ 0 by the pairing D(c) = ∫₀^{c/2}(2v − c)(K(v) − K(c − v))dv. If α₂ = −α < 0: Bochner positivity of
   α₁/(1+ω²) − αγ/(γ²+ω²) gives α₁ ≥ αγ (ω → ∞) and α₁γ ≥ α (ω = 0). γ > 1: K′ ≤ −αγ(e^{−t} − e^{−γt}) ≤ 0. γ < 1:
   with L(y) = 2 − y − (2+y)e^{−y} ≤ 0, ∫₀ᶜ(2v − c)e^{−xv}dv = L(xc)/x², so D(c) = α₁L(c) − αL(γc)/γ²
   ≤ α₁c[L(c)/c − L(γc)/(γc)] ≤ 0 since (L(y)/y)′ = (e^{−y}(y² + 2y + 2) − 2)/y² ≤ 0.
3. *Repeated eigenvalue.* For fixed c, D(c) is continuous in (Q, f); generators with distinct eigenvalues are dense.
4. *Complex pair −a ± ib (b > 0).* Sector bound, elementary for n = 3: with exit rates q_i and M the sum of the 2×2
   principal minors, the nonzero eigenvalues solve μ² + (Σq_i)μ + M = 0, so a = Σq_i/2, b² = M − a², and
   M = Σ_{i<j}(q_iq_j − q_ij q_ji) ≤ Σ_{i<j}q_iq_j ≤ (Σq_i)²/3 = (4/3)a², i.e. b ≤ a/√3. Scale b = 1, d = a ≥ √3,
   α = 1: K(t) = e^{−dt}(cos t + T sin t), and Bochner positivity is exactly |T| ≤ d (the spectral-density numerator is
   2(d − T)ω² + 2(d² + 1)(d + T), sympy). D is linear in T, so T = ±d suffice. With x = dc, s = 1/d ∈ (0, 1/√3]:
   D(c) = d⁻²G_±(x, s), G explicit (no singularity at s = 0; see script).
   Region x ≤ 9/5: K is nonincreasing on [0, c] (T = d: K′ = −(1 + d²)e^{−dt}sin t; T = −d: K′ ≤ 0 on
   [0, 2arctan(1/d)] and 2d·arctan(1/d) ≥ 2√3·π/6 = 1.8138 > 9/5), so the pairing identity gives D ≤ 0.
   Region 9/5 ≤ x ≤ 20: arb branch-and-bound certifies G_± < 0 on 162 + 277 boxes (largest upper bound −0.0021).
   Region x ≥ 20: e^{−x}-free parts are G₋⁰ = −2/(1 + s²) ≤ −3/2 and G₊⁰ ≤ −24; all e^{−x} parts are bounded by
   e^{−x}(2x² + 4x + 12) ≤ 1.84e-6 for x ≥ 20 (decreasing there). ∎

## Evidence
`work/A4_three_state_second_order/complex_case_interval_proof.py` → `.out`; `formula_crosscheck.py` → `.out`
(closed form vs adaptive quadrature of the definition, 300 random (d, c, ±d), max relative difference 1.1e-14);
`complex_mode.py` → `.out` (Bochner range by sympy; dense float scan max D = 7.6e-17; 200 000 random 3×3 generators:
max b/a = 0.5710 < 1/√3).

## Verification
Single agent; the closed form is cross-checked against quadrature; the branch-and-bound is rigorous given correct
code. Needs: an independent re-derivation (red team), and a check of the region-C constant bookkeeping.

## Novelty
Not in S1 (Cor. 7.4 covers reversible chains; a 3-state chain with a complex pair is non-reversible) or S2. CCP 1991
and Bäuerle–Rolski 1998 cover special 3-state chains at all traffic. Light-traffic literature (Daley–Rolski,
Błaszczyszyn) not searched for this statement. Novelty class if it survives: new (small) result, light traffic only;
"apparently new; specialist bibliographic confirmation required".

## Caveats and open questions
(1) Second order only. (2) Combined with F04/F05: the minimal number of states for a second-order counterexample lies
in [4, 24]; the minimal number for an all-traffic counterexample lies in [3, 24] (n = 3 at moderate traffic open).
(3) 4-state chains have a sector ratio up to tan(π/4)=1 and more modes; the same method needs a multi-mode Bochner
analysis.

## Red team
**Red-team re-certified (RT01, same model family).** `verification/rt01_three_state_check.py/.out` used a different
interval formulation.
- **Formulation:** a complex closed form evaluated in acb on 25,461 boxes for 9/5 ≤ x ≤ 20 and both signs of T, plus
  a Taylor bound |G(x, s) − G(x, 0)| ≤ 2s²x that RT01 derived for s ≤ 1/200.
- **Interval result:** largest upper bounds −2.8e-4 (T = +d) and −1e-5 (T = −d).
- **Hand checks:** RT01 re-checked the real-spectrum Bochner argument, the pairing identity, the sector bound
  b ≤ a/√3, the region-A constants and the region-C bookkeeping.
- **Adversarial search:** 558 random 3-state chains plus 8 Nelder–Mead restarts found no reversal (maximum
  normalised D = −1.15e-3).

No error was found. The label stays `PROOF_DRAFT`. It is not INDEPENDENTLY_VERIFIED_CANDIDATE, because the red team is
the same model family. A human or different-family check is still needed.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private. Reproduce: `python3 work/A4_three_state_second_order/complex_case_interval_proof.py` (< 1 s).

## Promotion
Not promoted (candidate component of a short note together with F04 and a 4-state analogue).
