# PS-L034 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: active · Role: exploratory · Lead class
(brief §5.1): computational search for a record / counterexample to a published conjecture
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not created; track P only)

**Frozen statement (quote the source's wording):** Martinovic, preprint MATH-NM-01-2020 (4OR 2022), Def. 2:
"Delta_SSP(E) := z_LP^{SSP,*}(E) - z^{SSP,*}(E) ... are called the (additive integrality) gap of E", patterns
a in Z_+^m with l^T a >= L (not bounded by b). Section 2: "With respect to the SSP, a similar claim (the modified integer
round-down property (MIRDP) Delta_SSP(E) < 2) was introduced in [35 = Zak 2003]. Even nowadays, it is still an open
question whether these inequalities hold or not." Record target: "The best known dual gap is raised from 1.0476 to
1.1795" (Kartak-Ripatti, JOGO 74 (2019), abstract).

**Why an agent can win here (§5):** exact, fast certification of any candidate; search is compute-bound.

**Strongest prior art (with inspection level):** Kartak-Ripatti JOGO 2019 (abstract); Martinovic-Scheithauer Pesquisa
Op. 2019 (snippet: 325/276); Martinovic 2020 preprint (full text). See literature/SOURCES.md.

**Attack strategies:** A1 exhaustive small instances: L <= 16, n <= 8 done, no gap > 1; A2 simulated annealing
(Python, 10 CPU-min): best 11/10; A3 Kartak-Ripatti-style branch-and-bound with dominance cuts in C++: not started;
A4 structured constructions from Pesquisa Op. 2019 (need full text): not started. Explored regions and dead approaches:
`work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** (K1) a source read in full reports a gap >= the best we can reach with
5 CPU-hours of A3 -> PARK; (K2) 5 CPU-hours of A3 stay below 1.15 -> PARK; (K3) MIRDP found proved or disproved in
print -> PRIOR_ART_COLLISION / KILL.

**High-value signal (brief §9.6):** none.

**Evidence so far (files in this folder, checkers, CI runs):** verification/check_certificate.py (3 certificates PASS),
verification/negative_controls.py (24/24 mutants rejected), verification/cross_check_evaluator.py (300 instances,
0 mismatches). No CI.

**Next gate:** see opportunity.json next_gate.

**Human-only items:** library access to JOGO 2019 / Pesquisa Op. 2019 full texts (Pesquisa is open access but blocked
for the agent proxy); specialist bibliographic check.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness audit (F01, literature/SOURCES.md) |
| 2026-10-03 | 1 → 2 | published gaps 43/42 and 20/21 reproduced and certified (F02) |
