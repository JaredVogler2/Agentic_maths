[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 03 · Parallel-system reliability

# How many components break a reliability comparison?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/parallel/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

Note 13 proposes counterexamples to Wang and Cheng’s conjecture (2) for maxima of independent exponential lifetimes. The two integer-rate constructions use 21 components, or 34 with a constraint of equal total hazard.

**Scope.** One valid example can disprove the general implication. The proposed minimal sizes require a separate computer-assisted lower bound over real rates.

## Where to start

On page 2, check the direction of the rate increment and the orientation of the density ratio. Reproduce the two signs before inspecting the covering argument.

The [cover generator](scripts/parallel_cover.py) and [cover verifier](scripts/parallel_check.py) are separate. The counterexamples can be checked without the coverage calculation.

## Reproduce a result

Compute the logarithmic slopes of the maximum densities by exact arithmetic and check the sign of their difference at the designated times. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
negative log-ratio slopes for 21 and 34 components, equal total hazard for 34
```

The [validation record](validation.md) gives the full commands and maps each test to its evidence. The project reran 3 checks for this study. Independent proof review and the assessment of priority remain open.

| Material | Use |
| --- | --- |
| [Verification scripts](scripts/) and [saved evidence](evidence/) | Inspect the individual checks and reproduce the recorded results. |
| [Editable paper](source/) | Rebuild the PDF from its LaTeX source and supplied figures. |
| [Prior work](SOURCES.md) and [source revisions](data/provenance.tsv) | Compare the candidate contribution with its starting point. |
| [Research contributions](AUTHORSHIP.md) and [citation](CITATION.cff) | Identify the project, AI assistance and version. |
| [Integrity manifest](SHA256SUMS) | Check the extracted files before editing. |

Academic collaborators are invited to test the argument and consider leading its development through publication. Please identify the strongest objection or the closest earlier result when responding.
