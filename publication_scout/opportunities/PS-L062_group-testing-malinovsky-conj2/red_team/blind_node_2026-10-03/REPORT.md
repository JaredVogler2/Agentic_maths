<!-- Written by the orchestrator from the subagent's returned report (subagents could not write .md files), 2026-10-03, run claude/jolly-faraday-k2ueab. Text is the agent's, verbatim. -->

# Blind independent replication (Node.js), PS-L062 F01

**Verdict.** The claim checks out exactly, but REPORT.md was not written: the harness blocks subagents from writing report files. OPT = 33126821/5120000, GPTA* = 33135893/5120000, gap = 567/320000. All checks pass, all negative controls are rejected, and none of the four GPTA variants reaches OPT.

## Details

**Independence.** I did not read anything under work/, verification/, findings/ or other red_team/ folders, or any project .py/.c file. The only outside look was a top-level directory listing of the opportunity folder. No web or literature was used. The definitions come only from the task text, so their match to Malinovsky 2020 Def.1 and to Sobel-Groll is UNVERIFIED_FROM_MEMORY.

**How it was computed.** Node 22, exact rationals using BigInt.
- **OPT, main method:** a memoised DP over multisets. A state is the pair of count vectors (how many 3/10 and 3/8 units are in B, how many in D), and a test is a sub-count-vector. It visited 19 F-states (D empty) and 99 G-states.
- **OPT, cross-check:** a separate DP over labelled subsets (bitmasks).
- **GPTA:** a recursion over the remaining order sequence, plus a separate step-by-step simulator run on concrete defect vectors.

**Commands** (run from the output folder, total runtime about 2.5 s; every script exited 0 with 0 FAILs):
- `node main.js > main.out`
- `node tree_verify.js > tree_verify.out`
- `node submultisets.js > submultisets.out`

**(1) Claimed instance, N=7, p = (3/10 x4, 3/8 x3).** All three numbers match the claim exactly.
- OPT = 33126821/5120000 ≈ 6.470082226562. The multiset DP and the bitmask DP agree.
- GPTA* = 33135893/5120000 ≈ 6.471854101562, the minimum over all 5040 orders.
  - 288 of those orders are optimal. With a = 3/10 and b = 3/8, they are the two patterns ababaab and baabaab, times 4!·3! ways of relabelling the units. There are 35 distinct patterns in all.
  - Simulating every one of the 5040 orders on all 128 defect vectors gives the same 33135893/5120000.
- Gap = 567/320000 ≈ 0.001771875.

**(2) Baselines.**
- N=1: OPT = GPTA* = 1.
- N=2: the hand formula OPT = min(2, 2 − q1q2 + min(p1,p2)) holds on 6 instances. For example p = (1/3,1/3) gives 17/9.
- Equal p (Yao-Hwang): for p ∈ {1/3, 3/10, 3/8, 7/20, 8/25} and N = 2..8, OPT = GPTA in all 35 instances, and the bitmask DP agrees for N ≤ 7.
  - For p = 1/3, OPT for N = 2..8 is 17/9, 77/27, 305/81, 1145/243, 4109/729, 14381/2187, 49241/6561.
- Random check: 60 instances with unequal p in [3/10, 3/8] and N = 2..5. In every one the two DPs agree and OPT ≤ GPTA*; OPT = GPTA* in all 60.
- Every proper sub-multiset of the claimed instance (18 of them, up to 4 copies of 3/10 and 3 of 3/8) has OPT = GPTA*. Only the full N=7 case has a gap.

**(3) Range check, exact by squaring.**
- 3/10 ≥ 1−1/√2 because (7/10)² = 49/100 ≤ 1/2.
- 3/8 ≤ (3−√5)/2 because 5 ≤ (9/4)² = 81/16.
- Both values lie strictly inside the range (6 objects checked).

**(4) Explicit optimal tree** (saved as opt_tree.json).
- It has 127 test nodes and 128 leaves. The checker uses only the tree itself.
  - Exhaustive walk over all 128 defect vectors: expected number of tests = 33126821/5120000, 0 misclassified units, at most 13 tests on any path.
  - Replaying the Sobel-Groll state along every path: all 128 root-to-leaf paths are valid nested procedures, with 0 violations.
- Every test in the tree is a pair or a single unit (85 singles, 42 pairs).
- The first tests are {u1,u5}; if positive, {u1}; and so on. Here u1..u4 have p = 3/10 and u5..u7 have p = 3/8.

**(5) GPTA variants**, each minimised over all 5040 orders. None equals OPT.

| Variant | min E | minus OPT |
|---|---|---|
| Returned unit to FRONT, test smaller p (Def.1) | 33135893/5120000 | 567/320000 |
| Returned unit to END, test smaller p | 33212123/5120000 | 42651/2560000 |
| Returned unit to FRONT, test larger p | 33506873/5120000 | 95013/1280000 |
| Returned unit to END, test larger p | 33581663/5120000 | 227421/2560000 |

For each variant, simulation over the 128 vectors reproduces the recursion value on 20 optimal orders.

**Negative controls (§11), all rejected as required:**
- each claimed value shifted by ±1/5120000, and a perturbed gap;
- a tree with one leaf label flipped (1 misclassified vector);
- a tree with a test skipped (1 misclassified vector);
- a non-nested test (2 violations);
- 29/100, 39/100, 1/4 and 2/5, which fall outside the range;
- equal p = 1/2 with N = 4, outside the range, where OPT = 4 but GPTA = 73/16.

**Conclusion.** Within the nested-procedure model as stated in the task, this independently confirms OPT < GPTA*. That is a counterexample to Conjecture 2 only if the stated definitions, including the tie-break and returning the unit to the FRONT, match the paper. I did not check that against the paper.

## Problems and limits

REPORT.md was not written. The harness rejected the Write call because subagents may not create report files, so the report content is in this return value instead. The orchestrator can save it as REPORT.md, including the statement that the project code was not read. The other outputs (.js, .out, opt_tree.json) are in the folder. All computations passed.

## Files

* `red_team/blind_node_2026-10-03/lib.js`
* `red_team/blind_node_2026-10-03/main.js`
* `red_team/blind_node_2026-10-03/main.out`
* `red_team/blind_node_2026-10-03/tree_verify.js`
* `red_team/blind_node_2026-10-03/tree_verify.out`
* `red_team/blind_node_2026-10-03/opt_tree.json`
* `red_team/blind_node_2026-10-03/submultisets.js`
* `red_team/blind_node_2026-10-03/submultisets.out`
* `red_team/blind_node_2026-10-03/tree_stats.out`
