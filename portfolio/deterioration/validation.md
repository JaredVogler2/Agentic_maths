[Study 06](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for deteriorating jobs

The project reran **5 of 5 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/deterioration/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py deterioration
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Enumerate all 5,040 orders for each of two seven-job sets. Check a regular case and measure the one-unit loss on the irregular control.

```text
regular optimum 1464624, irregular rule 122,850 versus optimum 122,849
```

## Coverage

Compare all permutations at small sizes and V-shaped schedules at larger sizes.

The exact checks cover 1,636,440 permutations and 1,048,572 V-shaped orders modulo reflection. On an irregular sequence Algorithm P costs 122,850 against 122,849. The two-key, tree and slot tests cover 198, 52 and 60 comparisons. All satisfy the proposed bounds, including 62, 12 and 25 suboptimal outputs respectively.

| Program | Evidence | Replay |
| --- | --- | --- |
| [deterioration](scripts/deterioration.py) | [deterioration.txt](evidence/deterioration.txt) | Passed |
| [deterioration_check](scripts/deterioration_check.py) | [deterioration_check.txt](evidence/deterioration_check.txt) | Passed |
| [schedule_trim](scripts/schedule_trim.py) | [schedule_trim.txt](evidence/schedule_trim.txt) | Passed |
| [schedule_tree](scripts/schedule_tree.py) | [schedule_tree.txt](evidence/schedule_tree.txt) | Passed |
| [schedule_slots](scripts/schedule_slots.py) | [schedule_slots.txt](evidence/schedule_slots.txt) | Passed |

The [larger stress-test output](evidence/schedule_stress.txt) is provided for context and excluded from the default check count.

## Independent review

Check the small-step proof, the effect of trimming many blocks at once and the interpretation of the unequal constants in the 2010 question.

Irregular inputs can break the rule. The extension in Note 17C assigns nonunit constants to positions, a different model from job-specific intercepts.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
