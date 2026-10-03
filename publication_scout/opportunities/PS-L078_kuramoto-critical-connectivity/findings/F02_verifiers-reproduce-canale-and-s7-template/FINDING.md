# F02 Definition-level verifiers reproduce Canale's 11/16 family and certify S7's best weighted template

Opportunity: PS-L078 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
(a) Finite graphs. For Canale's k-spinnings S_k(G_p), p = (k, k, k, ⌈k/2⌉−1) (S2, Thm 2), our verifier
`verification/verify_graph.py` certifies rigorously, for k = 4, 10, 34, 68 (n = 32, 80, 272, 544), a true
non-synchronous equilibrium with Hessian positive definite on 1-perp. Exact ratios: k = 34: δ = 185,
δ/(n−1) = 185/271 ≈ 0.68266, (δ+1)/n = 186/272 ≈ 0.68382; k = 68: δ/(n−1) ≈ 0.68508, (δ+1)/n ≈ 0.68566.
Remark: S2 says k = 34 is "the first k such that the strong density µ_k is greater than ... 0.6838"; this holds for
(δ+1)/n (0.683824) but not for S2's own definition δ/(n−1) (0.682657); a normalisation slip in S2, not a
mathematical error.
(b) Templates. `verification/verify_template.py` certifies rigorously (arb, 256 bits):
- Canale's template with d = 0.499: µ = 0.687375, class gap ≥ 4.77e−6; d = 0.5 (µ = 11/16) is degenerate and
  rejected, as is d = 0.501 (unstable). This reproduces "→ 11/16, not attained".
- S7's top weighted point (exact rational masses and densities from its graph_spec.json; phases Newton-refined):
  µ = 1383107521134247498152220474771 / 2·10^30 ≈ 0.691553760567, a true template equilibrium (Kantorovich
  h ≤ 6.7e−52), class Hessian positive definite on 1-perp with Euclidean gap ≥ 1.42e−13, transverse diagonal
  λ_u ≥ 0.2403 for all six classes.
Status: computationally certified (interval arithmetic) at the level stated; (b) is a template-level statement only.

## Evidence
`verification/run_controls.py` → `controls_result.json` (14 cases; 7 positive including two Wiley-Strogatz-Girvan
rings with twisted states, 7 negative: unstable ring, synchronous state, degenerate and unstable Canale parameters,
40 deleted edges, two phase perturbations). `verification/run_template_controls.py` →
`template_controls_result.json` (5 controlled cases, all pass). Inputs: `verification/spec_*.json`; hashes in
`verification/manifest.sha256`. One command: `bash verification/verify_all.sh`.

## Verification
Both verifiers were written from the definitions and share no code with the search (`work/A1_template/`). The
floating-point search model (`work/A1_template/template.py`) independently gives the same values (S7 template:
µ = 0.6915537605671238, class gap ≈ 1.0e−12 in floating point). Only one agent wrote and ran both, so the
agreement is correlated evidence, not independent replication. The finite-graph verifier uses a dense Hessian, so
it cannot check S7's finite graphs (N ≥ 80,002); S7's finite-graph claims stay unverified by us.

## Novelty
Novelty class (§10): stronger or certified verification of known claims (Canale's family: published; S7's
template: unrefereed public claim). Not a new result.

## Caveats and open questions
- The certified template gap for S7 (≥ 1.4e−13) is tiny, as expected: S7 pushes the template to the edge of its
  stability region.
- Template certification gives µ_c ≥ 0.6915537... only together with a blow-up argument for the transverse modes
  (quasi-random blocks, or S7's biregular bound, which needs the partial-block cosines to be small; they are
  |cos| ≤ 0.11 here). We did not write that argument.

## Provenance
Deep-dive agent, run claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `bash verification/verify_all.sh`.
Disclosure: private.

## Promotion
Not promoted.

## Red-team note (2026-10-03, `red_team/REDTEAM_2026-10-03.md`)
- **Survives; label unchanged (`REPRODUCED_BASELINE`).** An independent re-implementation in
  `red_team/replication/` uses different algorithms: an exact integer torque check, a Z_k block-circulant
  diagonalisation with interval Cholesky, an exact rational LDL^T for k <= 10, and a Krawczyk template certificate.
  It certifies (a) k = 4, 10, 34, 68 with the same n, delta and ratios, and (b) Canale d = 0.499 (with d = 0.5 and
  0.501 rejected) and S7's top template (mu identical; Euclidean class gap >= 1.548e-13; lambda_u >= 0.24028). The
  red-team rationalisation of S7's spec equals `verification/spec_s7_top_template.json` exactly. The red-team
  eigenvalues are exactly 2x the "gap" values reported here, because this verifier reports a certified lower bound
  of half of lambda_min. The red team is the same model family as the discovery agent, so the agreement is
  correlated evidence.
- **Correction to the normalisation remark in (a).** Canale defines mu = delta/(|G|-1) but displays delta/(8k) in
  Theorem 2. With odd k allowed (they satisfy Theorem 2; the red team certified k = 11, 17 and 29), the first k
  exceeding 0.6838 is 29 under delta/(n-1), 51 under delta/n and 17 under (delta+1)/n. S2's "k = 34" (and "k = 1250"
  for 0.6874, which needs >=) matches (delta+1)/n only among even k. The sentence above is therefore true of the value
  at k = 34, but incomplete about "the first k". This is a bookkeeping slip in the source; no bound is affected.
