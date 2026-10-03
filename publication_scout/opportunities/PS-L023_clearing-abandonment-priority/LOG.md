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
