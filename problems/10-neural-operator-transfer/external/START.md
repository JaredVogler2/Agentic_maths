# Review request · Randomized model selection

**28 December 2026 · External review draft**
[Manuscript](../selection.pdf) · [LaTeX](../selection.tex) · [Joint-score audit](../POLYTOPES.md) · [Reproduction guide](../REVIEW.md) · [Sources](../SOURCES.md) · [Fillable report](REPORT.pdf)

We invite a specialist in robust optimization, minimax regret or benchmark evaluation to challenge the finite reduction and the endpoint threshold. The decision maker commits to a distribution over models. A single draw is hidden when the system is selected. The competing fixed model can depend on the whole realized table. Both choices are scored on that same table by their largest expected performance ratio across systems.

## Where a counterexample would matter

| Item | Specific question |
|---|---|
| Theorem 1, pp. 2–3 | Check clipping at ties and degenerate intervals. Can a second candidate be needed in both directions for one pair of columns? |
| Propositions 2–3, pp. 3–4 | Do two extreme tables suffice with two models for every policy? Can three models invalidate endpoint testing even with unchanged within-system rankings? |
| Theorem 4, pp. 4–5 | Does scaling remain reversible on a lower-dimensional feasible set? Check feasible blocks, dual signs and independence across systems. |
| Section 5, pp. 5–7 | Are both choices evaluated on the same table? Can the sign reversal be explained by a transcription or unit error? How should the absence of repeated measurements limit interpretation? |
| Section 6, pp. 7–8 | Does prior work on relative regret cover this objective with two separate maxima and changing denominators? |

**Suggested independent check.** Derive the value for the two-row segment on page 5 and then for its enclosing box. The raw marginal ranges are identical. Check the three adverse payoff rows and dual weights before reading the computational audit. The second check uses cut edges in a product of two polytopes and exact fractions.

## Offline replay

From the extracted study root use Bash, Python 3.12 with assertions enabled, GNU diff and sha256sum. For the full replay the reference environment used NumPy 2.3.5 and SciPy 1.17.0. Both commands verify the checksums in the supplied ZIP.

```bash
bash external/replay.sh --core
# Or include numerical checks and the exact two-system polytope test
bash external/replay.sh
```

The core run checks 512 complete endpoint tables of a small example, all 17 certificates for the full panel and 1,200 synthetic cases. The full run also checks 1,270 adversary programs, 5,120 endpoint row vectors, 40 exact joint-score examples and 16 full-box optimizations. The [source comparison](../REVIEW.md) separately verifies the extract against the original leaderboard and paper. Only that optional step needs a download. All 100 scores are real-test RMSEs. Transfer to new systems and estimation of actual measurement errors remain open.

## Returning a review

Please send a saved report or plain comments privately to the requester. Give the page, equation, inputs and expected result for a discrepancy. Identify any closely related theorem and mention what you reproduced personally. Please disclose relevant interests. The form contains no automatic submission facility.

AI agents developed the analysis, code and draft. All prior checks were internal. The [earlier public manuscript](https://github.com/JaredVogler2/Agentic_maths/blob/2c9e44a039762f3330596677f31278f46bf6685f/problems/10-neural-operator-transfer/selection.pdf) predates the joint-score audit. The project is public and reviewer identities are not blinded by the packet. Human authorship, priority assessment and journal approval remain open.
