[Study 04](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for markov-modulated queues

The project reran **8 of 8 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/modulation/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py modulation
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Check the sign of the second-order coefficient difference for the 3,499-state construction with Erlang shape 19. The margin is especially small.

```text
3,499-state construction at shape 19, coefficient increase 4.9705e-13
```

## Coverage

Check the signed density bound, the gamma cutoff, the normal-chain table and the 2,990-state certificate. The first computation on the normal sector uses 3,006 intervals. A second polynomial calculation checks 24 boundaries on 835 intervals. A separate search reproduces all 46 reversals.

The matrix retest has 5,586 comparisons. At shape 19 and 3,499 states, the second-order gap at the specified speed pair exceeds 497 times ten to the power minus fifteen. This small margin makes exact checks essential.

| Program | Evidence | Replay |
| --- | --- | --- |
| [modulation](scripts/modulation.py) | [modulation.txt](evidence/modulation.txt) | Passed |
| [modulation_check](scripts/modulation_check.py) | [modulation_check.txt](evidence/modulation_check.txt) | Passed |
| [modulation_twenty](scripts/modulation_twenty.py) | [modulation_twenty.txt](evidence/modulation_twenty.txt) | Passed |
| [sector_recheck](scripts/sector_recheck.py) | [sector_recheck.txt](evidence/sector_recheck.txt) | Passed |
| [gamma_shape](scripts/gamma_shape.py) | [gamma_shape.txt](evidence/gamma_shape.txt) | Passed |
| [erlang_normal](scripts/erlang_normal.py) | [erlang_normal.txt](evidence/erlang_normal.txt) | Passed |
| [erlang_recheck](scripts/erlang_recheck.py) | [erlang_recheck.txt](evidence/erlang_recheck.txt) | Passed |
| [erlang_sector](scripts/erlang_sector.py) | [erlang_sector.txt](evidence/erlang_sector.txt) | Passed |

## Independent review

Derive the density identity (M2) and test the gamma tangency independently. Audit the scale-mixture step, the stationary adjoint and both infinite tails. A negative density by itself does not demonstrate reversal.

The thresholds for normal generators do not settle the general minimum. The unrestricted ranges left open are 21–24 and 2,991–3,499 respectively.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
