# T2-R07 … T2-R12 (discovery engines) — take2 audit

Take2 IDs: **T2-R07** (= repository P07, OEIS open-conjecture miner), **T2-R08** (= P08, graph-invariant conjecture +
falsification engine), **T2-R09** (= P09, extremal graph counterexample factory), **T2-R10** (= P10, Diophantine
construction miner), **T2-R11** (= P11, frontier open-problem scout) and **T2-R12** (= P12, new-problem generator).
Naming rules: `take2/README.md`. Governing program: `Prompt2`.
Auditor: take2 audit agent (wave A2), 2026-09-26. This is a light audit: none of the six tracks was ever started.
Status of this file: COMPLETE (2026-09-26). Recommendation: **RETIRE as separate tracks.** Their job is done by
`take2/SCOUTING/`. §10 lists the ideas worth keeping.

## 1. Frozen problem statement

These are **process descriptions, not mathematical problems**. There is nothing to prove or construct, and so no
acceptance condition. Each mission is frozen here as one line, from `prompts/P07_*.md` … `prompts/P12_*.md`:

| take2 ID | engine | mission (condensed from the prompt) | promised outputs |
|---|---|---|---|
| T2-R07 | OEIS open-conjecture miner | find unresolved, computationally falsifiable OEIS conjectures; rank them by tractability; attack the best | `data/oeis_candidates.csv`; per-target prompts under `prompts/generated/oeis/`; verifiers under `verifiers/` |
| T2-R08 | graph-invariant conjecture engine | mine low-complexity invariant relations on nauty-generated graphs, then try to destroy them; promote survivors after 6 criteria | new conjecture with proof, or a counterexample to a documented conjecture |
| T2-R09 | extremal graph counterexample factory | turn documented universal graph conjectures (class C, hypotheses H, relation R, verifier, checked range) into violation-maximisation or SAT searches | counterexample packages (canonical encoding, exact invariants, verifier, minimality); SAT proof artifacts |
| T2-R10 | Diophantine construction miner | find open Diophantine construction problems with small exact certificates; attack them with arithmetic structure | per target: equations, symmetry, modular exclusions, exhausted domain, code, certificates |
| T2-R11 | frontier open-problem scout | rank still-unsolved curated problems (score 3V+3S+2C+2M+N+A+P−3R) and write attack memos for the top 5–10 | candidate table, memos, generated prompts after the openness gate |
| T2-R12 | new-problem generator | build invariant databases for mature object classes and extract new, significant, falsification-tested conjectures | new conjectures with novelty, significance and evidence all present |

## 2. What exists (file map)

All paths are relative to the repository root. The audit modified none of them.

| area | files | contents |
|---|---|---|
| prompts | `prompts/P07_OEIS_OPEN_CONJECTURE_MINER.md` (41 lines), `P08_GRAPH_INVARIANT_CONJECTURE_ENGINE.md` (34), `P09_EXTREMAL_GRAPH_COUNTEREXAMPLE_FACTORY.md` (37), `P10_DIOPHANTINE_CONSTRUCTION_MINER.md` (35), `P11_FRONTIER_OPEN_PROBLEM_SCOUT.md` (45), `P12_NEW_PROBLEM_GENERATOR.md` (30) | 222 lines of method; all read in full by this audit |
| source guides | `research/P07_OEIS_MINER/README.md` (687 B), `P08_GRAPH_INVARIANT_ENGINE/README.md` (709 B), `P09_EXTREMAL_GRAPH_FACTORY/README.md` (526 B), `P10_DIOPHANTINE_MINER/README.md` (875 B), `P11_FRONTIER_SCOUT/README.md` (926 B, "status checked 2026-09-23"), `P12_NEW_PROBLEM_GENERATOR/README.md` (687 B) | seed URLs (OEIS, AIM lists, MathOverflow 462981, FrontierMath, Dujella's lists) and one or two rules each; all read in full |
| status | `RESEARCH_STATUS.md` line 25 ("P07–P12 discovery engines: not started") and line 288; `README.md` lines 27–31; `research/README.md` lines 4, 18–23 | consistent: all say "not started" or describe the tracks as engines |
| promised outputs | `data/oeis_candidates.csv`: **absent** (`data/` holds only `p04/`). `prompts/generated/`: **absent**. `verifiers/`: only P02, P04, P05 and P06 verifiers | nothing was ever produced |
| other branches | `git ls-tree -r` on `origin/main` and the branches `claude/optimistic-babbage-asvdof`, `claude/gracious-meitner-rgc4mg`, `claude/practical-noether-655iz3`, `claude/optimistic-euler-em45dv` and `gpt/p06-k3-bijection-search`: no P07–P12 file besides the prompts and guides (checked 2026-09-26) | no hidden work |

**Where their job is done now (take2).** Every report below is dated 2026-09-26. Keys are the provisional scouting
keys; no `T2-Nxx` numbers are assigned in them.

| engine | take2 counterpart | evidence |
|---|---|---|
| T2-R07 OEIS miner | `take2/SCOUTING/scout_oeis.md` (419 lines, COMPLETE) | 6 ranked OEIS targets, e.g. OEIS-BULGARIAN, OEIS-SUPERSEQ (A062714 n = 10), OEIS-COVWORD, plus a list of rejected leads with status checks |
| T2-R08 graph-invariant engine (falsification half) | `take2/SCOUTING/scout_arxiv-conjectures.md` (425 lines, COMPLETE) | 2023–2026 arXiv invariant conjectures tested on **all graphs n <= 10** (AX-BN, AX-SOMBOR-VARIANTS), plus words, permutations and posets |
| T2-R09 extremal graph factory | `take2/SCOUTING/scout_graphs.md` (460 lines, COMPLETE) and `scout_arxiv-conjectures.md` (its subtitle is "counterexample factory") | 8 graph targets (snarks, planar hypohamiltonian, chromatic–girth cells, P1F of K_64, uniquely Hamiltonian, …), each with checked range and cost |
| T2-R10 Diophantine miner | `take2/SCOUTING/scout_numbertheory.md` (425 lines, COMPLETE), and T2-R02 (repository P02, stopped by the user) | 7 NT targets (NT-PPN-ZNAM, NT-SPOOF-7, NT-LEHMER-DEG, …) |
| T2-R11 frontier scout | `take2/SCOUTING/scout_curated-lists.md` (**in progress** at audit time: 90 lines, index still empty, a 2026 "landscape note" written) and Prompt2 §4–§5 triage | landscape note: curated lists (erdosproblems.com, FrontierMath Open Problems) are being swept by AI-assisted hobbyists and labs within weeks to months |
| T2-R12 new-problem generator | **no counterpart** (take2 deliberately scouts documented open problems first) | — |

## 3. Strongest results with labels

* **No Tier A–E result exists.** No engine produced a conjecture, a counterexample, a candidate table or code.
* Indirect observation (EXPERIMENTAL_OBSERVATION about process, not mathematics): the MathOverflow thread 462981 is
  listed as a seed by the P07, P08, P11 and P12 guides. It is also the origin of repository P04 and P05 (= T2-R04,
  T2-R05), which led to take2's only ACTIVE_PUBLICATION_WORKFLOW line (T2-R05) and to T2-N01. The engines did not find
  those problems; they were part of the initial portfolio. The seed source has nevertheless proved productive.

## 4. Reproducibility check

Nothing to reproduce: there is no code and there are no outputs. The audit ran only file-existence checks (§2): `ls` of
`data/`, `prompts/generated`, `verifiers/`; `git ls-tree -r --name-only <branch> | grep` for P07–P12 artefacts on six
branches. No computation.

## 5. Issues found (hostile reading)

* **I1 (unfulfilled deliverables; status honest).** The prompts promise `data/oeis_candidates.csv`,
  `prompts/generated/oeis/`, per-target verifiers, candidate tables and memos. None exists. The status files say
  "not started", so there is no overclaim.
* **I2 (output paths conflict with take2 rules).** P07 and P11 write into `data/`, `prompts/generated/` and `verifiers/`.
  take2 may only write inside `take2/`. Any revived engine idea must write under `take2/SCOUTING/` (or a `T2-Nxx`
  folder).
* **I3 (non-canonical source URLs; minor).** The P09, P10 and P11 guides and the P01 dossier cite
  `samaritan-research.org/frontiermath/...`. The canonical host is Epoch AI (`epoch.ai/frontiermath/open-problems`). On
  2026-09-26 both served the same BPSW page (fetched by the T2-R01 audit), so nothing is broken yet, but new citations
  should use the Epoch AI URL.
* **I4 (P11 status snapshot; still correct but aging).** The P11 guide (checked 2026-09-23) says FrontierMath lists
  BPSW, the rational Diophantine septuple and Earth–Moon as unsolved. This is **still true on 2026-09-26**: BPSW per
  the T2-R01 audit (`take2/T2-R01_bpsw-pseudoprime/AUDIT.md` §6), the septuple per the T2-R02 audit (§6, "open,
  confirmed as of 2026-09-26"), Earth–Moon per the T2-R03 audit (§6). The collection itself has changed a lot: 49
  problems, 40 unsolved, and several 2026 solutions and removals (landscape note in `scout_curated-lists.md`). The
  guide's own warning, "never trust an old cached list", is borne out.
* **I5 (P10 claim; consistent).** The guide says GPT-5.4 Pro solved two of the nine small-cubic equations by March 2026
  and the authors adapted a third. The take2 landscape note has the same facts ("status updated 2026-03-05").
* **I6 (P08 and P12 generation are crowded fields).** Automated generation of graph-invariant conjectures, with
  counterexample search and even Lean formalisation, is now done by published systems (§6). A from-scratch take2
  engine would reproduce them at lower quality. The distinctive value is target selection, certified falsification
  and publication extraction, which SCOUTING and Prompt2 already cover.
* **I7 (P07 precision risk).** P07's keyword list ("conjecture, empirical, appears, unknown, least n such that, always,
  never, …") would match a very large number of OEIS entries, mostly of low significance. `scout_oeis.md` replaced it
  with a hand-ranked shortlist, which is the better design. P07's two safety rules are sound and worth keeping (§10).
* No mathematical errors: there is no mathematics to check.

## 6. Current literature / open status (dated, with URLs)

As problems, the engines have no open status. The relevant external landscape for **whether to build them**:

* Automated graph-conjecture generation and falsification is an active, crowded field:
  * "AutoGraphForge: Towards Automated Graph Theory Discovery", arXiv:2609.03478 (September 2026),
    https://arxiv.org/abs/2609.03478. Snippet (accessed 2026-09-26): conjecture generation on top of TxGraffiti2 and
    Graffiti3, counterexample-search layers, and Lean 4 formalisation with automated provers.
  * "The Optimist: Towards Fully Automated Graph Theory Research", arXiv:2411.09158, https://arxiv.org/abs/2411.09158
    (snippet, accessed 2026-09-26).
  * "Automated conjecturing with TxGraffiti", Annals of Mathematics and Artificial Intelligence (2026),
    https://link.springer.com/article/10.1007/s10472-026-10005-5, and arXiv:2409.19379 (snippet, accessed 2026-09-26).
  * This is the P08/P12 design almost exactly (I6).
* Curated open-problem lists are being swept quickly in 2026. See the landscape note in
  `take2/SCOUTING/scout_curated-lists.md`, with its sources: erdosproblems.com data, the Quanta article of 2026-08-03,
  and Epoch AI FrontierMath Open Problems, https://epoch.ai/frontiermath/open-problems, all accessed 2026-09-26 by that
  scout. This audit did not re-fetch these. They bear on P11's rubric term R (the risk that the problem is solved or
  mis-specified) and on the "freshness" rule.

## 7. Publishable partial results and gaps

None exist, and none can exist at engine level. A "method paper" about agentic scouting is not a mathematics
publication under Prompt2 §3 (Tiers A–E). Engine output becomes publishable only through a specific target. Such
targets are now assigned as `T2-Nxx` by the SCOUTING pool clerk (`take2/README.md`; `SCOUTING/CANDIDATE_POOL.md`
does not exist yet at audit time).

## 8. Bottleneck

Not infrastructure. The bottlenecks are target quality and freshness of prior art: finding problems that are open,
not being swept by others this month, and structured enough for a certificate. The take2 scouting reports and the
Prompt2 openness gate address exactly this.

## 9. Expected return

As separate tracks: **zero additional return**. Their function is already being performed. Building the promised
factories (OEIS CSV pipeline, invariant-mining engine) would cost substantial agent time and duplicate public systems
(§6). The expected return is concentrated in the targets SCOUTING selects.

## 10. Recommendation and next steps

**Recommendation: RETIRE the six engines as separate tracks.** They are superseded by `take2/SCOUTING/` plus the
Prompt2 triage. They were never started, so nothing is lost. Keep the following ideas: the orchestrator or pool clerk
can adopt them as checklists without a separate track.

Worth keeping:
1. **From T2-R11 (P11):** the transparent scoring rubric (V, S, C, M, N, A, P, R) as a cross-check on the scouts'
   qualitative U(P); the **mandatory exclusions**, especially "targets recently marked solved" and "tasks removed by
   curators"; and the **freshness rule** (re-fetch the status before investing). The 2026 landscape note strongly
   validates all three.
2. **From T2-R09 (P09):**
   * the **input contract** (graph class C, hypotheses H, relation R, exact verifier, known checked range) as the
     standard header of every graph-counterexample `T2-Nxx` README;
   * the **certificate package** (canonical encoding, exact invariants, verifier, minimality evidence);
   * "if SAT proves no counterexample at n, preserve proof artifacts" (DRAT/LRAT with `cadical`);
   * a light **techniques ledger** (which encodings and symmetry breakers worked), in place of "meta-learning".
3. **From T2-R10 (P10):** "Negative searches must state exactly what bounded domain was exhausted", and the role split
   (constructor / arithmetic analyst / search engineer / independent verifier / literature attacker). Both match
   Prompt2 claim discipline.
4. **From T2-R07 (P07):** "independently recompute the underlying object rather than trusting cached sequence terms",
   and "never equate low views or an old date with genuine neglect".
5. **From T2-R08 (P08):** the six **promotion criteria** (not a trivial restatement of a known theorem; exhaustive
   survival to a documented n; survival on targeted families; a structural reason; exact hypotheses; a proof-attack
   plan), and "hold out entire graph families, not random rows". Use these when a scout proposes its own conjecture.
6. **From T2-R12 (P12):** the good-output and bad-output lists. "A new bijection suggested by matched refined
   statistics" is the method the repository already applies to repository P06 (T2-R06), which is owned by another
   session.

Not worth building now:
* the automated OEIS scraping pipeline with `data/oeis_candidates.csv` (I7);
* the invariant-mining engine and the generic new-conjecture generator (I6, §6);
* "learned branching heuristics" (P09 step 6), which is premature with no target portfolio.

Re-activation criterion: build a shared P09-style harness inside take2 only if **two or more graph-counterexample
`T2-Nxx` targets** become ACTIVE at the same time. It would combine `nauty-geng` exhaustive runs, pysat/CP-SAT
encodings, local search and certificate export, and would save duplicated engineering.
