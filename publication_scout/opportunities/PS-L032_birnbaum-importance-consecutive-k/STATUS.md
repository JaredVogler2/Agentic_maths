# PS-L032 status

Track(s): P · Ladder level: 7 · Label: `OPENNESS_UNCONFIRMED` · Status: awaiting_human · Role: finish · Lead class
(brief §5.1): finite-certificate counterexample to a published conjecture
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (AI-core; no human contribution yet)

**Frozen statement (quote the source's wording):** Yao (2011), §2.3.2: "i ≻c tk + 1 for i > tk + 1 and t ≥ 2 (2.34)";
"i ≻c j if In(i) > In(j) for p = 1/2"; scope 2 < k < n/2, first half "i ≤ ⌈n/2⌉ … i.e., n ≥ 2i" (ambiguous for odd n;
both readings reported). Full frozen statement: `work/PS-A01_birnbaum_234/README.md` §1.

**Why an agent can win here (§5):** exact integer arithmetic at p = 1/2 and certified tail bounds; prior tests stopped
at n ≤ 10k+1 on a float p-grid.

**Strongest prior art (with inspection level):** Yao 2011 thesis (full text ch. 1–2, 2026-09-27); Chang–Chen–Hwang 2002
(abstract only); Zhu–Yao–Kuo 2012 (snippet/metadata); Kuo–Zhu 2012 book ch. 8 (unread); 68 citers (title/metadata).

**Attack strategies:** A1 exact smallest-n search: done (F04). A2 Binet-error asymptotics proof: done as proof draft
(F01, F02). A3 certified thresholds k ≤ 40: done (F03). A4 other conjectures: finite exact tests, null (F07, F08).

**Kill criteria (pre-registered 2026-09-27 in the source deep dive):** the authors' intended meaning excludes the
counterexamples (qualifier in the 2002 original) or a prior report of the failure exists → `PRIOR_ART_COLLISION` /
reframe.

**High-value signal (brief §9.6):** none beyond the existing package.

**Evidence so far:** `work/PS-A01_birnbaum_234/` (certificates, three verifiers), `red_team/`, `manuscript/paper/`,
`verification/rerun_20261003/` (all cheap verifiers re-run 2026-10-03: pass, outputs identical to the committed ones).

**Next gate:** human read of the three paywalled sources → level 8.

**Human-only items:** read the 2002/2012 sources; referee the proof (Lemma 2, Theorem 1); code-review the tail bound of
Theorem 2; decide the first-half convention; authorship/AI disclosure; venue (`expert_review/VENUE_FIT.md`).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-09-27 | 0 → 10 (as recorded by the earlier program, MASTER_STATUS on the branch) | proof draft, certificates, red team, manuscript draft |
| 2026-10-03 | → 7 (import; recorded honestly) | levels 8 (novelty re-audit: `OPENNESS_UNCONFIRMED`) and 9 (clean-checkout CI) not met; ladder levels are not skipped. Levels 1–7 evidence: lead record, reproduction, red team, three-language verification, mechanism, proofs/certificates |
