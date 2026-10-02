# publication_scout — cross-repository publication-discovery workspace

This workspace runs the program in `PUBLICATION_DISCOVERY_AGENT_PROMPT.md` (repository `JaredVogler2/Opus_research`,
commit `2036763`). Its objective is the probability of producing a **correct, novel or materially improved,
independently verifiable, publication-worthy contribution** that a knowledgeable human expert can review. Industrial
engineering / operations research is the preferred domain, not a constraint.

`JaredVogler2/Agentic_maths` is the coordination hub. Nothing outside `publication_scout/` is modified by this program,
so all earlier work (P01–P12, `take2/`, Agentic_solvers) stays as it was. Other sessions are editing P05 concurrently.

**Scheduled (daily) runs** follow `prompts/DAILY_DISCOVERY_PROGRAM.md` (2026-10-02). It extends the program above
to inventions, open contributions and the medical and natural sciences, adds the P05-style finishing protocol for any
project, and defines the daily run, reporting and integration rules.

**Start here after any interruption:** `MASTER_STATUS.md`.

## Naming

| ID form | meaning |
|---|---|
| `PS-Lnnn` | a raw research lead (`RAW_LEADS.md`, `raw_leads.json`). Permanent; never reused. |
| `PS-Ann` | an active project promoted from a lead (`ACTIVE_PROJECTS/PS-Ann_<slug>/`). |
| `P01`–`P12`, `T2-Rxx`, `T2-Nxx` | the earlier programs' IDs (Agentic_maths `prompts/`, `take2/`). Never reused here. |

## Layout

| path | contents |
|---|---|
| `MASTER_STATUS.md` | single resume point: state, commits, counts, blockers, next three actions |
| `REPO_LESSONS.md` | reusable methods, infrastructure and failure lessons from both earlier repositories |
| `SEARCH_LOG.md` | every literature/web search: date, query or source, what was read, outcome |
| `FIELD_MAP.md` | subfields searched, sources per field, lead counts |
| `RAW_LEADS.md`, `raw_leads.json` | the broad lead pool with the fields required by prompt §7 |
| `CANDIDATE_MATRIX.md`, `candidate_matrix.csv` | evidence-backed 12-criterion scores for the deep-dive candidates |
| `DEEP_DIVES/` | one prior-art and feasibility audit per deep-dive candidate |
| `ACTIVE_PROJECTS/` | frozen statements, attack plans, code, data, results of the selected projects |
| `LITERATURE/` | scouting reports and source notes (with URLs, access dates, inspection level) |
| `REPRODUCTIONS/` | `REPRODUCTION.md` per project (prompt §10) |
| `RED_TEAM/` | adversarial reports |
| `MANUSCRIPTS/` | paper drafts |
| `EXPERT_REVIEW/` | expert-review packets |
| `VENUES/` | venue-fit analyses |
| `CONTRIBUTION_LOG.md` | who directed / generated / must take responsibility for what |

## Status labels

Prompt §15 labels are used verbatim: `LEAD`, `OPENNESS_UNCONFIRMED`, `OPEN_CONFIRMED_AS_OF_YYYY-MM-DD`,
`REPRODUCED_BASELINE`, `OBSERVED_PATTERN`, `EXPERIMENTAL_SIGNAL`, `CONJECTURE`, `VERIFIED_FINITE_RESULT`,
`CANDIDATE_COUNTEREXAMPLE`, `CANDIDATE_CONSTRUCTION`, `PROOF_DRAFT`, `INDEPENDENTLY_VERIFIED_CANDIDATE`,
`FORMALLY_VERIFIED_CANDIDATE`, `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`, `EXPERT_REVIEW_READY`, `SUBMISSION_READY`,
`PRIOR_ART_COLLISION`, `FALSIFIED`, `INFEASIBLE_WITH_CURRENT_RESOURCES`, `RETIRE_OR_REFRAME`.
The words SOLVED, NEW, FIRST, OPTIMAL, BEST and RECORD are not used as claims.

## Literature records

Every material literature claim records author(s), year, title, venue, DOI/arXiv/URL, date accessed, relevance, whether
peer reviewed, and whether the full source was inspected or only its abstract/metadata/snippet (prompt §16).
Anything recalled from memory and not re-read is marked `UNVERIFIED_FROM_MEMORY`.
