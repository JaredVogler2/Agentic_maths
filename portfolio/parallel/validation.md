[Study 03](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for parallel-system reliability

The project reran **3 of 3 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/parallel/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py parallel
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Compute the logarithmic slopes of the maximum densities by exact arithmetic and check the sign of their difference at the designated times.

```text
negative log-ratio slopes for 21 and 34 components, equal total hazard for 34
```

## Coverage

Differentiate the product distribution directly and cross-multiply densities at two distinct times using exact arithmetic. Cover generation and verification are separate.

The witnesses have 21 and 34 components. The lower-bound verifier checks all 2,390 boxes, with 4,780 endpoint computations and 1,424 finite cells per endpoint, plus tails.

| Program | Evidence | Replay |
| --- | --- | --- |
| [parallel](scripts/parallel.py) | [parallel.txt](evidence/parallel.txt) | Passed |
| [parallel_cover](scripts/parallel_cover.py) | [parallel_cover.txt](evidence/parallel_cover.txt) | Passed |
| [parallel_check](scripts/parallel_check.py) | [parallel_check.txt](evidence/parallel_check.txt) | Passed |

## Independent review

Use the paper's definition to reconstruct both the cone and density ratio. Recheck the count L when the direction sum is zero. Try to defeat the bound at adjacent cells near the minimum slack.

One valid example can disprove the general implication. The proposed minimal sizes require a separate computer-assisted lower bound over real rates.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
