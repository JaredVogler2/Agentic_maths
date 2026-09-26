# take2 research dashboard (Prompt2 §27)

**Last updated:** 2026-09-26, about 12:40 UTC, by the take2 orchestrator. This is a preliminary version: wave B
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
| next experiment / proof | done 12:30 UTC: (H4) pinned (`MANIFEST_H4.md`, SHA-256 `b714ca56…96eb`), header-fixed certificate copies (`certs_m4_v2/`), first complete LaTeX draft (`paper/main.tex`, not compiled: no TeX here; static checker OK). Next: human decisions (authorship, AI disclosure, expert review, DOI archive, venue); optional Lean formalisation |

### T2-N01 — odd IRDCS and IRDCS with every modulus divisible by k, for large lengths (new)
| field | value |
|---|---|
| current best-known result | odd IRDCS exist for 83..101 (Emanuel 2012); every modulus divisible by 4: one example, n = 344 (MathOverflow, Aug 2026, found by OpenAI Codex); divisible by 3: n = 129 (MPS), n = 99 (Emanuel), all n >= 109 (T2-R05 companion, `PROOF_DRAFT`) |
| our strongest results | (1) **odd IRDCS for the new lengths 102..106**; (2) **every modulus divisible by 4 for every length 314..323 and 325..349** (35 lengths; smallest 314 < 344); (3) Lemma C (`PROOF_DRAFT`): odd IRDCS for all large lengths + a finite base range imply divisible-by-4 IRDCS for all large lengths; (4) Theorem A (`PROOF_DRAFT`, narrow scope): lane-lifting systems with single-class rules and pre-separated families cannot give odd IRDCS at all large lengths; (5) no odd IRDCS of length <= 112 contains modulus 3 (`EXPERIMENTAL_OBSERVATION`: SAT UNSAT without archived DRAT) |
| claim status | (1), (2): `VERIFIED_FINITE_RESULT` (agent checker + repository verifier + orchestrator's independent checker); (3), (4): `PROOF_DRAFT` (the orchestrator re-derived (3); (4) is correct within its stated model); (5): `EXPERIMENTAL_OBSERVATION` |
| novelty status | (1), (2): `POTENTIALLY_NOVEL` (Emanuel: "we do not know what is happening for larger lengths"; MathOverflow invites smaller examples than 344); a fresh prior-art search is still due (OpenAlex/arXiv were rate-limited) |
| verification status | 122 certificate files with SHA-256 manifest (`MANIFEST.tsv`); three independent checkers |
| publication potential | medium: MathOverflow Q3 update (smaller lengths, many lengths); Emanuel's E1/E3/E4 are one-certificate questions; the all-large-n statements would be Tier B but are blocked (Theorem A) |
| current bottleneck | local search stalls at odd length 107 (neighbourhoods with >= 7 fixed classes are UNSAT, <= 6 UNKNOWN); plain SAT at odd lengths 107..200 times out; no non-lift construction idea yet |
| next experiment | DRAT-certify the modulus-3 UNSAT runs (n <= 112); portfolio/centre-out search past odd length 107; close the gap at N = 324 and push below 314; look for a genuinely non-lift ("cross-lane") construction |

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
* **Odd IRDCS at lengths 102..106** (T2-N01): beyond Emanuel's 83..101. `VERIFIED_FINITE_RESULT`, `POTENTIALLY_NOVEL`.
* **Every modulus divisible by 4 at lengths 314..323 and 325..349** (T2-N01): MathOverflow knows only 344. `VERIFIED_FINITE_RESULT`, `POTENTIALLY_NOVEL`.
* **Lemma C** (T2-N01): reduction of "divisible by 4 for all large n" to "odd IRDCS for all large lengths". `PROOF_DRAFT`.
* **Theorem A** (T2-N01): no-go for single-class lane-lifting systems producing odd covers. `PROOF_DRAFT`, narrow.
* Emanuel's question E2 ("middle position covered by 9"), read literally, already fails in his own printed length-83 example (data, T2-N01 §6.5).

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
