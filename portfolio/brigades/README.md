[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 01 · Bucket brigades

# When does a production line settle into a cycle?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/brigades/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

The candidate argument applies to a fixed team on a unit line with constant speeds, blocking and instantaneous returns. If the speeds decrease weakly along the line, the reset sequence eventually repeats with a period dividing the team size.

**Scope.** The convention counts simultaneous completions as separate resets. A grid test cannot settle the almost-everywhere claim for the separate mixed-speed case.

## Where to start

Start with Note 2 on page 2. Check what happens to a zero gap when several workers finish together. Note 2C treats the distinct mixed-speed example (1, 2, 1).

The [offline line demonstration](examples/Line-lab.html) is included in the ZIP. Open the extracted HTML file in a browser to compare exact and rounded starts.

## Reproduce a result

For speeds (4, 3, 2, 1), enumerate initial worker positions on grids with denominators up to 12 and identify cycles as sets of ordered positions. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
5 cycles with periods 1, 2, 4, 4, 4 on grids through denominator 12
```

The [validation record](validation.md) gives the full commands and maps each test to its evidence. The project reran 9 checks for this study. Independent proof review and the assessment of priority remain open.

| Material | Use |
| --- | --- |
| [Verification scripts](scripts/) and [saved evidence](evidence/) | Inspect the individual checks and reproduce the recorded results. |
| [Editable paper](source/) | Rebuild the PDF from its LaTeX source and supplied figures. |
| [Prior work](SOURCES.md) and [source revisions](data/provenance.tsv) | Compare the candidate contribution with its starting point. |
| [Research contributions](AUTHORSHIP.md) and [citation](CITATION.cff) | Identify the project, AI assistance and version. |
| [Integrity manifest](SHA256SUMS) | Check the extracted files before editing. |

Academic collaborators are invited to test the argument and consider leading its development through publication. Please identify the strongest objection or the closest earlier result when responding.
