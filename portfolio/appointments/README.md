[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 07 · Appointment schedules

# When should the last two clients swap?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/appointments/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

Three clients have equal mean service times and different distributions. With each sequence’s appointment gaps reoptimized, the proposed unique switch from CAB to CBA lies between idle-to-waiting cost ratios 4.0083627640 and 4.0083627642.

**Scope.** This is a specified service model and cost function. A comparison of rounded schedules at one price is only a check on that example. Overtime costs can change the objective.

## Where to start

Read Note 16B on page 8. Reconstruct the mixture for B and check that every candidate sequence has its own optimized gaps.

The schedules in the quick example are rounded. The [interval calculation](scripts/appointment_path_check.py) checks the saved certificates for the switching argument.

## Reproduce a result

Compare the six rounded schedules at an idle-to-waiting cost ratio of nine. The full argument treats all positive cost ratios and reoptimizes the appointments. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
among six rounded schedules at price ratio 9, CBA costs 2.28018 and CAB 2.30010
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
