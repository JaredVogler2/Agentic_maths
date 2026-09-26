# GPT P06 k=3 bijection research

Independent GPT research track for P06. This folder was consolidated from branch `gpt/p06-k3-bijection-search` to avoid conflicts with the primary P06 agent work.

Current status: **not solved**. The strongest finding is an exact recursive boundary reduction for the `d_(2,1)=2` Gog and `c_(3,2)=2` Magog strata, each bijective with the complete `(n-1,3)` family. The complementary residual map remains open.

Contents:
- `research/` — findings, attack log, feasibility assessment, adversarial test gate.
- `experiments/` — executable searches/verification scripts.

The scripts import the existing `src/p06/gogmagog.py` foundation rather than modifying it.
