[Study 08](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for processor sharing

The project reran **8 of 8 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/sharing/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py sharing
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Compute exact mean sojourn times for the proposed four weights. Reduce only the leading weight by one and check the violated deadline.

```text
weights (41556693,108850,356,1) pass, reducing just the first by one fails
```

## Coverage

Start with weight_integer and weight_audit for the finite design. The ordered comparison in 14A is a replication.

Two implementations check seven exact designs. The three-class switch at a cap of 133 has a separate symbolic check. Seven searches also check minima with an irrational target.

| Program | Evidence | Replay |
| --- | --- | --- |
| [sharing](scripts/sharing.py) | [sharing.txt](evidence/sharing.txt) | Passed |
| [sharing_chain](scripts/sharing_chain.py) | [sharing_chain.txt](evidence/sharing_chain.txt) | Passed |
| [weight_range](scripts/weight_range.py) | [weight_range.txt](evidence/weight_range.txt) | Passed |
| [weight_fit](scripts/weight_fit.py) | [weight_fit.txt](evidence/weight_fit.txt) | Passed |
| [weight_integer](scripts/weight_integer.py) | [weight_integer.txt](evidence/weight_integer.txt) | Passed |
| [weight_audit](scripts/weight_audit.py) | [weight_audit.txt](evidence/weight_audit.txt) | Passed |
| [weight_spectrum](scripts/weight_spectrum.py) | [weight_spectrum.txt](evidence/weight_spectrum.txt) | Passed |
| [weight_lattice](scripts/weight_lattice.py) | [weight_lattice.txt](evidence/weight_lattice.txt) | Passed |

## Independent review

Check the magnitude and sign of the derivative integrals, then challenge the rounding argument across the last two levels. Verify the original meaning of a DPS weight.

This is the ideal discriminatory processor-sharing model. Packet rounding and other hardware constraints need separate analysis. A one-unit local failure alone does not prove global minimality.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
