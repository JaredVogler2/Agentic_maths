# P05 status

**Last updated:** 2026-09-26 (expert-review freeze). Earlier: owner session on branch `claude/optimistic-euler-em45dv`
(2026-09-23/24); prior-art labels updated 2026-09-25 after `research/PRIOR_ART_AUDIT_2026-09-25.md`.

**Target (MathOverflow Q2; `research/P04_SOURCE_DOSSIER.md`).** For every n ≥ 17, is there an IRDCS of length n whose
minimum modulus is ≥ 3? An IRDCS of length n is a finite set of congruences x ≡ a_i (mod m_i) with pairwise distinct
moduli m_i ≥ 2, such that every x in [1, n] satisfies exactly one congruence and every congruence is satisfied by at
least two integers of [1, n].

**Status: `EXPERT_REVIEW_READY`** (2026-09-27). Every autonomous gate in `research/P05_AUTONOMOUS_HANDOFF_CHECKLIST.md`
is closed. The frozen theorem-artifact commit is `a2b0b34`: publication gate run 36286192721 and Lean run 36286198824
are green on it (packet §6–§7). The earlier freeze at `becc2e9` is superseded. The tag `p05-expert-review-v1` needs
the repository owner, because the session's git proxy refuses tag pushes (command in packet §7).
The next step is independent human expert review (packet: `research/P05_EXPERT_REVIEW_PACKET.md`). The Main Theorem is
a computer-assisted theorem — proposed new result pending independent human expert review and bibliographic
confirmation. It is **not** `SOLVED`, not peer reviewed and not published, and no priority is
claimed.

| item | label |
|---|---|
| **Main Theorem:** for every n ≥ 17 there is an IRDCS of length n with minimum modulus ≥ 3 (`research/P05_PAPER_DRAFT.md` §8, `research/P05_PROOF.md` §8) | computer-assisted theorem; proof complete given (H); pending independent human review |
| **(H):** exactly 351 certificate files: N3 for 41 ≤ a ≤ 81, M3 for 109 ≤ n ≤ 326, P for 17 ≤ n ≤ 108 (`results/P05/verification/H351_manifest.sha256`; aggregate SHA-256 `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`) | `VERIFIED_FINITE_RESULT`; checked by the one-command clean-runner gate `bash scripts/p05/verify_publication.sh` |
| **Secondary (not a headline dependency):** an IRDCS with every modulus divisible by 3 exists for 98 ≤ n ≤ 107 and for every n ≥ 109 (`research/P05_M3_THEOREM.md`; 269 certificate files, manifest `a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664`) | same proof plus 10 certificates (also checked by the gate, separately); `PARTIAL_PRIOR_ART` (existence at n = 99 and n = 129 was known) |
| **Candidate characterisation (optional):** for n ≥ 1, such an all-divisible-by-3 IRDCS exists exactly when n ≥ 98 and n ≠ 108 | candidate only; the non-existence side (n ≤ 97 and n = 108) is a `DRAT_CERTIFIED_FINITE_RESULT` (2026-09-27, CaDiCaL + drat-trim, all 96 instances; n = 108 also Kissat; encoding trusted, see `research/P05_DRAT_CERTIFICATION_2026-09-27.md`) |
| **Lean 4 formal proof** of the Main Theorem, including a kernel check of all 351 certificates (`lean/P05/`, `research/P05_LEAN_FORMALISATION_2026-09-26.md`; CI `.github/workflows/p05-lean.yml`) | machine-checked; standard axioms only; the ~15 lines of definitions still need human reading |
| **Strengthening found 2026-09-27 (post-freeze; not in the frozen package):** for every n ≥ 17 there is an IRDCS with minimum modulus ≥ **4**. For n ≥ 195, n ≠ 216, it lifts M3 and N3 onto the two lanes mod 2; 17 ≤ n ≤ 216 have direct CP-SAT certificates (`research/P05_MINMOD4_COROLLARY_2026-09-27.md`, `results/P05/minmod4/`) | computer-assisted; **Lean-verified** (2026-09-27, later run: `lean/P05Q4/`, `P05.mainQ4`, all 200 certificates kernel-checked, standard axioms only); checked for every n ≤ 20000 by two independent checkers; red-teamed, no blocker; needs human review. The reviewer should decide whether the headline becomes ≥ 4 |
| **Opposite direction, found 2026-09-27 (separate from the P05 package):** (A) every IRDCS of [1, n] has minimum modulus ≤ ((2√10 − 4)/9)(n + 1) + 2.16, so the least length L(M) with minimum modulus M is > 3.8717·M − 9.37 (Emanuel's Lemma 5.1 gave 2M + 6); (B) exact L(M) for every 10 ≤ M ≤ 40 (2026-10-02: L(32) = 123 and L(40) = 154 via a parity-strengthened LP certificate, `research/P05_PARITY_CUT_2026-10-02.md`) and for every 41 ≤ M ≤ 70: L = 4M − 4 for 18 ≤ M ≤ 23, 4M − 5 for 24 ≤ M ≤ 32 and 4M − 6 for 33 ≤ M ≤ 40, below the 4M − 3 pattern; every integrality gap found ((17, 64), (32, 122), (40, 153), (64, 246)) is closed by the parity cut; (C) Emanuel's Conjecture 5.1 (an IRDCS of length 4M − 3 with minimum modulus M) checked for 10 ≤ M ≤ 60, including M = 20, which the thesis left open; (D) conjecture: L(M) ~ ((6 + 3√10)/4)·M (`research/P05_MINMOD_LOWER_BOUND_2026-09-27.md`, `results/P05/minmod_lower_bound/`) | (A) `PROOF_DRAFT`: analytic for n ≥ 376, exact certificates for n ≤ 375; its rational form (minimum modulus ≤ (31/120)(n + 1) + 13/6, same least-length consequence) is Lean-verified since 2026-10-02 (`lean/P05LB/`, `research/P05_LB_LEAN_FORMALISATION_2026-10-02.md`); (B), (C) `VERIFIED_FINITE_RESULT` (covers checked by the Python and C verifiers, and the `certs/` covers also by the Rust verifier; lower bounds by exact LP duals and exact parity certificates, each re-checked by an independent second implementation); (D) `CONJECTURE`. Needs human review |
| No IRDCS of any kind for 1 ≤ n ≤ 10 and 12 ≤ n ≤ 16 (so none with minimum modulus ≥ 3) | `VERIFIED_FINITE_RESULT` (not used in the Main Theorem) |
| No N3 cover (no modulus divisible by 3) for 11 ≤ a ≤ 33, a = 35, a = 40 | `DRAT_CERTIFIED_FINITE_RESULT` (2026-09-27, `research/P05_DRAT_CERTIFICATION_2026-09-27.md`; not used in the Main Theorem) |
| Novelty (updated 2026-09-26) | Main Theorem: apparently new; specialist bibliographic confirmation required (`research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md`). Secondary statement: `PARTIAL_PRIOR_ART` (MPS 2009 Open Problem (3): length 129; Emanuel 2011 thesis: length 99) |
| Publication status | `EXPERT_REVIEW_READY`; not a public solved claim |

**Which moduli are divisible by 3 (correcting the earlier version of this file).** The earlier text said that every
modulus of the cover is a multiple of 3. That is true only for n ≥ 109, where the proof's cover is an M3 cover. For
17 ≤ n ≤ 108 the proof uses direct P certificates, whose moduli are ≥ 3 but not all divisible by 3. For n ≤ 97 and for
n = 108 no cover with all moduli divisible by 3 exists at all (two solvers, plus a method without SAT solvers for
n ≤ 97). The repository's `src/p05/construct.py` uses the M3 certificates for 98 ≤ n ≤ 107, so its covers are
all-divisible-by-3 exactly for n ∈ [98, 107] ∪ [109, ∞).

**The method.** Lane lifting (a cover of a residue lane mod q lifts to classes of modulus qd) plus a 3-adic separation:
N3 covers (no modulus divisible by 3; modulus 2 allowed) are closed under the doubling {(1, 2)} ∪ 2·C, and M3 covers
(every modulus divisible by 3) are closed under {(3, 3)} ∪ lift_{3,2}(N3) ∪ lift_{3,1}(M3). Moduli from different lanes
cannot collide because their 3-adic valuations differ. Two strong inductions from finite bases give every a ≥ 41 (N3)
and every n ≥ 109 (M3); direct certificates cover 17 ≤ n ≤ 108. The base ranges are sufficient, not minimal: the steps
already work from a = 81 (with the other lane) and n = 325.

## Documents

| file | contents |
|---|---|
| `results/P05/2026-09-24_candidate/` | discovery package: `README.md`, `note.md` (self-contained note), `candidate.json` |
| `research/P05_PROOF.md` | the proof draft (revised 2026-09-24 after the audits and 2026-09-26/27 for the freeze; §13 is the audit trail) |
| `research/P05_M3_THEOREM.md` | standalone write-up of the all-divisible-by-3 statement and its non-existence side (audit A4) |
| `research/P05_AUDIT_LEMMAS.md`, `research/P05_AUDIT_THRESHOLDS.md`, `research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md` | audits A1, A2, A5 |
| `results/P05/reproduction/` | audit A3: clean-clone regeneration of all 351 (H) certificates, no hints |
| `results/P05/verification/` | mass verification of `src/p05` output for every n ≤ 10^5 and at 10^6 … 10^8 |
| `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`, `research/PRIOR_ART_AUDIT_2026-09-25.md` | prior-art audits (the last one read the primary sources in full) |
| `research/P05_PAPER_DRAFT.md` | manuscript draft (revised 2026-09-25 and 2026-09-26/27 for the expert-review freeze) |
| `src/p05/`, `results/P05/base/`, `results/P05/ledger.jsonl` | code, 622 certificate files, append-only search ledger |
| `verifiers/p05_verify.{py,c}`, `verifiers/p05_verify_rs/`, `verifiers/P05_VERIFIERS.md` | three verifiers (the Rust one by a third author, same-LLM caveat) |

## Audits (2026-09-24; all by agents, none a human expert review)

A1 `MINOR_ISSUES`, A2 `MINOR_ISSUES`, A3 `NO_ERROR_FOUND`, A4 `NO_ERROR_FOUND`, A5 `MINOR_ISSUES`. None found a
mathematical error. Their minor findings, and those of the earlier reviewers R2 and R3, were applied as sentence-level
fixes; see `research/P05_PROOF.md` §13.

## Open items

1. **Prior art: done on 2026-09-25** (`research/PRIOR_ART_AUDIT_2026-09-25.md`). The audit read MPS 2009 (preprint),
   MPS 2007, Emanuel's 2011 thesis and the MathOverflow page, and queried Semantic Scholar, OpenCitations and OpenAlex.
   * The Main Theorem appears in none of them, and Q2 is still open on MathOverflow.
   * The divisible-by-3 statement is `PARTIAL_PRIOR_ART`.

   Fresh search 2026-09-26 (`research/P05_PRIOR_ART_SEARCH_2026-09-26.md`): no collision; Q2 still unanswered
   (MathOverflow answer 499017, posted 2025-08-11, last revised 2026-08-17). Remaining human gate: MathSciNet, the
   published MPS text, one unidentified OpenAlex citing work of MPS, and contact with a subject expert before any
   priority claim.
2. **Human expert review** of `research/P05_PROOF.md` (short, elementary) and of the 351-certificate hypothesis.
3. **Non-existence side: done 2026-09-27** (supplementary; `research/P05_DRAT_CERTIFICATION_2026-09-27.md`). The lost
   A4 `a4/run3/` proofs were regenerated on A4's exact CNF (same SHA-256 at n = 108): M3(n) = ∅ for n = 3..97 and
   n = 108 and N3(a) = ∅ for a = 2..33, 35, 40 now have CaDiCaL DRAT proofs checked by drat-trim
   (`DRAT_CERTIFIED_FINITE_RESULT`, CNF encoding trusted; manifest `results/P05/drat/manifest.csv`). This does not
   change the frozen package or the Main Theorem.
