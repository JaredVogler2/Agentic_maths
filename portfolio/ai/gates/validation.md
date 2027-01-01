# Reproducibility guide · Study 18

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/gates/study.zip)

## Claim for review

How much successful work must a common scoring rule discard to change which agent leads?

A matching formula gives the largest lead under monotone rules. A second calculation bounds how many baseline successes can retain credit, with sharp finite-list bounds and a four-resource hardness construction.

**Example.** On 1,700 VLA-Arena slots, the fine-tune trails GPT-6 Astra by 224 successes. A four-call cap tied 3–3 on held-out states. On all slots, a monotone rule on calls and steps can keep at most 315.02 of 1,201 baseline successes on average while putting the fine-tune ahead by one.

## Evidence and scope

The VLA-Arena analysis scores 5,100 recorded simulator episodes from November 2026. A cap applied after a run leaves the recorded behavior unchanged. The retention bound uses the full panel and was added after the planned comparison. Two text comparisons and two pairs of 2026 voice submissions. December refers to the submitted packages. The online simulator, grading and configuration were not held identical. The uncertainty interval allows arbitrary within-cell pairings given the available summaries.

Two reads of 18 simulation files and 10,373 score-table checks. A separate December voice comparison reverses by 73 to 279 with an Interaction gate across all allowed pairings and rating completions.

These caps score saved decisions. Live behavior could change. The systems had different deployment conditions. Study 17 shares 4,400 of the 10,800 scores here, including all 3,100 voice trials.

Studies 17 and 18 share 1,300 text records and 3,100 voice scores. The 13,783 and 10,800 audited records give 20,183 distinct scores after subtracting the 4,400 in common. Of these, 80 mobile scores only check a published aggregate. The studies address different questions on overlapping data.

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

1. **Try to disprove the result.** Check why a four-call cap ties on the held-out states. Rebuild the retained-credit frontier at a one-credit lead from the paired simulator records. For voice, remove the nonresponse flag or the telecom domain and recompute the bounds.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Pick a minimum service level and a cap before running new tasks. Match the tool definitions and infrastructure. Compare retrospective credit with behavior under the actual cap. For voice, check the bounds against a blinded join of outcomes and ratings.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
