# PS-L023 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (workflow research agent, scheduled run; no branch, no commit by instruction)
- Did:
  - Created the folder from the templates. Obtained the verbatim conjecture from the authors' HAL deposit
    hal-03824928 (the publisher's page returned 403). Also read the ROADEF 2021 abstract (hal-03331748), the
    Argon–Ziya–Righter 2008 PEIS paper (author PDF; its Conjecture 1 equals the w1 = w2 case) and the Salch 2013
    thesis (targeted). Checked all 5 Semantic Scholar citers of S1 and the 86 citers of AZR 2008 (titles/abstracts),
    plus arXiv API searches. Sources with hashes are in `literature/SOURCES.md`. Blocked: OpenAlex citer list (rate
    limit), Lancaster eprint (503/reset), INFORMS (403). Not read: Jacobson et al. 2012 (closed).
  - Wrote deep_dive §1–§2 (openness `OPEN_CONFIRMED_AS_OF_20261003`) before any computation beyond a ~2-minute pilot.
  - A1: exact DP (gmpy2 rationals; competing-exponentials recursion) plus an independent verifier (a different
    algorithm: SP1 policy evaluation with the paper's service-period transition law, inclusion–exclusion, Python
    `Fraction`). Self-test with negative controls: 7 checks. Cross-check: 120 random points, 1,870 exact
    comparisons, 0 mismatches.
  - Reproduced Table 1 exactly (first violations (1,3), (1,3), (10,1)) and Theorem 1 on 220 homogeneous points (F01).
  - Exact grids: G (γ1 = γ2) 3,090 points, box 80² plus edges to 800, 28,675,200 Δ values, 954 s. W (w1 = w2)
    2,457 points, box 60² plus edges to 300, 11,203,920 Δ values, 659 s. O (observation O1) 2,470 points, same
    domain, 11,263,200 Δ values, 355 s.
  - A2: explicit bound Δ(1,n) ≤ w1 − w2 L(n) with L(n) → µ2/µ1, a proof draft of Conjecture 1(i) (F04). The bound
    was checked exactly at 591 states and the identity B(n) = w1 − w2 L(n) at 18 points.
  - A4: for γ1 = γ2 both edges reduce to explicit sequences (identities checked against the DP at 322 states). The
    edge n2 = 1 is proved by a one-line induction (690 exact checks). Edge n1 = 1 is proved symbolically for n2 ≤ 16
    and all parameters (31 identities, sympy, ~3 min) and screened in float64 for 380 (µ1, µ2) pairs, n ≤ 600 (F07).
  - A3: 4,000 seeded random rational boundary points (float screen, 554 exact re-checks) (F06).
  - 60 grid spot certificates and 4 F04 witness certificates passed the independent verifier (2,328 + 4 states,
    0 failures).
  - Late in the run: the edge-B value has a closed form for general rates, w1 L(n) − w2 [1 − ψ(n−1)]. It is exact at
    372 edge states and reproduces the published Table 1 γ1 > γ2 counterexample at (10,1) (F07, item 4).
- Found:
  - **No counterexample** to Conjecture 1(ii) (γ1 = γ2, w1 = w2) or to observation O1 on any exact grid or random
    point. 51,142,320 exact Δ values in total. Ties Δ = 0 occur only at (1,1) on the C2-tight boundary.
  - **Conjecture 1(i) holds (proof draft, F04).** In every (C)-false grid point SP1 fails somewhere. 13 G points fail
    only outside the domain: 11 got rigorous ball-arithmetic witnesses on the edge n2 = 1 at states (1258,1) to
    (93652,1). The remaining 2 (µ1 = γ/8) have witnesses beyond n = 10^5; their failure follows from F04's proof.
  - (ii) proved on the edge n2 = 1 for γ1 = γ2 (F07, proof draft).
  - Negative/neutral: the summariser's exact witness search was too slow (exact rationals with growing denominators).
    It was killed after ~17 min and replaced by arb ball arithmetic. Q(n) converges like n^(−µ2/γ), so some witnesses
    are astronomically far out.
- Commits / CI: none (the workflow forbids commits). `build_index.py --check` run for validation (see below).
- Next: a separate red-team session on F04 and F07 (write Lemma E with explicit constants; statement-fidelity check
  against S1). Then edge A for all n via a betweenness invariant of the (L, U) recursion. Then try the interior for
  γ1 = γ2. Ask the owner for the OR version of record and Jacobson et al. 2012 (paywalled).

## 2026-10-03 — run claude/jolly-faraday-49ssgh
- Integrated from stranded branch `claude/jolly-faraday-lg4yrx` (merge commit, then squash-merged to main in #143).
- Hostile red team of F04 and F07 (separate agent, own exact DP solver, no shared code): both SURVIVE. Lemma E rewritten
  as Lemma E′ with explicit constants; the n1 = 1 edge symbolic check extended n2 ≤ 16 → 40. One unproved auxiliary limit
  ((b+1)M(n) → b/a) noted with a short argument; no claim depends on it. Report `red_team/REDTEAM_F04_F07_2026-10-03.md`.
  Level 3 → 4.
- Wave 2 (49ssgh): blind Node.js/BigInt replication from the written statement only, 0 disagreements across F01, F02,
  F04 and F07 (`verification/blind_replication_2026-10-03/`). Level 4 → 5. New finding F08 (`PROOF_DRAFT`): edge A for
  all n when γ1 = γ2, via an exact linear first integral of the (L, U) recursion. 17 sympy identities; 122,785 exact
  identity checks and 89,500 inequality checks for n ≤ 500; negative controls. F08 still needs a separate red team.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, red team of F08)
- Hostile red team of F08 (edge A for all n, γ1 = γ2) in a separate session. No project code was imported. The DP
  was written from deep_dive §1 with two transition-law methods, which agree on 980 Δ values.
- Verdict **SURVIVES**. Every lemma was re-derived by hand and by independent sympy (23 identities). The first
  integral holds in a stronger, identically vanishing form. (★) at a = b+1 was proved directly, so the continuity
  argument is not needed.
- Exact: 480 γ1 = γ2 sets with (C) true, 28,800 edge states (n ≤ 60). Δ ≥ 0, the identity and strict betweenness
  hold with 0 failures, and 10,200 boundary sign predictions hold. Large n: 21,000 exact checks up to n = 1500.
  Negative controls behave as predicted: 60/60, 60/60 (the exact first-violation index), 60/60 and 40/40.
- Dependencies noted: F07's edge-A identity (a proof draft) for all n, and F04 for the threshold's ≥ half. Scope:
  weak optimality on {min(n1, n2) ≤ 1}.
- New record F09 (`VERIFIED_FINITE_RESULT`). Report `red_team/REDTEAM_F08_2026-10-03.md`. Correlated
  same-model-family evidence; human review still needed.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, theorist)
- Level-6 deliverable written: `manuscript/COMBINED_THEOREM.md`. It states, with every hypothesis and quantifier
  explicit and a fidelity note for each part:
  - Theorem 1: (i) for all rates, F04;
  - Theorem 2: (ii) for γ1 = γ2 on min(n1, n2) ≤ 1, F07 + F08, including "SP1 optimal on all of {n1 ≤ 1} ⇔ (C)";
  - Proposition 3: finite certification;
  - Theorem 4: the interior reduction, F10.
  Each part carries its evidence label. Every proof is an agent `PROOF_DRAFT`, and none is expert-reviewed.
- Interior attack for γ1 = γ2 (n1, n2 ≥ 2), recorded as new finding **F10** (`VERIFIED_FINITE_RESULT`):
  - Exact reduction: G = w1 L(n1; a, b) − w2 B(n1, n2), with B in closed form (Beta law of the type-1 clearing
    time), so (ii) for γ1 = γ2 ⇔ T = B/L(n1) ≤ max(c0, c1). The limit T → c0 as n2 → ∞ is a sketch.
  - Sufficient Lemma M (T monotone in n2) holds at 555,000 exact + 28,800 arb states.
  - For µ1 > µ2, interchange Lemma D12 (with G = D12 + E[G(K)], a proven identity) holds at 251,100 exact states.
  - Refuted candidates: T monotone in n1; D12 for µ1 < µ2; E1 for µ1 < µ2; the D12 threshold between c0 and c1; a
    parameter-uniform version of F08's Z/κ invariant for n1 ≥ 2. The n2-recurrence is first order with κ of degree
    n1 (checked symbolically for n1 ≤ 3).
- No proof of the interior. Blockers: no derivation of the n2-recurrence for general n1, and no structure for D12.
- Compute: under 6 CPU-minutes in total, one core.
- Correlated same-model-family evidence; F10 is not red-teamed.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, red team F10 + COMBINED_THEOREM)
- Separate hostile red team of F10 (interior reduction for γ1 = γ2) and of `manuscript/COMBINED_THEOREM.md`.
  Verdict: **SURVIVES**, with one wording FLAW and two GAPs.
  - Own exact DP (gmpy2, no project imports): 160 random rational γ1 = γ2 sets, n ≤ 40.
  - Exact at 256,000 states with 0 failures: A = L, the D12 identity, and Δ_opt ≥ 0 under (C).
  - Also exact: the B closed form (16,000 states), the Beta law (19,360 states), the equivalence (640 tests and
    1,075,840 per-state checks), Lemma M (249,600 pairs) and D12 ≥ 0 for a > b (120,000 states).
- FLAW: COMBINED Prop. 3 and Theorem 4(d) say "strictly between" without the (1,1) exception (T(1,1) = c1).
- GAP: for µ1 < µ2, "Lemma M ⇒ (ii)" also needs the §B limit, which is undeclared.
- GAP: §B is still a sketch.
- Fidelity of Theorems 1 and 2 against S1's wording (as frozen in deep_dive §1): SURVIVES. The weak-optimality
  reading is forced.
- Required edits are listed in the report §7. The red team did not edit COMBINED_THEOREM.md.
- New record F11 (`VERIFIED_FINITE_RESULT`). Report: `red_team/REDTEAM_F10_COMBINED_2026-10-03.md`. Under 2
  CPU-minutes on 2 cores. Same-model-family correlated evidence.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, theorist: strip n1 = 2)
- Attacked Conjecture 1(ii) for γ1 = γ2 on the strip n1 = 2, after F11 found that F10's reduction SURVIVES.
  New finding **F12** (`PROOF_DRAFT`). Work is in `work/A6_strip_n1_2_2026-10-03/`; the proof is in
  `PROOF_STRIP2.md`.
- **Structural result (every n1).** Write F10's Beta laws as signed mixtures of Beta(c, 1). Then use
  E g(Bin(m, Beta(c, 1))) = g(m) − L(m; b, c) and a contiguity relation in c. Together these give
  B(n1, n) = R(n) + S(n)·L(n−1; b, a), which is affine in F08's edge-A sequence.
  - F10 §D's fitted n2-recurrence is now derived. For n1 = 2, κ̃ is an explicit quadratic.
  - Exact agreement with SP1 evaluation at 930 states for n1 ≤ 4.
- **Theorem A (µ1 < µ2).** T(2, n) < c0 for all n, so (ii) holds on {n1 ≤ 2}. The induction uses two routes, as in
  F08: the derived recurrence where κ̃ < 0, and the affine relation with F08's bound D ≤ D* where κ̃ ≥ 0. The key
  certificate P0 has 79 nonneg coefficients.
- **Theorem B (µ1 > µ2).** T(2, n) < c1 when a ≥ b+2, or when b < a ≤ b+1 with a ≥ 1, via the recurrence alone.
  These are certified sign facts.
- **Open bands on the strip:** µ2 < µ1 < γ and µ2+γ < µ1 < µ2+2γ. There κ̃ changes sign, and neither route covers
  a short window of n2.
- **Checks.**
  - Symbolic: 26 PASS.
  - Exact: n2 ≤ 500, 114 sets, 57,000 states. 0 violations, 0 recurrence failures, 0 route failures in the proved
    classes, and 49 window states in the open bands, where T ≤ c1 still holds.
  - The red team's independent optimal DP agrees at 3,600 states.
  - Four negative controls behave as expected.
- **Observed for n1 = 3, 4 (µ1 < µ2).** The affine-route certificate is certified for n1 ≤ 4, and full route
  coverage was seen at every tested state. This is a candidate path to (ii) for γ1 = γ2, µ1 < µ2 at all states.
- Compute: about 25 CPU-minutes, at most 2 cores.
- Correlated same-model-family evidence. Not red-teamed.

## 2026-10-03 (run claude/jolly-faraday-8pbn9a, orchestrator)
- Applied F11's required edits 1–4 to manuscript/COMBINED_THEOREM.md; ladder 5 → 6 (combined statement after F08 red team F09) → 7 (headline Theorems 1–2 with red-teamed written proofs and blind replication; Theorem 4 and F12 remain drafts). Role: secondary (IE/OR).
- Next: red team F12; the two open bands; owner: OR version of record + S15 sources.


## 2026-10-05 — research/run-2026-10-05-0149-psl023
- Randomized Phase-1 high-ceiling draw selected PS-L023; seed and complete draw set are recorded in `DAILY_REPORTS/2026-10-05.md`.
- Reconstructed F12's exact n1=2 recurrence and attacked the two remaining sign-change bands rather than extending the finite grid.
- New F13 (`PROOF_DRAFT`): closed two subregions by proving `kappa(n)>0` and favorable forcing for all recurrence steps:
  - `mu2 < mu1 <= gamma/2`;
  - `mu2+gamma < mu1 < mu2+2gamma` with `mu1(mu1-mu2-gamma) >= 2 gamma^2`.
- Symbolic certificates: A* `kappa(1)` 24 nonnegative terms and `N1(k+2)` 192; B* `A1` 11 and `N1(k+2)` 223; all have zero negative coefficients.
- Independent direct exact-rational threshold evaluator (signed Beta-mixture formula, not the affine recurrence) checked 44,000 states, including boundary-adjacent sets, with 0 failures.
- Bounded current-web recheck found the original CGL Operations Research paper and no later direct resolution; specialist citation-graph / unread Jacobson audit remains outstanding.
- No external contact or public disclosure. No ladder move: level 7 retained pending a separate hostile review.
- Repository anomaly discovered: the global index builder cannot currently validate main because 15 recent PS-L106–127 folders lack required opportunity cards and several lack other required files. This is pre-existing and is recorded as an integration blocker rather than papered over.
- Next: hostile red team of F13; attack residual O-A (gamma/2 < mu1 < gamma) and residual O-B (product < 2 gamma^2); then specialist novelty gate.
