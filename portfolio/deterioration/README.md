[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 06 · Deteriorating jobs

# When is a simple scheduling rule exact?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/deterioration/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

A job begun at time t takes 1 + αt. On a single machine starting at zero, suppose the multipliers 1 + α are distinct. If removing the largest leaves an arithmetic progression with minimum at least two, the draft proposes optimality of Algorithm P at every positive spacing.

**Scope.** Irregular inputs can break the rule. The extension in Note 17C assigns nonunit constants to positions, a different model from job-specific intercepts.

## Where to start

Start with the exchange argument in Note 17. Test small spacings and reversal of the suffix. Check the interpretation of position costs before using Note 17C.

The [exact checks](scripts/deterioration_check.py) address ordering. The [slot model](scripts/schedule_slots.py) treats a separate question about position-dependent constants.

## Reproduce a result

Enumerate all 5,040 orders for each of two seven-job sets. Check a regular case and measure the one-unit loss on the irregular control. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
regular optimum 1464624, irregular rule 122,850 versus optimum 122,849
```

The [validation record](validation.md) gives the full commands and maps each test to its evidence. The project reran 5 checks for this study. Independent proof review and the assessment of priority remain open.

| Material | Use |
| --- | --- |
| [Verification scripts](scripts/) and [saved evidence](evidence/) | Inspect the individual checks and reproduce the recorded results. |
| [Editable paper](source/) | Rebuild the PDF from its LaTeX source and supplied figures. |
| [Prior work](SOURCES.md) and [source revisions](data/provenance.tsv) | Compare the candidate contribution with its starting point. |
| [Research contributions](AUTHORSHIP.md) and [citation](CITATION.cff) | Identify the project, AI assistance and version. |
| [Integrity manifest](SHA256SUMS) | Check the extracted files before editing. |

Academic collaborators are invited to test the argument and consider leading its development through publication. Please identify the strongest objection or the closest earlier result when responding.
