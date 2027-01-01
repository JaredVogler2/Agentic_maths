# Reproducibility guide · Study 18

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/gates/study.zip)

## Claim for review

How much can a service rule change the apparent winner when a benchmark omits links between task outcomes and quality ratings?

The maximum lead under monotone credit rules has a sharp matching formula. With one ordered measure an adverse pairing of outcomes and ratings works for every rule. For a fixed binary gate only four groups are needed to preserve a given lower bound.

**Example.** Gemini Live 1 trailed GPT Live 1.2 by three task successes in December 2026. Requiring an Interaction pass puts it ahead by 73 to 279 under every allowed pairing. On just the 732 tasks both completed, its lead is 24 to 322.

## Evidence and scope

Two text comparisons and two pairs of 2026 voice submissions. December refers to the submitted packages. The online simulator, grading and configuration were not held identical. The uncertainty interval allows arbitrary within-cell pairings given the available summaries.

Independent checks cover 16 voice curves and 216 cell-level comparisons on shared successes. The replay includes 17,496 small paired cases and 32,054 rank and task label cases. Ignoring nonresponse, the sharp penalty cap threshold for unscored Generation is 8/61 for one rule to lead in both comparisons.

Requiring Generation too removes the guarantee on shared successes. Run conditions differ and October gives no Interaction guarantee. The third-attempt study shares 4,400 of the 5,700 scores here, including all 3,100 analyzed voice calls.

Studies 17 and 18 share 1,300 text records and 3,100 voice scores. The 13,783 and 5,700 audited records give 15,083 distinct scores after subtracting the 4,400 in common. Of these, 80 mobile scores only check a published aggregate. The studies address different questions on overlapping data.

## Reproduce the calculations

Extract the ZIP and enter its study directory. Python 3.12.14 was used with assertions enabled. Both checks use the Python standard library. Optional source reconstruction and plotting may require other software as specified in the study guide.

```sh
python -B quickcheck.py
python -B replay.py
```

Compare the [short output](checks/quickcheck.txt) and [full output](evidence/replay.txt). The project ran both in fresh copies and checked that the files were unchanged. Exact rational decisions, floating-point illustrations and proof arguments have distinct roles. A successful run tests the supplied instances and implementation. It cannot establish an unrestricted proof or novelty.

On systems with GNU Coreutils, the following checks every file in the extracted directory against its recorded SHA-256 digest, apart from the manifest itself.

```sh
sha256sum -c SHA256SUMS
```

The [manuscript](paper.md) and [editable LaTeX](paper.tex) accompany the PDF. To rebuild the typeset manuscript locally, compile the LaTeX twice with XeLaTeX from the study folder. The edition uses Noto Serif, Noto Sans, Latin Modern Math and DejaVu Sans Mono.

## Open research questions

1. **Try to disprove the result.** Rebuild the two December marginal tables by cell, checking which ratings are unknown. Drop the nonresponse flag and then the telecom domain. Compare with the October common-cell control.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Preselect the gate and response-time definition. Repeat on matched infrastructure and validate the interval against a blinded join of quality and outcomes. Run a separate experiment to measure behavior under actual hard caps.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
