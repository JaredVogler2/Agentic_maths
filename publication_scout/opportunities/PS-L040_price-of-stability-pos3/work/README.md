# PS-L040 work/ — imported material

Source: branch `origin/claude/relaxed-euler-glw42o`, head commit `2d1b607cc92ba590d39d2550418a6dcfe65cea1c` (2026-09-27). Imported 2026-10-03 with `git archive` (byte-identical copies; nothing edited). The PR from that branch was squash-merged before these commits, so they never reached `main`.

| here | source path on the branch | last commit |
|---|---|---|
| `PS-A03_pos3/` | `publication_scout/ACTIVE_PROJECTS/PS-A03_pos3/` (code, verify, verify_orchestrator, certificates, results incl. `superseded/`, logs) | `6be6ad4d` |
| `pilots/PS-L040/` | `publication_scout/DEEP_DIVES/pilots/PS-L040/` (checkers C1 `pos_exact.py`, C2 `verify_independent.py`, pilot search) | `410ce1d5` |
| `source_deep_dive_PS-L040.md` | `publication_scout/DEEP_DIVES/PS-L040_pos_3player_network_design.md` | `410ce1d5` |

**Path caveat.** `PS-A03_pos3/code/certify_all.py` and `verify/mutation_tests.py` locate the pilot checkers at
`../../../DEEP_DIVES/pilots/PS-L040` (old layout). In this folder that resolves to a non-existent path; the pilot now
lives at `pilots/PS-L040/`. The files were not edited (byte-identical import). To run them, either use a `git archive`
export of the branch (what `../verification/rerun_20261003/run.sh` does) or add `pilots/PS-L040` to `PYTHONPATH` and
patch `PILOT`. `verify/check3.py` and `verify_orchestrator/check_orch.py` have no such dependency.
`code/exhaustive_fast.py` / `fastroot.py` need `highspy` (not installed on 2026-10-03).
Old-layout references: `REPRODUCTIONS/PS-L040_REPRODUCTION.md` → `../reproduction/REPRODUCTION.md`. No PDFs were on the branch for this project.
