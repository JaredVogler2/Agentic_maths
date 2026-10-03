# PS-L040 verification/

`rerun_20261003/`: re-run on 2026-10-03 of the cheap committed verifiers of the imported PS-A03 material (source
`origin/claude/relaxed-euler-glw42o` @ `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`), executed inside a pristine
`git archive` export of the branch (byte-identical to `../work/`, checked with `diff -rq`) so that the committed relative
paths resolve. `run.sh` records command, start, exit code and wall time in each `.out`. Summary in `../LOG.md`.
