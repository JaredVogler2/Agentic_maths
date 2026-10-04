# Repository lessons: what to reuse, what not to repeat

**Written:** 2026-09-27, about 01:30 UTC, by the publication-scout session (branch `claude/relaxed-euler-glw42o`).
**Mandate:** `PUBLICATION_DISCOVERY_AGENT_PROMPT.md` in `JaredVogler2/Opus_research` (commit `2036763`), §2.

This file is **not** a ranking of the existing problems. It lists the methods, infrastructure and lessons from the two
earlier programs that the broader publication search should reuse or avoid. Existing maturity is not evidence that an
existing target is the best next publication opportunity (prompt §2.3).

## 0. Snapshot audited

| repository | commit audited | size | program brief |
|---|---|---|---|
| `JaredVogler2/Agentic_maths` | `main` = `3539c84` (2026-09-27) | 7,842 files, 248 MB | `prompts/` (cycle 1, P01–P12), `Prompt2` (cycle 2, `take2/`) |
| `JaredVogler2/Agentic_solvers` | `main` = `e993242` | 428 files | `Prompt-0` (five programs + scout lane) |
| `JaredVogler2/Opus_research` | `main` = `2036763` | 1 file | `PUBLICATION_DISCOVERY_AGENT_PROMPT.md` (this program) |

Read in full: both READMEs, `RESEARCH_STATUS.md`, all of `prompts/`, `Prompt2`, `Prompt-0`, every `*_STATUS.md`,
`research/CROSS_REPO_PUBLICATION_TRIAGE_2026-09-26.md`, `research/TRIAGE_2026-09-24.md`,
`research/PRIOR_ART_AUDIT_2026-09-25.md`, `research/P05_EXPERT_REVIEW_PACKET.md`, the P05 CI workflows and
`scripts/p05/verify_publication.sh`, the whole `take2/00_PROGRAM/` and `take2/SCOUTING/CANDIDATE_POOL.md`, and in
Agentic_solvers `CURRENT_STATE.md`, `RESEARCH_LEDGER.md`, `PORTFOLIO_ASSESSMENT.md`, `NEXT_EXPERIMENTS.md`, the
allocation epochs, `CHECKPOINT_PROTOCOL.md`, `ENVIRONMENT.md`, `labeling_conjectures/{SELECTION,PUBLICATION_GATE}`,
`scout/SCOUT_PORTFOLIO_001.md` and `scout/dual_phosphorylation/NOVELTY_DECISION_2026-09-26.md`. Everything else was
surveyed by directory listing and targeted reads.

**Concurrent sessions (checked 2026-09-27 01:28 UTC).** `claude/amazing-hamilton-93low5` pushed a P05 red-team commit
at 01:27 UTC ("fix all 36 confirmed findings; cite Lyman–Morris–Toomey 2012"), so P05 is being edited right now. This
program therefore writes only inside `publication_scout/` and does not edit any P05, take2 or Agentic_solvers file.

## 1. What the two programs produced (seed inventory, not a ranking)

Both programs worked almost entirely in **pure mathematics** (number theory, covering systems, graph colouring, graph
labelling, algebraic combinatorics). There is **no industrial-engineering or operations-research work** in either
repository; the closest items are the CRN/signomial optimisation lane (TLE) and the three-body harness.

| item | repository | best status reached | one-line state |
|---|---|---|---|
| P05 / T2-R05: IRDCS of every length n >= 17 with minimum modulus >= 3 (S11: >= 4) | maths | `EXPERT_REVIEW_READY`; Lean 4 kernel-checked incl. 351 certificates | the only near-publication result in either repository; human expert review pending |
| T2-N01: odd IRDCS at lengths 102..106; every modulus divisible by 4 at 35 lengths 314..349 | maths | `VERIFIED_FINITE_RESULT` (3 checkers) | certificates beyond the literature; the all-large-n statements are blocked |
| T2-N02: Bulgarian solitaire, colour-swap clause of Pham's Conjecture 3.1.4 false | maths | `VERIFIED_FINITE_RESULT` (3 implementations) | short-note material; may be a wording slip in the thesis |
| Tree labelling: super edge-magic to n <= 22, odd-graceful to n <= 24 | solvers | certified (Rust checker, Otter counts) | class C novelty (stronger verification of known conjectures) |
| P04: no H=3 IRDCS for n <= 108 (two code bases), Theorems B, B6, C | maths | `VERIFIED_FINITE_RESULT` / `PROOF_DRAFT` | n <= 105 was already in Emanuel's 2011 thesis |
| P06: Gog–Magog (n,3) bijection | maths | obstructions only | fibre obstruction, BC14 Conj. 8.1 alpha-part false at n = 6 |
| P02: rational Diophantine septuple | maths | stopped by the user | 19/21 order-4 corollary apparently unstated, small |
| P03: Earth–Moon N10 >= 20 | maths | partial proof drafts | two leaves open; fast-moving 2026 competition |
| TLE (three-level elimination) | solvers | Lean-verified elementary core | DP-only thesis killed by Feliu et al.; general theorem novelty unresolved |
| P01 BPSW; graph reconstruction; graceful trees (generic); three-body; Hadwiger–Nelson; Barnette | both | triaged out | infeasible, saturated or colliding with active 2026 groups |

## 2. Research patterns that worked

1. **Verifier first, from the definition, before any search** (P02, P04, P05, labelling). Every positive claim that
   survived had an exact checker written before the search, in a different language from the search code.
2. **Three verifier implementations plus negative controls** (P05: Python, C, Rust; mutated certificates and manifests
   must be rejected). Mutation corpora caught real bugs in P02 and P04.
3. **A finite lemma plus an induction** (P05). The computational part of the theorem is a fixed, hashed list of
   certificates (H351); everything else is a short human-readable proof. This is the most reusable proof architecture
   in either repository: it turns "we searched a lot" into "we proved it for all n".
4. **Kernel-checked certificates in Lean 4 without `native_decide`** (P05: `decide +kernel` over a checker whose
   soundness is proved in Lean). The CI job regenerates the Lean data from the manifest, fails on any diff, and rejects
   every axiom beyond `propext`, `Classical.choice`, `Quot.sound`.
5. **A fail-closed one-command publication gate in CI** (`scripts/p05/verify_publication.sh`,
   `.github/workflows/p05-publication.yml`): pinned dependency versions checked at run time, ten named stages,
   evidence JSON uploaded as a CI artifact, and `PASS.txt` written only at the end.
6. **Primary-source prior-art audits, read in full, with SHA-256 of every file read** (`research/PRIOR_ART_AUDIT_2026-09-25.md`).
   This was the audit that converted "no statement found" into a defensible label and caught partial prior art.
7. **Reproduce the published baseline first; treat discrepancies as findings.** Reproductions exposed printed errors
   in MPS 2009 (a typo S(2,1) for S(19,18); a length-47 example missing a class), and six failing printed statements in
   Biane–Cheballah (P06, including BC14 Conjecture 8.1 alpha part at n = 6).
8. **Pre-registered stopping and kill rules** (P06 stopping rule; Agentic_solvers publication kill rule for TLE;
   labelling "stop at 3 days per n"). They stopped sunk-cost drift.
9. **Hostile referee passes by a different agent** (T2-R05 referee found no error but strengthened the result to S11;
   P02 families referee: 57 claims, 10 corrected, 1 refuted).
10. **Counting cross-checks for exhaustive claims** (labelling: accepted certificates must equal Otter's t(n); P06:
    two independent counters must reproduce A005130 and Zeilberger's example).
11. **Append-only ledgers** (`results/P0x/ledger.jsonl`, `RESEARCH_LEDGER.md` with separate provenance / evidence /
    novelty axes). The three-axis ledger of Agentic_solvers is clearer than a single label.

## 3. Research patterns that failed

1. **Headline problems with negligible success probability.** P01 (expected number of solutions of the chosen route
   2^-24 to 2^-265), P02 (septuple), P03 (Earth–Moon), P06 (Gog–Magog k >= 3) consumed most compute and produced no
   headline result. Their only publishable output was side material.
2. **Large multi-agent workflows without incremental output.** take2's first workflow (17 agents) and Agentic_solvers'
   22-agent reconnaissance produced *nothing* when the account usage limit hit. Lesson: at most two or three concurrent
   agents on 4 CPUs, and every agent writes partial results to disk as it goes.
3. **Long, non-resumable runs in an ephemeral container.** Container restarts killed P04's n = 109 confirmation and the
   n = 72 scan twice; neither was restarted.
4. **Offline sessions and stale dossiers.** Early P04/P05 sessions had no network, so their novelty gates were blocked;
   the P03 dossier said "exhaustive to n <= 13" when a 2026 GitHub project already claimed n <= 18.
5. **Artifacts outside the repository.** Labelling runs lived in `/home/user/lc_runs`; P05's DRAT proofs of the M3
   non-existence side stayed in a scratch directory and were lost; P03's leaf-16 refutation is not reproducible from
   the repository; P04 cites a `research/P04_THEORY.md` that is missing.
6. **"Independent" code bases that share one algorithm.** P04's `endsearch` and plain `dlx` visit the identical MRV
   tree (node counts differ by exactly 1 at every n <= 95), so they are not independent evidence.
7. **Correlated verification.** Every audit, referee, verifier and formalisation in both repositories was written by the
   same model family. The P05 packet states this honestly; agreement among such agents is weak evidence.
8. **Snippet-level literature work.** The 2026-09-24 triage relied on search snippets only; later full-text audits
   changed several labels.

## 4. False or overstated novelty claims caught by literature review

| claim as first made | what the literature showed | caught by |
|---|---|---|
| P04: no H = 3 IRDCS for n <= 105 is new | Emanuel, PhD thesis (Macquarie 2011), Ch. 4 already reports it | `research/PRIOR_ART_AUDIT_2026-09-25.md` F7 |
| P04 Theorem A | a corollary of Emanuel 2011 | take2 T2-R04 audit |
| P04 "new totals for n = 31..36" | equal OEIS A123298 | take2 T2-R04 audit |
| P05 "every modulus divisible by 3" | existence known at n = 129 (MPS 2007/2009) and n = 99 (Emanuel 2011); the three-lane step is MPS's | prior-art audit F1, F2 |
| P02 infinite family of regular order-4 triples | Dujella–Peral 2019 §5; Dujella–Mikić 2020 | `research/P02_ORDER4_PRIOR_ART_2026-09-25.md` |
| DP: first complete classification / new 2D-to-1D reduction | Feliu et al. 2020/2022 (Theorem 4.4) already do it | `NOVELTY_DECISION_2026-09-26.md` |
| optimal SONC covers / one-negative-term exactness | Papp 2023 and earlier SAGE/SONC literature | `SONC_PRIOR_ART_CORRECTION.md` |
| take2 T2-N03 structural shortcut | came from a misread theorem | take2 verify report |
| got-p03 Lemma 1 ("J − T is 8-critical") | overclaimed; only vertex-criticality follows | take2 T2-R03 audit |
| graceful trees / graph reconstruction structural lanes | 2026 work (rooted extensions to 22 vertices, alternant framework, invariant-theoretic reconstruction, a partial n = 14 slice) already occupies the territory | Agentic_solvers epoch-3 collision audit |

**Lesson.** In every case the collision was found only by reading theses, workshop proceedings, OEIS or 2026 preprints
in full, not by searching for the exact wording of the claim. Theses and proceedings are exactly what citation indexes
miss (the P05 audit found MPS 2009 cited once in Semantic Scholar and zero times in OpenCitations/OpenAlex).

## 5. Reusable infrastructure

| asset | path | reuse for |
|---|---|---|
| fail-closed publication gate | `scripts/p05/verify_publication.sh`, `.github/workflows/p05-publication.yml` | template for every active project's one-command reproduction |
| Lean certificate CI with axiom audit | `.github/workflows/p05-lean.yml`, `lean/P05/` (`gen_certs.py`, `decide +kernel`) | any finite certificate list that feeds a proof |
| three-language verifier pattern | `verifiers/p05_verify.{py,c}`, `verifiers/p05_verify_rs/`, `verifiers/README.md` | independent checkers in different languages |
| expert-review packet | `research/P05_EXPERT_REVIEW_PACKET.md` | the format of `EXPERT_REVIEW/<project>_EXPERT_REVIEW_PACKET.md` |
| novelty matrix | `research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md` | claim-by-claim prior-art tables |
| SHA-256 manifest of certificates | `results/P05/verification/H351_manifest.sha256`, `take2/T2-N01*/MANIFEST.tsv` | pinning the exact finite dependency of a theorem |
| exact-cover / CP-SAT / DLX / SAT+DRAT solvers | `src/p04/` (`dlx.c`, `endsearch.c`), `src/p05/`, take2 `t2n01_*` | exact combinatorial search with certificates |
| DRAT pipeline | take2 T2-N01 (`e1_mod3_drat_multi.tsv`), Agentic_solvers `ENVIRONMENT.md` (drat-trim, lrat-check, Kissat) | certified UNSAT |
| tree-label Rust checker with Otter count | `agentic_science/shared/verification/tree_label_checker/` | exhaustive-census certificate checking |
| exact root isolation, rational certificates | `agentic_science/scout/dual_phosphorylation/experiments/dp_007_*, dp_009_*` (python-flint) | exact polynomial sign certificates |
| toolchain rebuild | `agentic_science/shared/utilities/setup_env.sh` | environment setup (the current container is bare) |
| checkpoint protocol | `agentic_science/CHECKPOINT_PROTOCOL.md` | resume-safety rules |

## 6. Formal-verification workflow that worked

1. Keep the formal definitions to a few lines and put them first in the packet, because definitions are the only part
   the kernel cannot check (P05 packet §3a).
2. Generate Lean data files from the hashed manifest; CI fails if the regenerated files differ from the committed ones.
3. `decide +kernel` over a proved-sound checker, never `native_decide`; grep the build log for `sorryAx`,
   `Lean.ofReduceBool`, `Lean.trustCompiler`.
4. Lean toolchain pinned in `lean-toolchain`; elan installed in CI; about 4 minutes per build.
5. Elementary lemmas (TLE's `A/y + Cy >= 2 sqrt(AC)`) are cheap to formalise but add no novelty; formalise when it
   raises confidence in a computer-assisted proof, not for decoration.

## 7. Reproducibility practices to keep

* Deterministic seeds, command lines, dependency versions, hardware, SHA-256 of every certificate, and the searched
  range, recorded in the repository next to the result.
* A reviewer-sized check (a 20–30-line program with only the standard library) in addition to the full gate.
* Commit before every expensive run; write partial results incrementally; make long jobs resumable.
* Keep every negative result with its exact domain, compute and reason.

## 8. Search and triage methods

* **Worked:** capped, focused scouting by field with structured records (take2 scouts: six fields, 39 candidates,
  permanent IDs); hostile openness checks with a small feasibility pilot per shortlisted candidate (take2 wave B);
  reading curated sources in full (Gallian's survey located three labelling conjectures with verification bounds far
  below what one machine can reach).
* **Did not work:** judge panels of many agents (lost to usage limits); ranking by the fame of the parent problem.
* **Gap:** both programs searched only pure-mathematics sources (FrontierMath, AIM, MathOverflow, OEIS, Erdős problems,
  Gallian, Dujella). No OR/IE source (scheduling surveys, queueing/reliability journals, benchmark libraries,
  Dagstuhl/MAPSP open-problem sessions) was ever consulted. The present program must close this gap.

## 9. Partially mature candidates (seeds only; they must survive the fresh comparison)

* P05 / T2-R05 is already in its own publication workflow (another session is editing it now). This program does not
  re-do it; it only records it as the benchmark for what "expert-review ready" means.
* T2-N01, T2-N02 and the labelling verification are live candidates owned by other sessions' workflows.
* P04 Theorems B/B6/C, the P06 obstructions and the P02 19/21 note are side results waiting for human decisions.

## 10. Rules this program adopts from these lessons

1. Choose targets where the *probability* of a correct, novel, publication-sized result is high, not where the parent
   problem is famous.
2. Before large computation: freeze the statement, reproduce a published baseline, and read the strongest sources in
   full (theses and proceedings included), hashing what was read.
3. Every positive claim gets an exact verifier written before the search and a second verifier in another language or
   algorithm; two code bases count as independent only if their algorithms differ.
4. Certificates, manifests and logs live in the repository, never only in scratch space.
5. At most two or three concurrent agents; each writes partial output to disk; commit before expensive runs.
6. Record the model-family caveat on every verification claim; say what a human must still check.
7. Use exact rational arithmetic whenever acceptance depends on a numerical comparison.
8. Kill branches on pre-registered criteria and keep the negative result.

## 11. Lessons added 2026-10-02 (first daily-program day; branch claude/wizardly-edison-bn6wkk)

1. **Concurrent scheduled runs happen.** Two daily-program sessions ran on 2026-10-02 at the same time. The second one
   found the first one's PR (#131) pushed seconds earlier. Both sessions created an opportunity folder for the same
   lead (PS-L055) under different slugs within minutes. Rule: before creating a folder for a lead, `git fetch` every
   open program branch and check `opportunities/<ID>_*` on each of them; never create a folder for a lead that a
   live concurrent session is working on.
2. **Merging another program branch re-triggers its CI.** Merging a branch that touches `research/P05_*` or
   `results/P05/**` into your own branch runs the P05 publication gate on your push too (Actions minutes are metered on
   private repositories). That is expected, but count it in the report's Actions minutes.
3. **Post-handoff drift (§8.4).** After P05 reached `EXPERT_REVIEW_READY`, scheduled runs produced four side results
   (min-modulus ≥ 4, Theorem LB, the L(M) table, {2,3}-covers/C23). One of them (MPS (1)) grew into a candidate of its
   own (Theorem M). Recording side results as findings and promoting them through the matrix keeps the frozen package
   clean.
4. **Workflow concurrency in a 4-CPU container is about two agents at a time.** Plan multi-agent workflows so the
   research agents are first in the queue and scouts follow.

## 12. Lessons added 2026-10-03 (run claude/jolly-faraday-ajtslt)
* **Competition checks go stale in days, not months.** Two high-ceiling probes in one run (PS-L044 five-vortex
  stability, PS-L083 Thomson N = 7) were killed by AI-assisted work posted 3–6 days earlier (Wang arXiv:2610.00358,
  2026-09-30; a public Lean 4 proof of Thomson N = 7, 2026-09-27), although the scout records dated 2026-09-27 and
  2026-10-02 said "no activity". Both questions sit in the "small, finite, famous-adjacent" band that AI groups now
  sweep. Re-run the competition check on the day of the probe (GitHub code search and arXiv listing of the last 14
  days, not only paper search), and prefer questions in papers active projects already cite.
* The 30-minute openness check before compute (§8.5 step 2) paid off twice: each probe cost about one agent-hour, and
  the certified cross-checks still produced recordable findings.
* Freezing the verified write-up by manifest and putting reviewer-facing wording in a separate MANUSCRIPT.md lets the
  package be edited after a green gate without re-certifying (PS-L025).

5. **A squash merge of a program PR breaks the "commit verified in CI" chain** (2026-10-03, PR #143, merged by hand while
   its index check was red): the verified commit then exists only under `refs/pull/N/head`. Fix: re-verify on the main
   commit (the publication workflows run on push to main) and freeze that SHA; then merge a follow-up that restores any
   red check on main at once.
6. **Agents writing files during a run keep the stop hook firing.** Plan for it: write the report and status updates
   while long agents run, and checkpoint at natural breakpoints, not at every hook.
7. **Never pass the owner's account e-mail to external APIs** (an agent used it once as Unpaywall's `email` parameter on
   2026-10-03). Agent prompts that do web searches should say to use a placeholder.

## 2026-10-04 (tnc5k0): rigorous-numerics openness gates
A certified μ(Z³) ≤ 4.73191 (PS-L045) passed the agent's openness gate but collided with MacDonald et al. 2000 (μ < 4.7114), found by the red team. For connective-constant and growth-constant bounds, also search the J. Phys. A series/enumeration papers of the Guttmann group and their abstracts for "rigorous upper bound"; the rigorous-method lineage (Alm, Pönitz–Tittmann, Couronné) does not cite all of them.
