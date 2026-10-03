# F04 Conjecture 1(i) (necessity of (C)) holds: proof draft via an explicit bound on Δ(1, n)

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For the Chen–Gayon–Lemaire clearing system with heterogeneous exponential service (any µi, γi, wi > 0): if SP1 is
optimal for every initial state then w1µ1 ≥ w2µ2 and w1γ1/(µ2+γ1) ≥ w2γ2/(µ1+γ2). This is Conjecture 1(i) of S1.
Quantitatively, for every n ≥ 1,

  Δ(1, n) ≤ B(n) = w1 + W1(0,n) − R(0,n) = w1 − w2 L(n),   L(n) = Σ_{j=0}^{n−1} (a/(a+j)) Π_{i=j+1}^{n} i/(i+α),

with a = µ2/γ2 and α = µ1/γ2, and L(n) → µ2/µ1. So B(n) → (w1µ1 − w2µ2)/µ1. When C1 fails, (1, n*) with
n* = min{n : B(n) < 0} is an explicit initial state from which SP1 is strictly suboptimal. Status: proved on paper
(PROOF.md), not yet red-teamed or expert-reviewed. The Riemann-sum limit (Lemma E) is a sketch whose constants
still have to be written out.

## Evidence
`PROOF.md` (Lemmas 0, A–E). `work/A2_necessity_bound/necessity_bound.py` computes B(n) exactly. Output is in
`necessity_bound_output.txt`.

## Verification
* Δ(1,n) ≤ B(n) checked in exact rationals against the full DP at 591 states (6 parameter vectors, including
  homogeneous, γ-common, w-common and general cases).
* Identity B(n) = w1 − w2 L(n) checked exactly at 18 (parameter, n) pairs.
* Convergence of B(n) to (w1µ1 − w2µ2)/µ1 seen numerically up to n = 3000 (e.g. −0.09867 at n = 3000 against the
  limit −0.1). Convergence is not monotone in general.
* The two homogeneous grid points of F01 with no violation inside the 30×30 box get certified witnesses: (1, 37)
  for both (DP: Δ(1,37) = −5.67e−3 and −3.51e−3). The independent verifier confirms SP1 is strictly suboptimal there
  (one-step deviation D(1,37) = −5.19e−3 and −3.40e−3), and also at the bound's witnesses (1,314) (γ-common) and
  (1,104) (w-common) (`verification/f04_witness_certificates.json`, 4 certificates, 0 failures).
* Not yet done: a separate red-team session on the proof; a written-out Gamma-ratio constant in Lemma E.

## Novelty
Novelty class: new result (candidate), pending expert review and a fuller literature audit. Conjecture 1(i) is stated
as open in S1 (2022/23). S2 (ROADEF 2021) reports a necessity proof only "when allowing preemption". No citing work
(S5–S9) addresses it. The argument avoids the paper's Lemma 1 (R(n,1) = R(n,2)), which fails for heterogeneous
service. Gap: Jacobson et al. (2012) and Jacobson's 2010 thesis were not read (S15); they could contain the
single-type formula (Lemma A), which is elementary, but are unlikely to contain this conjecture's resolution because
the conjecture postdates them.

## Caveats and open questions
* (i) is the easier half. Part (ii), sufficiency under a common parameter, remains open (F02, F03 give finite
  evidence only).
* The bound B(n) is one-sided. On the C1 boundary it gives no information (limit 0).

## Provenance
Agent session 2026-10-03 (PS-L023 research agent). Reproduce: `cd work/A2_necessity_bound && python3
necessity_bound.py` (~6 s). Disclosure status: private.

## Promotion
Not promoted yet. If it survives red-team and expert review, a short note "necessity in the Chen–Gayon–Lemaire
conjecture" could be a minimum publishable unit, more likely combined with F02/F03 or with a proof of (ii) on the
strips min(n1, n2) ≤ 1.

## Red team 2026-10-03 (separate session; verdict SURVIVES; label not changed by the red team)
A hostile red team with its own exact DP (three transition-law methods, no shared code) found no error in
Lemmas 0 and A–D, and found the same model as the source (reward at start, rates m_i γ_i, no uniformisation needed).
Δ(1,n) ≤ w1 − w2 L(n) held exactly at 60,000 states: 300 random rational sets (including µ1 < µ2, w1 < w2, γ1 = γ2,
and C1 failing by 0.1–30%), n ≤ 200. All 189 witnesses (1,n*) were confirmed. No hidden assumption (µ1 ≥ µ2 or
w1 ≥ w2 not used), and uniformity in n is not needed. Lemma E was correct but only sketched. The red team gives an
elementary replacement, Lemma E′: an error recursion D_n = (n/(n+α))D_{n−1} + a(1−a)/((n+α)(a+n−1)) with the
explicit bound |L(n) − µ2/µ1| ≤ (a/α)((1+α)/(n+1+α))^α + a|1−a| Σ_{k≤n} ((k+1+α)/(n+1+α))^α/((k+α)(a+k−1)) → 0.
The exact identity was checked 1,200 times. It should be copied into PROOF.md. The red team and the research agent
are probably from the same model family, so their agreement is correlated evidence. Human expert review is still
required. Report: `red_team/REDTEAM_F04_F07_2026-10-03.md`.
