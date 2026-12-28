# Review request · Optimal five-look Bernoulli tests

**28 December 2026 · External review draft**
[Manuscript](../calendars.pdf) · [LaTeX](../calendars.tex) · [Omission proof](../REFEREE_CHECK.md) · [Reproduction guide](../CALENDAR_REVIEW.md) · [Sources](../SOURCES.md) · [Fillable report](REPORT.pdf)

We invite a specialist in sequential analysis or exact discrete optimization to challenge the claim that **every** optimal procedure in each of four settings needs three distinct observation calendars. A calendar is chosen before the first response. Only the final scheduled look can reject. Both error probabilities are bounded by 0.10 after averaging over the initial draw. Conditional error control for individual calendars would change the problem. These are mathematical examples without participant data or a recommendation for clinical use.

## Where a counterexample would matter

| Item | Specific question |
|---|---|
| Sections 2–4, pp. 2–4 | Does the supporting plane exclude every ordered-history test including randomized decisions? Could an optimum use two distinct calendars by splitting a count class? |
| Section 5, pp. 5–6 | Can padding, pruning, integer rounding or an unreachable history remove a genuine tie? Check the exact savings recursion against the downward-rounded exhaustive scan. |
| Sections 6–7, pp. 7–8 | Is the feasibility claim properly separated from the deterministic cumulative cutoff class? Does the first boundary of the open error square actually support a two-calendar optimum? |
| Section 8, p. 9 | Does each changed plane give a simultaneous bound on calendar probabilities? Is equality unique when a required calendar is omitted? The cheapest omission still uses three calendars. |
| Section 9, p. 10 | Do prior admissible-design enumerations already imply this result? How much weight should be given to the tiny penalty for omitting a calendar? |

**Suggested independent check.** Start with the integer pairs in Table 2, without using its printed mixture probabilities. At cap 71, solve for the weights at both error limits, then replace the third row as on page 9. Check the sign of the difference before rounding. The supplement supplies exact comparison fractions.

## Offline replay

Use Bash from the extracted study root. The core run needs Python 3.10 or later with assertions enabled, GNU diff and sha256sum. The full run also needs G++ with C++17 and 128-bit integer support. Both verify the checksums in the supplied ZIP.

```bash
bash external/replay.sh --core
# Or run all checks, including both exhaustive scans
bash external/replay.sh
```

The standalone search accounts for 52,582,655 calendars of lengths one through five using pruning. The full run also visits 48,674,094 five-look calendars for the original objectives and 146,022,282 for the supplementary objectives. These totals count repeated comparisons. A successful run ends with a match message. All manuscript calculations work offline.

## Returning a review

Please return the saved report or plain comments privately to the requester. Identify any unsupported step by page and equation, the smallest counterexample you can provide, and a citation for any earlier equivalent theorem. Mention what you reproduced personally. Please disclose relevant interests. The form contains no automatic submission facility.

AI agents developed the analysis, code and draft. All prior checks were internal. The [earlier public manuscript](https://github.com/JaredVogler2/Agentic_maths/blob/2c9e44a039762f3330596677f31278f46bf6685f/problems/09-five-stage-designs/calendars.pdf) predates Section 8. The project is public and this review is not anonymous. Human authorship, priority assessment and journal approval remain open.
