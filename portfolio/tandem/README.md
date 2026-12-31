[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 09 · Tandem queues

# A two-stage policy can change direction twice

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/tandem/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

For each fixed routing probability in (0, 1], the proposed construction gives a two-stage system with abandonment. Hold either queue at one customer while increasing the other from one to three. The preferred stations are 1, 2, then 1 in both directions.

**Scope.** The model permits preemption and abandonment in service. The clearing example and the separate positive-arrival average-cost calculation have different proof obligations.

## Where to start

Start with Note 6B on page 4. Check the non-idling and abandonment conventions, then the bound on excursions beyond the finite state table.

The [policy generator](scripts/tandem_policy.py) builds candidate tables. The replay separately checks the stored table and the bounds beyond its cutoff.

## Reproduce a result

For routing probability 1/2, solve the clearing recursions and verify both sequences of strict preferences with the opposite queue held at one. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
station choices 1, 2, 1 along both axes in the clearing model at p=1/2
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
