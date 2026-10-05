# PS-L077 status

Track(s): P, O · Ladder level: 5 · Label: `VERIFIED_FINITE_RESULT` · Status: active · Role: secondary · Lead class
(brief §5.1): class 4 (published conjecture, exact small-case check), plus class 2 (scale)
Responsible human: Jared Vogler · Conception record: n/a (track P) · provenance: AI-core computation, directed by the
program's lead record

**Frozen statement (quote the source's wording):** "Conjecture 2.6 [4]: Let G be a fullerene graph with v vertices.
Then C(G) ≥ (v−20)/10 and equality holds if and only if G contains a non-trivial cyclic 5-edge-cut." (Graver &
Hartung, MATCH 87 (2022) 629–644, p. 641, quoting Carr, Wang & Ye, Discrete Optim. 13 (2014) 49–54; the original was
not read because it is paywalled.)

**Why an agent can win here (§5):** exhaustive enumeration (buckygen) plus exact, cheaply certified Clar numbers (a
witness and an exhaustive resonant-set refutation). Two literatures (structural proofs and chemists' exhaustive
tables) never cross-checked each other.

**Strongest prior art (with inspection level):**
* Fowler et al., ADAM 9 (2026) #P1.02 (FULL): exhaustive Clar ranges for n ≤ 84; their minima already contradict the
  conjecture, but the paper does not mention it.
* Witek–Podeszwa 2024 (FULL): histograms for n = 52..70, equal to ours.
* Graver–Hartung 2022 (FULL): conjecture called open; proved for long nanotubes.
* Ahmadi et al. 2016 (FULL): wrong minima for n ≤ 70; only samples for n ≥ 72.

**Attack strategies:**
* A1 CP-SAT exact, all isomers v ≤ 70: done.
* A2 C DFS + incremental blossom, capped sweep v ≤ 112: done; witness-checked range in "Evidence".
* B brute force from the definition (networkx), v ≤ 56: done.
* A3 spiral labels: done.
* Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):**
* K1: the original CWY wording restricts v (or uses a floor) so that none of the 8 graphs is a counterexample, **and**
  the swept range is already published. Then `PRIOR_ART_COLLISION`, close.
* K2: an earlier source already states that the conjecture fails. Then relabel as a literature identification or
  rediscovery, archive the certificates, and close.
* K3: an independent re-check rejects any certificate. Then `FALSIFIED` for that claim.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** n/a (finishing task).

**High-value signal (brief §9.6):** 2026-10-03, F01. Certified fullerenes fail a published conjecture (Carr–Wang–Ye
Conjecture 2.6). This is tempered: the minimum Clar values were already printed by Fowler et al. 2026 without the
connection. Next milestone: statement-fidelity check against the original CWY paper (owner obtains the PDF), then a
blind replication of the 8 certificates.

**Evidence so far:**
* F01: 8 counterexamples, verified by 3 solvers (`verification/verify_violators.out`, `describe_violators.out`).
* F02: equality clause fails at v = 40..100 (`verification/describe_equality.out`, `verify_equality_le80.out`).
* F03: bound holds for 82 ≤ v ≤ 112 (4 761 296 isomers). Every one of the 4 892 495 graphs with 20 ≤ v ≤ 112 has a
  witness checked by the independent checker (`work/A2_cengine/wcheck/`, 46 logs), and 650 low-Clar exact values are
  confirmed by CP-SAT.
* Self-contained certificates for the 8 counterexamples: `work/results/counterexample_certificates.json` (rotation
  system, spiral, Clar cover).
* F04: Witek–Kang 44:38 correction (`verification/scan_witek_kang.out`).
* Controls (`verification/controls.out`, 36 checks); cross-checks (`verification/crosscheck_small_56.out`,
  `work/A2_cengine/crosscheck_vs_cpsat.out`, `work/A1_cpsat/confirm_low_cases.out`).

**2026-10-05 publication reframing:** the strongest defensible unit is now a **correction/literature-identification note**, not a claim of new Clar minima. The decisive F01 counterexamples were already blind-replicated; the numerical contradiction is latent in published tables, while later literature still quotes/treats the CWY lower bound as conjectural. See `HARVEST.md`, `manuscript/CORRECTION_NOTE_DRAFT.md`, and `literature/CWY_STATEMENT_RECHECK_2026-10-05.md`.

**Next gate:**
1. Directly inspect the original CWY 2014 article body for any omitted qualifier; later exact quotations strongly support the unrestricted reading, but this strict gate remains.
2. Independent fullerene-specialist review of statement fidelity and at least the decisive C80 certificate.
3. Final priority/citation check for any source that explicitly noticed the contradiction.
4. Include F02/F03 only if their broader computations receive the replication appropriate to the claims used. Extending the sweep beyond 112 is optional and should not delay the core correction note.

**Human-only items:**
* Open the Carr–Wang–Ye 2014 full article and confirm the conjecture verbatim.
* Independent specialist review / certificate check.
* Decide whether to contact the original/later authors and whether to submit the correction note.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness check: conjecture stated open in GH 2022 (FULL); no refutation found in searches, citation lists, or the Fowler et al. / Witek papers |
| 2026-10-03 | 1 → 2 | baseline reproduced: Witek–Podeszwa 2024 Table 1 histograms (n = 52..70) and Fowler et al. Table 1 minima (n ≤ 84) recomputed exactly |
| 2026-10-03 | 2 → 3 | signal: 8 certified counterexamples (F01), with three solvers and an independent verifier with controls |
| 2026-10-03 | 3 → 5 | red team + blind replication (red_team/RED_TEAM_2026-10-03.md): all 8 F01 graphs rebuilt from spirals with independent code, Clar numbers recomputed by Edmonds enumeration and SAT (CaDiCaL), 24 mutated covers rejected, C60/C70 controls; spirals canonical; isomer counts match OEIS A007894 for v=20..112. F02, F03 not independently replicated. Statement fidelity PROVISIONAL (original CWY text not obtained). Correlated agent evidence. |

High-value signal: 2026-10-03, F01 (published Carr–Wang–Ye conjecture fails at v = 44..80, incl. C80 Ih; failing minima already in Fowler et al. 2026 Table 1, so novelty class = literature identification + certified verification), next milestone: statement fidelity against the original 2014 text (owner, ~5 min), then F02/F03 replication and a short-note draft.
