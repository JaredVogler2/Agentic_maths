[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 08 · Processor sharing

# What does strict priority cost in integer weights?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/sharing/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

Four Poisson arrival streams each have rate 1/8 and unit-mean exponential service. Allow each class 0.001 additional units of mean sojourn time above its strict-priority value. The proposed least possible maximum positive integer weight is 41,556,693, requiring 26 unsigned bits.

**Scope.** This is the ideal discriminatory processor-sharing model. Packet rounding and other hardware constraints need separate analysis. A one-unit local failure alone does not prove global minimality.

## Where to start

Read Note 14C on page 9. Check why increasing a violating class’s weight cannot skip a smaller feasible integer vector.

The [integer search](scripts/weight_integer.py) and [second computation](scripts/weight_audit.py) cover the discrete design separately from the asymptotic result.

## Reproduce a result

Compute exact mean sojourn times for the proposed four weights. Reduce only the leading weight by one and check the violated deadline. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
weights (41556693,108850,356,1) pass, reducing just the first by one fails
```

The [validation record](validation.md) gives the full commands and maps each test to its evidence. The project reran 8 checks for this study. Independent proof review and the assessment of priority remain open.

| Material | Use |
| --- | --- |
| [Verification scripts](scripts/) and [saved evidence](evidence/) | Inspect the individual checks and reproduce the recorded results. |
| [Editable paper](source/) | Rebuild the PDF from its LaTeX source and supplied figures. |
| [Prior work](SOURCES.md) and [source revisions](data/provenance.tsv) | Compare the candidate contribution with its starting point. |
| [Research contributions](AUTHORSHIP.md) and [citation](CITATION.cff) | Identify the project, AI assistance and version. |
| [Integrity manifest](SHA256SUMS) | Check the extracted files before editing. |

Academic collaborators are invited to test the argument and consider leading its development through publication. Please identify the strongest objection or the closest earlier result when responding.
