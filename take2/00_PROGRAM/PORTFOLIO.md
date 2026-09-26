# take2 portfolio (Prompt2 §5 triage, §23 ranking)

**Date:** 2026-09-26, about 18:05 UTC. **Decided by:** the take2 orchestrator acting as research director.

The planned three-lens judge panel (wave B, workflow `wf_6d431534-361`) was lost to the account usage limit.
Instead, the ranking below combines:
* the orchestrator's pool ranking (`../SCOUTING/CANDIDATE_POOL.md`);
* the six hostile verification reports (`../SCOUTING/verify_T2-N0x.md`), each with a feasibility pilot;
* the repository audits (`../T2-R0x_*/AUDIT.md`).

Where a verifier disagreed with the pool ranking, the verifier's evidence was followed.

Naming: `T2-Rxx` = take2 work on repository problem `Pxx`; `T2-Nxx` = new take2 problem (see `../README.md`).

## Ranked portfolio (qualitative U(P), Prompt2 §2)

| rank | ID | problem | area | queue | U(P) | one-line reason |
|---|---|---|---|---|---|---|
| 1 | T2-R05 | IRDCS with every modulus >= 4 for every n >= 17 (repository P05, MathOverflow Q2) | covering systems | **ACTIVE (publication)** | high | complete answer to a posed question; the hostile referee found no error; LaTeX draft exists; now human-gated |
| 2 | T2-N01 | odd IRDCS, and every modulus divisible by 4, for large lengths | covering systems | **ACTIVE** | medium-high | new certificates (odd lengths 102..106; divisible by 4 at 35 lengths 314..349, below the only known 344); several one-certificate questions of Emanuel remain |
| 3 | T2-N02 | Bulgarian solitaire basin growth (Pham) | partitions / dynamics | **ACTIVE** | medium-high | literal conjecture refuted (colour swap); growth law confirmed for all 68 necklaces with \|P\| <= 8; low competition; note-ready, proof target |
| 4 | T2-N05 | smallest girth-7 snark (44..298) | graph colouring | SCOUTING | medium-low | certifying pipeline built; every cheap route fails; needs one new gadget idea (bounded step) |
| 5 | T2-N06 | A062714 a(10) (supersequences) | combinatorics on words | PARKED + background lottery | low-medium | an 82-word would be a small improvement; quadratic fits predict 83; competitors hold an exact method. A 3 CPU-hour annealing lottery runs in the background (`../SCOUTING/pilots/T2-N06/campaign_2026-09-26/`) |
| 6 | T2-N07 | shortest open cubic equations (Grechuk–Ratcliffe) | Diophantine | PARKED | low | open, but swept by the author and AI-assisted solvers; one side observation (E1 is anomalously solution-free) suggests a hidden obstruction, which is a proof task |
| 7 | T2-N03 | smallest planar hypohamiltonian graph (23..34) | Hamiltonicity | PARKED | low | the structural shortcut came from a misread theorem; brute force needs ~700–2,300 CPU-h |
| 8 | T2-N04 | open (n,r)-arc cells in PG(2,11), PG(2,13) | finite geometry | PARKED | low | generic SAT/CP-SAT far too weak; needs a research-grade structural method |
| 9 | T2-R04 | IRDCS with every class hit >= 3 times (MathOverflow Q1) | covering systems | PARKED (Part II option) | low (research) | theorems B, B6 and C could be Part II of the T2-R05 paper; human decision |
| 10 | T2-R03 | Earth–Moon, 19-vertex sub-goal | graph colouring | PARKED | low | two hard leaves open; high scoop risk |
| 11 | T2-R02 | rational Diophantine septuple | Diophantine | PARKED (stopped by the user) | low | one publishable nucleus (the order-4 / 19-21 note) |
| 12 | T2-R01 | Baillie–PSW pseudoprime | number theory | PARKED | very low | infeasible route; public AI-lab target |
| — | T2-R06 | Gog–Magog bijection | algebraic combinatorics | OWNED_BY_OTHER_SESSION | — | active on branch `claude/optimistic-babbage-asvdof`; take2 does not interfere |
| — | T2-R07..R12 | discovery engines | — | RETIRE | — | take2 `SCOUTING/` does their job |
| — | T2-N08..T2-N40 | see `../SCOUTING/CANDIDATE_POOL.md` | various | SCOUTING (N08–N13), PARKED (N14–N37), REJECTED (N38–N40) | — | not yet verified; revisit in the next scouting cycle |

## Queues
* **ACTIVE (3):** T2-R05 (publication workflow), T2-N01, T2-N02. Prompt2 §5 asks for about 3–5.
  * T2-N02 is the high-throughput counterexample / construction target outside covering systems.
  * T2-R05 is the mature target close to a theorem.
  * No fourth target cleared verification. T2-N05 is the next candidate if its bounded gadget step succeeds.
* **SCOUTING:** T2-N05, T2-N08..T2-N13.
* **PARKED:** T2-N03, T2-N04, T2-N06 (background lottery only), T2-N07, T2-R01..T2-R04, T2-N14..T2-N37.
* **OWNED BY ANOTHER SESSION:** T2-R06. **RETIRED:** T2-R07..R12. **REJECTED:** T2-N38..T2-N40.

## Attack plans (wave C)

### T2-N02 — Bulgarian solitaire
* **First objective:** a note-ready package. It contains F1 (the counterexample to the colour-swap clause, with
  certificate), the full orbit-size and c_P tables for |P| <= 8, the refined conjecture (growth, with
  c_P = c_{P*}), and a corrected reading of 3.3.3.
* **Approaches:**
  1. a proof of the growth law for |P| = 4, extending the thesis's proven |P| = 2, 3 cases via Pham's tree / level
     structure;
  2. memoised subtree counting (a canonical local shape → subtree size), turning the brute force into a transfer
     matrix; this is both a data engine and a proof sketch;
  3. formula mining for c_P: relations with H_P(1), the denominator of H_P, |P|, the number of black beads, and
     necklace invariants; OEIS lookups of c_P sequences;
  4. a structural explanation of c_P = c_{P*} (reverse + swap duality on the forest).
* **Success criterion:** a proof of the growth law for at least one new infinite class of necklaces (e.g. all
  |P| = 4), or a verified formula for c_P; otherwise, the note.

### T2-N01 — odd and divisible-by-4 IRDCS
* **First objective:** turn the modulus-3 E1 observation (no odd IRDCS of length <= 112 contains modulus 3) into a
  certified finite result (DRAT/LRAT); push odd IRDCS past length 106; fill N = 324 and go below 314 for
  divisible-by-4.
* **Approaches:**
  1. certified SAT with drat-trim, built in the scratchpad;
  2. Emanuel's centre-out backtracking as a DLX/SAT hybrid, and LNS seeded from larger lengths;
  3. lane SAT for divisible-by-4 near 300;
  4. theory: non-lift (cross-lane) constructions, and extending Theorem A beyond single-class rules.
* **Success criterion:** a certified E1 range; new odd lengths >= 107; divisible-by-4 at 324 and at some N < 314.

### T2-R05 — publication workflow
* **Human-gated:** authorship and AI disclosure; expert review (G. Myerson); DOI certificate archive; venue; the
  Part II decision; compiling the LaTeX.
* **Agent-doable later:** a compact-notation supplementary certificate file with a round-trip test; optional Lean 4
  formalisation (no toolchain here).
