[Study 01](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for bucket brigades

The project reran **9 of 9 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/brigades/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py brigades
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

For speeds (4, 3, 2, 1), enumerate initial worker positions on grids with denominators up to 12 and identify cycles as sets of ordered positions.

```text
5 cycles with periods 1, 2, 4, 4, 4 on grids through denominator 12
```

## Coverage

Compare the inverse with the physical reset and build the transition matrix. Check 605,308 energy comparisons from 18,044 mixed-speed starts and the special (1,2,1) boundary on 366,141 grid starts. Compare observation windows in examples/Line-lab.html. Test 1,998 varying-speed paths. For 2D compare two exact counts over 3,145,728 paths and check the three error scales.

For speeds (4,3,2,1) find five orbits and a 31-state transient matrix with mean absorption time 3.307861 resets, or 0.751446 units on the clock. Compare 50,000 count simulations and 100,000 clock simulations. Recheck 4,590 mergers on periodic orbits.

| Program | Evidence | Replay |
| --- | --- | --- |
| [brigades](scripts/brigades.py) | [brigades.txt](evidence/brigades.txt) | Passed |
| [transfer](scripts/transfer.py) | [transfer.txt](evidence/transfer.txt) | Passed |
| [mixed](scripts/mixed.py) | [mixed.txt](evidence/mixed.txt) | Passed |
| [brigade_clock](scripts/brigade_clock.py) | [brigade_clock.txt](evidence/brigade_clock.txt) | Passed |
| [critical_line](scripts/critical_line.py) | [critical_line.txt](evidence/critical_line.txt) | Passed |
| [critical_clock](scripts/critical_clock.py) | [critical_clock.txt](evidence/critical_clock.txt) | Passed |
| [critical_robust](scripts/critical_robust.py) | [critical_robust.txt](evidence/critical_robust.txt) | Passed |
| [pace](scripts/pace.py) | [pace.txt](evidence/pace.txt) | Passed |
| [pace_check](scripts/pace_check.py) | [pace_check.txt](evidence/pace_check.txt) | Passed |

## Independent review

Rebuild a simultaneous collision fiber and check the Jacobian. For 2C, derive the excursion length and delay from the physical map. Test the difference between a finite grid and a continuously distributed start.

The convention counts simultaneous completions as separate resets. A grid test cannot settle the almost-everywhere claim for the separate mixed-speed case.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
