[All ten studies](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio) · Study 10 · Planar Lipschitz selections

# How much drift can a four-site test miss?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download this study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/rain/study.zip)**

*Jared Vogler research program · 31 December 2026 · AI-assisted working paper for independent review*

## Proposed result

Take a finite metric with the maximum norm in the target plane. The allowed half-plane normals have at least two nonparallel directions, represented by nonnegative pairs (p, q) with either overall sign. Note 9D proposes the sharp factor 1 + sup[2pq/(p² + q²)] over those directions.

**Scope.** The theorem concerns two coordinates. The separate three-channel rainfall illustration uses filtered historical summaries and a tolerance selected after inspecting the curve. It needs held-out data for a field claim.

## Where to start

Begin with Note 9D on page 11. Check the split (C6) on page 12 as the dominant coordinate changes and the endpoint signs in (C7).

The [data credits](SOURCES.md) cover the two filtered ACTRIS Cloudnet tables reused from the AB3 study. The separate rainfall example uses three channels. The sharp-factor argument concerns two.

## Reproduce a result

Check one construction on 102 sites against the proposed lower bound near 1.8. Separate that synthetic calculation from the three-channel field illustration. Run `python quickcheck.py` from the extracted study folder with Python 3.10 or later. This example needs only the standard library.

```text
one 102-site fit passes and the formula gives a full/local lower bound of 1.79999742
```

The [validation record](validation.md) gives the full commands and maps each test to its evidence. The project reran 7 checks for this study. Independent proof review and the assessment of priority remain open.

| Material | Use |
| --- | --- |
| [Verification scripts](scripts/) and [saved evidence](evidence/) | Inspect the individual checks and reproduce the recorded results. |
| [Editable paper](source/) | Rebuild the PDF from its LaTeX source and supplied figures. |
| [Prior work](SOURCES.md) and [source revisions](data/provenance.tsv) | Compare the candidate contribution with its starting point. |
| [Research contributions](AUTHORSHIP.md) and [citation](CITATION.cff) | Identify the project, AI assistance and version. |
| [Integrity manifest](SHA256SUMS) | Check the extracted files before editing. |

Academic collaborators are invited to test the argument and consider leading its development through publication. Please identify the strongest objection or the closest earlier result when responding.
