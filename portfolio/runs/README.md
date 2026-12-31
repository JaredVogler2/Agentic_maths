[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 05 · Component importance

# Where does component importance first reverse?

**[Read the paper](paper.pdf) · [Sensitivity supplement](supplement.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/runs/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

For independent fair components in a linear system that fails on a run of k failures, Note 7 proposes 2k(k−1)+7 as the first length of failure of the specified first-half ordering for k ≥ 33. The supplement studies sensitivity to changes in the success probabilities.

**Scope.** The gap at k = 33 is about 3.52 × 10⁻³²⁴. Exact arithmetic matters. The ranking difference alone offers no evidence of a useful physical gain.

## Where to start

On page 2 check the restrictions on the two positions. The supplement separates all-site perturbations, changes away from the pair and changes confined to the pair.

The [four-page sensitivity supplement](supplement.pdf) has its own [proof source, code and replication guide](sensitivity/). It holds the system length fixed while varying component reliabilities.

## Reproduce a result

For run length 33, compare positions 1,057 and 1,059 at system length 2,119 using exact counts. Preserve integer precision until the subtraction. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
run length 33, reversal at length 2119 between positions 1057 and 1059
```

The [validation record](validation.md) gives the full commands and maps each test to its evidence. The project reran 4 checks for this study. Independent proof review and the assessment of priority remain open.

| Material | Use |
| --- | --- |
| [Verification scripts](scripts/) and [saved evidence](evidence/) | Inspect the individual checks and reproduce the recorded results. |
| [Editable paper](source/) | Rebuild the PDF from its LaTeX source and supplied figures. |
| [Prior work](SOURCES.md) and [source revisions](data/provenance.tsv) | Compare the candidate contribution with its starting point. |
| [Research contributions](AUTHORSHIP.md) and [citation](CITATION.cff) | Identify the project, AI assistance and version. |
| [Integrity manifest](SHA256SUMS) | Check the extracted files before editing. |

Academic collaborators are invited to test the argument and consider leading its development through publication. Please identify the strongest objection or the closest earlier result when responding.
