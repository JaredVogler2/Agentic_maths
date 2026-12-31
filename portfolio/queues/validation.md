[Study 02](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for waiting-time bounds

The project reran **8 of 8 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/queues/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py queues
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Enumerate the distribution of the waiting time for each interarrival law by propagating integer probability weights. Compare second moments for forty steps.

```text
second moment exceeds reference at steps 6 to 25 of 40, peak excess 0.2958%
```

## Coverage

Begin with queue_horizons and queue_shift. Then check the equal-cap construction with queue_joint. These use exact integers and rational inequalities.

The finite layer covers 600 horizons and 32 integer orders. The strip proof has 8,640 coefficient comparisons. The other checks include 2,642 tests of inequality (Q4), 1,152 sensitivity identities and a separate stationary tail argument.

| Program | Evidence | Replay |
| --- | --- | --- |
| [queues](scripts/queues.py) | [queues.txt](evidence/queues.txt) | Passed |
| [stationary](scripts/stationary.py) | [stationary.txt](evidence/stationary.txt) | Passed |
| [queue_split](scripts/queue_split.py) | [queue_split.txt](evidence/queue_split.txt) | Passed |
| [queue_cutoff](scripts/queue_cutoff.py) | [queue_cutoff.txt](evidence/queue_cutoff.txt) | Passed |
| [queue_horizons](scripts/queue_horizons.py) | [queue_horizons.txt](evidence/queue_horizons.txt) | Passed |
| [queue_shift](scripts/queue_shift.py) | [queue_shift.txt](evidence/queue_shift.txt) | Passed |
| [queue_joint](scripts/queue_joint.py) | [queue_joint.txt](evidence/queue_joint.txt) | Passed |
| [queue_returns](scripts/queue_returns.py) | [queue_returns.txt](evidence/queue_returns.txt) | Passed |

## Independent review

Check that (Q4) survives coefficient substitution, that the cutoff is uniform over competitors and that the projected-label coupling in (Q6) preserves the required conditional means. Compare (10)–(12) with the two separate changes in 5D.

The forty-step calculation does not control later horizons. A separate tail argument is needed. Claims about the mean and the other moments have different hypotheses.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
