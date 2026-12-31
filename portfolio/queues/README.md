[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 02 · Waiting-time bounds

# A delay bound can fail in the middle of a run

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/queues/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

Start a GI/GI/1 queue empty, keep the service law fixed and compare two interarrival distributions with equal first and second moments. The proposed second-moment comparison for waiting times fails precisely at steps 6 through 25, with its largest excess at step 11.

**Scope.** The forty-step calculation does not control later horizons. A separate tail argument is needed. Claims about the mean and the other moments have different hypotheses.

## Where to start

Read Note 4 on page 2 and its rational certificates. For the joint comparison, check the two changes of input law in Note 5D separately.

The [finite-horizon computation](scripts/queue_horizons.py) and [joint-input test](scripts/queue_joint.py) address different parts of the argument.

## Reproduce a result

Enumerate the distribution of the waiting time for each interarrival law by propagating integer probability weights. Compare second moments for forty steps. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
second moment exceeds reference at steps 6 to 25 of 40, peak excess 0.2958%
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
