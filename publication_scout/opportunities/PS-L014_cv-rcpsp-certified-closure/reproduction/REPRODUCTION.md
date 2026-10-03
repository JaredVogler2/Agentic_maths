# PS-L014 reproduction

Baseline reproduced: best-known CV makespans (OR&S workbook v6, LB-lit = UB-lit) on 12 instances sampled with
`random.seed(20261003)` from the 619 closed CV instances.

Data: RCPLIB.zip from https://www.projectmanagement.ugent.be/sites/default/files/datasets/RCPSP/RCPLIB.zip
(sha256 d9ac90ec23b15d0eb7ff60899e079cd9164bf988fb97c01746a1bff829043ad9, 2026-10-03); only the 16 CV and 4 RG30 instance
files used are kept in `work/data/x/`; hashes of all 623 CV files in `work/data/CV_all_instances.sha256`.
Workbook (not committed, 42 MB): sha256 258c1121f9bbad6e4b45a7ab0fa1211bcc87a6b262aa4658dde163e2cef60064; slim
extracts `work/data/CV_sheet.csv`, `work/data/RG30_sheet.csv` (columns ID..FileName, #Act, #R, CPM, LB-lit, UB-lit).

Command (from the opportunity folder): `python3 work/A1_cpsat/batch.py repro 30` then `python3 verification/check_schedule.py work/A1_cpsat/runs_repro/*.json` and `python3 verification/negative_controls.py work/A1_cpsat/runs_repro/*.json`

| instance | LB=UB lit | CP-SAT UB (30 s, 2w) | CP-SAT bound | status | checker |
|---|---|---|---|---|---|
| cv29 | 66 | 66 | 52 | FEASIBLE | PASS |
| cv6 | 49 | 49 | 19 | FEASIBLE | PASS |
| cv348 | 85 | 85 | 67 | FEASIBLE | PASS |
| cv148 | 49 | 49 | 25 | FEASIBLE | PASS |
| cv513 | 53 | 53 | 32 | FEASIBLE | PASS |
| cv297 | 51 | 51 | 37 | FEASIBLE | PASS |
| cv541 | 66 | 68 | 43 | FEASIBLE | PASS |
| cv111 | 44 | 44 | 44 | OPTIMAL (2.0 s) | PASS |
| cv400 | 60 | 60 | 48 | FEASIBLE | PASS |
| cv532 | 58 | 59 | 38 | FEASIBLE | PASS |
| cv307 | 66 | 66 | 66 | OPTIMAL (3.6 s) | PASS |
| cv53 | 57 | 57 | 57 | OPTIMAL (14.7 s) | PASS |

Checker output: "CHECKED 12 schedule files, 0 FAIL"; negative controls: "48 mutations tested, 48 rejected".
Note: schedule JSON instance paths are relative to the opportunity folder (batch.py writes absolute paths; they were rewritten after the run).
regenerates them.
