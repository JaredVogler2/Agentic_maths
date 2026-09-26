# take2 research dashboard (Prompt2 §27)

**Last updated:** 2026-09-26, about 11:45 UTC, by the take2 orchestrator. This is a preliminary version: wave B
(candidate pool, adversarial openness checks, judge panel) has not run yet, so the ACTIVE set may still grow.
Naming: `T2-Rxx` = take2 work on repository problem `Pxx`; `T2-Nxx` = new take2 problem (see `../README.md`).

## Active targets

### T2-R05 — IRDCS with large minimum modulus (repository P05; MathOverflow 462981 Q2)
| field | value |
|---|---|
| current best-known result (literature) | Myerson–Poon–Simpson 2009: IRDCS exist for every n >= 17 (doubling, uses modulus 2); least modulus >= 3 only at special lengths (27·3^k, 129); Emanuel 2011 Ch. 5: least length for each minimum modulus M. Q2 open on MathOverflow (checked 2026-09-26) |
| our strongest result | **S11: an IRDCS of length n with every modulus >= 4 exists iff n >= 17**. Implies Q2 (minimum modulus >= 3 for every n >= 17) |
| claim status | `PROOF_DRAFT`, conditional on the finite hypothesis (H4): 351 (H) files + 106 P files + 8 `cert_m4` files. The hostile referee (2026-09-26) found no error in the Main Theorem chain and only minor issues in S11: `READY_FOR_EXPERT_REVIEW` |
| novelty status | Main Theorem and S11: `NOVELTY_REQUIRES_EXPERT_REVIEW` (no prior statement found in MPS 2007/2009, Emanuel 2011/2012, MathOverflow). Divisible-by-3 companion: partial prior art (n = 99, 129 known) |
| verification status | 4 repository checkers + the take2 audit checker + the orchestrator's independent verifier and exhaustive enumeration (n <= 24) + the referee's own recursions from (H) alone (every n <= 5000, and CRT-exact at n = 10^9 and 10^18) |
| publication potential | high for a short paper answering a posed question (Tier A for MO Q2) |
| current bottleneck | human-gated: expert review (G. Myerson), authorship and AI disclosure, DOI archive |
| next experiment / proof | LaTeX manuscript and (H4) manifest (agent running, workflow `wf_7d04e5d7-c53`); optional Lean formalisation |

### T2-N01 — odd IRDCS and IRDCS with every modulus divisible by k, for large lengths (new)
| field | value |
|---|---|
| current best-known result | odd IRDCS exist for 83..101 (Emanuel 2012); every modulus divisible by 4: one example, n = 344 (MathOverflow, Aug 2026, found by OpenAI Codex); divisible by 3: n = 129 (MPS), n = 99 (Emanuel), all n >= 109 (T2-R05 companion, `PROOF_DRAFT`) |
| our strongest result | an IRDCS of length **320** with every modulus divisible by 4 (`certs/div4/n0320.json`), smaller than the only published example |
| claim status | `VERIFIED_FINITE_RESULT` (two checkers) |
| novelty status | `POTENTIALLY_NOVEL` (MathOverflow invites smaller examples; minimality not claimed) |
| verification status | take2 checker + repository verifier `p05_verify.py` |
| publication potential | medium: several of Emanuel's explicit open questions (E1: an odd IRDCS with a modulus < 9? E3: lengths > 101; E4: heft < 1) are one-certificate questions; an all-large-n construction would be Tier B |
| current bottleneck | SAT run times are heavy-tailed; no closed lane-lifting family system for odd moduli yet |
| next experiment | resume (workflow `wf_7d04e5d7-c53`): odd IRDCS for lengths > 101, E1 and E4 searches, divisible-by-4 below 320, lane-system theory |

## Existing repository problems (audit outcomes)
| take2 ID | queue | one line |
|---|---|---|
| T2-R01 (P01 BPSW) | audit running | expected PARKED (repository triage: infeasible) |
| T2-R02 (P02 septuple) | audit running | stopped by the user; audit preserves publishable partial results |
| T2-R03 (P03 Earth–Moon) | PARKED | SG-B not achieved; two leaves open; scoop risk high; got-p03 Lemma 1 overclaimed (corrected in take2) |
| T2-R04 (P04 three hits) | PARKED | theorems B/B6/C and the finite range could be Part II of the T2-R05 paper (human decision) |
| T2-R06 (P06 Gog–Magog) | OWNED_BY_OTHER_SESSION | active on branch `claude/optimistic-babbage-asvdof`; take2 does not interfere |
| T2-R07…R12 (engines) | audit running | take2's scouting does their job |

## New discoveries (this session)
* **S11** (T2-R05): every modulus >= 4 for every n >= 17, iff n >= 17. `PROOF_DRAFT`, `NOVELTY_REQUIRES_EXPERT_REVIEW`.
* **div-4 at n = 320** (T2-N01): `VERIFIED_FINITE_RESULT`, `POTENTIALLY_NOVEL`.

## Results strengthened
* T2-R05 Main Theorem: independently re-verified (orchestrator verifier, referee's own recursions from (H) alone);
  the referee found no error.
* Emanuel's odd IRDCS for 83..101: re-verified from his printed data (T2-N01, prior art).

## Results falsified or corrected
* `got-p03` Lemma 1 ("J − T is 8-critical") is overclaimed. Only vertex-criticality follows; the degree-sum bound
  survives (T2-R03 audit I-1).
* Repository P04 "new totals for n = 31..36" equal OEIS A123298 (prior art). Theorem A of repository P04 is a
  corollary of Emanuel 2011 (T2-R04 audit I1, I2).
* The leaf-16 alpha(F+) = 2 refutation of repository P03 is not reproducible from the repository (T2-R03 audit I-5).

## Problems parked
T2-R03, T2-R04 (see above).

## New problems promoted
T2-N01 (ACTIVE). Scouting candidates T2-N02 onwards are assigned by wave B.

## Publication queue
See `PUBLICATION_LEDGER.md`.
