# Red team 2026-10-03c: PS-L038 (FST baseline, mutations, literature, Ezra-Garbuz)

Independent red-team agent, run 2026-10-04 UTC (round "2026-10-03c"). No project code was imported. Code and outputs
are in `red_team/rt_2026-10-03c/`. Runs took about 25 s CPU on 1 core.

## Method
- Re-downloaded FST arXiv:2104.04977v2 (sha256 9498f46d..., identical to the hash in REPRODUCTION.md). Re-transcribed
  the R/C/U matrices for §2 (goods) and §6 (chores) from pdftotext output. They match `instances_fst.json` entry for entry.
- New verifier `rt_verify.py`: vectorised numpy over a base-3 digit table of all 3^9 assignments (einsum for bundle
  sums), with exact ratios from integer scaling by lcm(MMS). This is a different algorithm and library from
  mms_exact.py (itertools + Fraction) and mms_sa.c.
- Exhaustive mutation scan: all 108 single-entry ±1/±2 mutations per instance.
- Compiled and ran `mms_sa.c` with 0 s of annealing on the FST seeds. Re-evaluated the 5 annealing `.out` final instances.
- Re-downloaded Ezra-Garbuz arXiv:2609.15085v1 as a PDF and read the text in full (grep plus §3, §5 and App. B).
  Re-verified both 4-agent instances (`rt_eg4.py`, 4^11 allocations).
- Literature: arXiv API, newest 40 abstracts matching "maximin share" (to 2026-09-29), flagged for three agents,
  39/40, 44/43, negative example or impossibility. Two WebSearch queries. Read the IJCAI-25 hit in full text.

## Verdicts
| # | claim | verdict | evidence |
|---|---|---|---|
| 1 | FST goods: MMS 40 x3, best 39/40; chores: MMS 43 x3, best 44/43 | SURVIVES | `rt_verify.out`: goods MMS [40,40,40] best 39/40; chores [43,43,43] best 44/43. Matrices re-transcribed from the PDF match the JSON. The C evaluator also gives 39/40 and 44/43. |
| 2 | 12 random ±1/±2 single-entry mutations all give ratio exactly 1 | SURVIVES_WITH_CORRECTIONS | Replaying the RNG gives 12 distinct mutations, and all are consistent with the red-team scan. The scan is stronger: all 216 single-entry mutations admit an MMS allocation, but 8 chores mutations give 42/43, not 1. The correction is to the accompanying "14/14 negative controls" count: the 2 "wrong-claim" controls are a tautological assert and never test the verifier, so 12 are substantive. |
| 3 | No FST citer or recent arXiv paper reports an n=3 gap > 1/40 or > 1/43 | SURVIVES (search level) | The newest 40 "maximin share" arXiv abstracts (a broader query than the folder's) contain nothing on δ3. 2609.15841 is about complexity, 2609.10493 and 2609.08954 about PMMS, 2608.10397 about EFX-or-MMS with submodular valuations, and IJCAI-25 Christodoulou et al. about subadditive valuations. Theses and author pages are still unchecked, as the folder already says. |
| 4 | Ezra-Garbuz do not analyse n = 3 | SURVIVES | Full PDF text: "three" appears only when citing KPW, FST and Feige-Norkin, plus once in an unrelated proof. The constant results are n = 4, m = 11. Both instances re-verified: goods MMS 21 x4, best 20/21; chores MMS 90 x4, best 31/30. |
| 5 | Annealing and MILP null; both failed calibration, so uninformative | SURVIVES_WITH_CORRECTIONS | The 5 .out instances re-evaluate to 39/40 and 44/43, and each is exactly its seed (a scaled FST instance plus zero items). So no instance with 10 or more non-zero items was ever the best one found, which makes "uninformative" accurate. The MILP log reaches 123.4 s at it 8 (with duplicated lines for it 2-4), so "about 6 minutes" is not supported by the log. Annotated in F04. |

## Folder honesty
- The labels are not above the evidence. REPRODUCED_BASELINE at level 2 is justified by F02. OPEN_CONFIRMED_AS_OF_20261003 is search-level and its gaps are disclosed.
- PARK is consistent with K1-K3 and with two methods that failed calibration.
- The open gap "EG full 4-agent table not transcribed (2 of 4 rows)" came from a misreading. Each EG instance has only two distinct valuation rows, each held by two agents. The red team has now transcribed and verified both (SEARCH_LEDGER corrected).

## Corrections applied
1. STATUS.md, F02, deep_dive.md, opportunity.json and REPRODUCTION.md: "14/14 negative controls" is now 12 substantive plus 2 vacuous.
2. STATUS.md and F01: the EG reading now says the red team re-read the full PDF.
3. F03: added a red-team note (216-mutation scan, the 42/43 cases, the zero-padded seeds).
4. F04: added a note that the 6-minute figure is not in the log, plus the duplicated log lines.
5. work/SEARCH_LEDGER.md: the EG "missing rows" gap is closed and the full tables are recorded.

No label, level or decision changes.
