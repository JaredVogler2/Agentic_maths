[Study 05](README.md) · [Working paper](paper.pdf) · [Sensitivity supplement](supplement.pdf) · [One-page summary](validation.pdf)

# Computational checks for component importance

The project reran **4 of 4 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/runs/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py runs
python -B sensitivity/verify.py
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

For run length 33, compare positions 1,057 and 1,059 at system length 2,119 using exact counts. Preserve integer precision until the subtraction.

```text
run length 33, reversal at length 2119 between positions 1057 and 1059
```

## Coverage

Use two integer formulas for onset, then two ways of computing the fixed-count polynomials and their finite differences.

For k=16 through 255 the table has 240 rows. The first offset is 7 for k at least 33. A separate recurrence checks 595,300 earlier comparisons through k=40. For the all-reliability extension the two implementations agree on all six regions and four exceptional polynomials.

| Program | Evidence | Replay |
| --- | --- | --- |
| [runs](scripts/runs.py) | [runs.csv](evidence/runs.csv) | Passed |
| [pre_onset](scripts/pre_onset.py) | [pre_onset.txt](evidence/pre_onset.txt) | Passed |
| [run_layers](scripts/run_layers.py) | [run_layers.txt](evidence/run_layers.txt) | Passed |
| [run_recheck](scripts/run_recheck.py) | [run_recheck.txt](evidence/run_recheck.txt) | Passed |

The [supplement verifier](sensitivity/verify.py) recomputes the two programs’ transcripts and compares exact vectors for small cases and fingerprints at k = 33, 34, 40 and 64. It also tests the three rounded radii and six signs. See the [supplement transcript](sensitivity/verify.txt). These checks are additional to the main study count.

## Independent review

Check Ireland §7 against the quantifiers. Recalculate the contour cutoff, the degree on the boundary s+d=k and the fourth-block remainder. Check one failure-set comparison by hand.

The gap at k = 33 is about 3.52 × 10⁻³²⁴. Exact arithmetic matters. The ranking difference alone offers no evidence of a useful physical gain.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
