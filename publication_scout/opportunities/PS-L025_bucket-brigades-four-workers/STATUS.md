# PS-L025 status

Track(s): P · Ladder level: 6 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` (Theorem A, F03; write-up manuscript/THEOREM_A_WRITEUP.md; human reading pending) · Status: active · Role: primary · Lead class
(brief §5.1): explicit open problem in a small community; exact piecewise-affine dynamics (computer-assisted case analysis)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Alghouass, Driouch, Lagmah, Meunier, arXiv:2604.17127v1 (2026),
p. 9, Sec. 3.3: "Describing the asymptotic behavior of bucket brigades for four workers and more (still assuming
constant velocities and instantaneous walk-balks) seem to be a challenging open problem." Model: their Sec. 1.2
(no-station, constant speeds, blocking, instantaneous walk-back). Working target: a Theorem-1.3-type list of all
asymptotic behaviours for n = 4 in an ordering class (first: v1 > v2 > v3 > v4).

**Why an agent can win here (§5):** explicit rational piecewise-affine map; exact enumeration, exact cycle
certification and symbolic face-map computations do the case analysis (lead.md).

**Strongest prior art (with inspection level):** ADLM 2026 (full text): n = 3 fastest-to-slowest classified, FP
unique for all n. BBE99 (full text, author preprint): n = 3 informal regions. BE96 (skimmed): slowest-to-fastest
converges.

**Attack strategies:** A1 exact map + certified cycles: done (F01, F02); A2 linearisation/Jury: done (F04);
A3 glue monotonicity + rotating-face return maps: n = 4 proof draft (F03), n >= 5 numerical only.
Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** (1) KILL on prior art for n >= 4 fastest-to-slowest found in a
citation-index/preprint check; (2) RETIRE_OR_REFRAME if Lemma 2 or the n = 4 face computation has an unrepairable gap
(2 runs); (3) PARK if after 3 more runs neither measure-zero, tie cases nor Lemma E_5 is proved; (4) FALSIFIED by any
exact orbit with v1>v2>v3>v4 that neither reaches the standard cycle nor lands on an exceptional orbit.

**High-value signal (brief §9.6):** none claimed. F03 is a PROOF_DRAFT of a partial answer to a question posed in
print; per §9.6 it needs adversarial review + statement-fidelity check before any escalation.

**Evidence so far (files in this folder, checkers, CI runs):** verification/verify_all.py (V1-V7, 0 failures);
findings F01-F04; work/A1..A3 outputs. No CI.

**Red team (2026-10-03):** red_team/REDTEAM_2026-10-03.md. All exact claims of F01-F04 were replicated with
independent code; no gap was found in the F03 proof; no refutation; no label downgraded. Fidelity qualifiers:
Theorem A proves only the "no other behaviour" half of a Thm-1.3-type statement (existence is not proved) and only
for strict speeds. Ties genuinely differ (F05). Novelty context: the generic outcome is informal folklore
(Bartholdi-Eisenstein 1998 teaching note, S11). Semantic Scholar shows 0 forward citations of S1; OpenAlex still
unchecked. The red-team pass is evidence for level 4, but the ladder was left at 3 for the orchestrator to decide.

**C8 blind reconstruction (2026-10-03, run v7iv3b):** red_team/C8_BLIND_RECONSTRUCTION_2026-10-03.md. A blind agent (did not read the proof) re-derived the map and proved Theorem A from scratch, verdict NO_GAP; exact-rational test of 4048 orbits over 16 speed vectors: 3013 standard cycle, 1003 exact landing on exceptional orbits, 32 near-tie orbits unresolved within 3000 steps (all exactly off their face candidate, consistent with the theorem). A comparison agent found the two proofs agree step by step (NO_GAP), hand-derived the one-zero-gap face map, replaced the from-memory Eneström–Kakeya citation by an elementary proof, and proved all four exceptional orbits always exist (F06). Forward-citation check (literature/FORWARD_CITATIONS_2026-10-03.md): 0 citers of ADLM in Semantic Scholar and OpenAlex; no n >= 4 prior art; K1 not met. All checks are one model family (correlated).

**Next gate:** level 6: one self-contained write-up of Theorem A with F06 ("exactly four"); level 7: statement-fidelity check and a committed CAS/Lean certificate of the face polynomials. Superseded gate: independent re-derivation (red-team agent or human) of Theorem A's proof (F03), plus a citation-index
forward-citation check of arXiv:2604.17127; done when a written red-team report finds no unrepairable gap and no
prior art.

**Human-only items:** expert reading of the proof draft before any external use.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness confirmed: ADLM 2026 p. 9 read in full; arXiv/web search found no follow-up (citation-index check blocked) |
| 2026-10-03 | 1 → 2 | baselines reproduced: ADLM Lemma 2.1 and Thm 1.3 orbit list, BBE99 Region 2 and the 89-value Region-k cycle list (F01) |
| 2026-10-03 | 2 → 3 | new signals: certified n = 4 attracting cycles (F02, VERIFIED_FINITE_RESULT); proof draft of an n = 4 fastest-to-slowest classification (F03) |
| 2026-10-03 | 3 → 4 | survived adversarial attack: earlier red team + comparison agent tried to break the weakest step (face polynomials) with 400 exact speed vectors, 0 mismatches |
| 2026-10-03 | 4 → 5 | independently reproduced: blind C8 reconstruction from the definitions (own map, own proof, own exact-rational code), NO_GAP |
| 2026-10-03 | 5 → 6 | mechanism stated precisely: self-contained write-up (manuscript/THEOREM_A_WRITEUP.md) with every step proved or exactly certified; certificate script verification/theorem_a_certificates.py PASS; hostile referee (red_team/REFEREE_WRITEUP_2026-10-03.md) found no fatal or major issue and listed 10 minor ones, all fixed (uniqueness of blocking motion now proved, fidelity scope stated); new F07 (Theorem A′, ties) not yet refereed |
