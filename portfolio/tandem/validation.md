[Study 09](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for tandem queues

The project reran **3 of 3 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/tandem/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py tandem
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

For routing probability 1/2, solve the clearing recursions and verify both sequences of strict preferences with the opposite queue held at one.

```text
station choices 1, 2, 1 along both axes in the clearing model at p=1/2
```

## Coverage

Recompute the clearing comparisons and the full-state residual bounds. The exact replay uses the saved tables. Regenerate proposals separately with tandem_policy.py from a working copy.

Besides the two families at 501 rational probabilities each, 6B checks all positive routing probabilities by coefficient signs and performs 6,012 rational comparisons. The two cutoffs yield compatible infinite-state cost bounds.

| Program | Evidence | Replay |
| --- | --- | --- |
| [tandem](scripts/tandem.py) | [tandem.txt](evidence/tandem.txt) | Passed |
| [tandem_both](scripts/tandem_both.py) | [tandem_both.txt](evidence/tandem_both.txt) | Passed |
| [tandem_check](scripts/tandem_check.py) | [tandem_check.txt](evidence/tandem_check.txt) | Passed |

The verifier uses the stored [bias table](evidence/tandem_bias.json). The separate policy generator is optional.

## Independent review

Check the difference between a single action and a stationary decision. Challenge the tail estimate with the full transition rates, including arrivals beyond the finite table.

The model permits preemption and abandonment in service. The clearing example and the separate positive-arrival average-cost calculation have different proof obligations.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
