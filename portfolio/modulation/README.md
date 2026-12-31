[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 04 · Markov-modulated queues

# When can faster switching raise workload?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/modulation/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

In sufficiently light traffic at two fixed speeds, the proposed lower bound is 21 states. For generators normal in the stationary inner product, the proposed minimum is 24 for deterministic service and 3,499 for 19-stage Erlang service.

**Scope.** The thresholds for normal generators do not settle the general minimum. The unrestricted ranges left open are 21–24 and 2,991–3,499 respectively.

## Where to start

Start with the assumptions on page 2. Reconstruct (M2) on page 4 for a nonnormal generator, including the stationary adjoint and tail control.

The [normal-generator table](evidence/erlang_normal.txt) separates the service shapes. The [second computation](scripts/erlang_recheck.py) checks the boundary cases.

## Reproduce a result

Check the sign of the second-order coefficient difference for the 3,499-state construction with Erlang shape 19. The margin is especially small. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
3,499-state construction at shape 19, coefficient increase 4.9705e-13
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
