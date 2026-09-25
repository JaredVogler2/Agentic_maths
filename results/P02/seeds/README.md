# P02 seed sextuples (`src/p02/generators.py`)

Seed files for the miner: one JSONL file per generator run, one sextuple per line. The format,
the three generators, the measured yields and the open issues are in `src/p02/GENERATORS_README.md`.

Every line of every `<name>.jsonl` passed both repository verifiers (`verifiers/p02_verify.py` and
`verifiers/p02_verify.c`, `--stream --size 6`) before it was written. They were all re-checked
afterwards by `audit`, with the result in `AUDIT.json`.

No septuple candidate appeared, and no almost-septuple appeared. The cross-scan in `REPORT.json`
covered all 1,799 records together with `known.py`.

| run | generator | sextuples | CPU min | note |
|---|---|---|---|---|
| `dkms` | (a) DKMS family T(t), certified-rank settings (max effort 3, isogeny search) | 201 | 9.85 | includes all 10 known family sextuples |
| `dkms_fast` | (a) with `--max-effort 1 --no-isogeny-search` | 304 | 2.29 | 185 in common with `dkms` |
| `order3` | (c) irregular order-3 hubs from Kubert Z/2×Z/6 curves | 1,294 | 9.69 | 647 hubs, none known |
| `gibbs` | (b) regular quintuples + certified engine (B = 100) + regular closure | 0 | 7.60 | 529 certified empty censuses in `gibbs.units.jsonl` |
| `gibbs_coset` | (b), coset variant | 0 | 3.40 | 101 certified empty censuses: 56 over irregular quadruples, 36 repeating `gibbs` quintuples, 9 with a zero square (GENERATORS_README §5) |

Files per run `<name>`:
* `.jsonl`: the seeds;
* `.units.jsonl`: the unit ledger;
* `.pairs.jsonl`: almost-septuples (empty for every run, so no such file was written);
* `.state.json`: the resume state (a cache; its counters are rebuilt from the files at every start);
* `.runs.jsonl`: the invocations, with the commit and code SHA-256. The stored runs have one
  line each, written at the end. Since the review fixes, every invocation writes a `start` line
  before any work and an `end` line at exit, and every unit line carries its `run_id`;
* `.lock`: the run lock, created by any new invocation and ignored by `.gitignore`;
* `.log`: the console log.

Also here:
* `REPORT.json`: yields, overlaps and the cross-scan;
* `AUDIT.json`: the per-file verifier verdicts and SHA-256;
* `reproduce_prefix.py` and `reproduce_prefix.log`: a prefix of every run re-run with the current
  code, which gives identical seed files and unit lines. The log has two rounds: before and after
  the review fixes of 2026-09-25;
* `SHA256SUMS`.

Commands (from the repository root; each `run` resumes where it stopped):

```
nice -n 5 python3 -u -m src.p02.generators run dkms   --budget-seconds 840 --unit-timeout 120 > results/P02/seeds/dkms.log
nice -n 5 python3 -u -m src.p02.generators run dkms --name dkms_fast --max-effort 1 --no-isogeny-search --budget-seconds 180 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run order3 --budget-seconds 840 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs  --budget-seconds 600 --unit-timeout 120
nice -n 5 python3 -u -m src.p02.generators run gibbs --name gibbs_coset --quad-mode coset --budget-seconds 300 --unit-timeout 120
python3 -m src.p02.generators report --json results/P02/seeds/REPORT.json > /dev/null
python3 -m src.p02.generators audit > results/P02/seeds/AUDIT.json
nice -n 5 python3 -u results/P02/seeds/reproduce_prefix.py >> results/P02/seeds/reproduce_prefix.log
```
