<!-- Written by the orchestrator from the subagent's returned report (subagents could not write .md files), 2026-10-03, run claude/jolly-faraday-k2ueab. Text is the agent's, verbatim. -->

# Red team and minimal-N investigation, PS-L062 (2026-10-03)

**Verdict.** The N=7 counterexample stands: no error found in the nested DP, the GPTA simulation, the arithmetic or the certificate. A rigorous exact bound extends the violation to every a<b in the range for p=(a,a,a,a,b,b,b), and no violation turned up at N<=6 in about 1.75e8 exact instances.

## Details

Folder: /home/user/Agentic_maths/publication_scout/opportunities/PS-L062_group-testing-malinovsky-conj2/red_team/redteam_minN_2026-10-03/

REPORT.md was not written: the harness refused it ("Subagents should return findings as text"). Its full content is in this field.

PART 1: ATTACK

1. A fourth OPT implementation finds no transition error.
- gscan.c is new C code with exact __int128 arithmetic, written from the Sobel-Groll definition. It shares no code with work/nested_dp.py.
- To avoid division it uses the unnormalised value W(B,D) = (1-Q(D))V(B,D), which is a multilinear integer polynomial.
- The transitions match the source rule:
  - after a positive test of D', the units of D\D' go back to B;
  - after a negative test, the weight is Q(D')(1-Q(D\D'));
  - a singleton D is classified at once;
  - tests from B happen only when D is empty, and tests inside D use proper subsets only.
- crosscheck.py: 113 random rational instances, N=2..7.
  - OPT agrees exactly across C, Python A (work/nested_dp.py) and Python C (verification/opt_multiset.py).
  - GPTA* and ADAPT agree exactly with Python A.
  - As asserted, gap=0 on all 111 instances with N<=6 and gap>0 on both N=7 instances.
- 6/6 controls pass:
  - homogeneous p=3/10 (N=6) and p=19/50 (N=7): gap 0;
  - p=1/4 (N=6): gap 75/2048;
  - p=1/10 (N=6): gap 906639/1000000;
  - Malinovsky 2020 Ex.1: OPT = GPTA* = 2403067/625000;
  - the N=7 point: gap 567/320000.
- largeN_crosscheck.py: 4/4 instances at N=8, 9, 10 agree exactly with the Python multiset DP and with an exact Python GPTA recursion.

2. GPTA definition: I re-read the source texts myself; both PDF hashes match literature/pdf_SHA256SUMS.
- 2020 Def.1 says "units u_j2, u_3, ..., u_n remain to be tested. Continue with testing the next pair", so the returned unit goes to the front.
- M-S 2025 Def.2 ("return the other unit to the binomial set"; "Select the first two units") and its Lemma 1 recursion t_{1:n} = 2 - q1q2 + p1 t_{2:n} + q1 t_{3:n} also put the returned unit at the front.
- Tie-breaking does not matter, because units with equal p are exchangeable.
- A lone last unit, including a pending returned unit, is tested individually.

3. Certificate: symbolic_gap.py replays cert_N7_A.json on all 128 defect vectors with legality and correctness asserts. It is legal, uses tests of size 1 and 2 only, and its value is E_tree(a,b) = -a^4b^3 + 6a^4b^2 - 11a^4b + 4a^4 - 4a^3b^2 + 17a^3b - 8a^3 - 9a^2b + 6a^2 + 3ab + 4a + 2b + 4, which equals 33126821/5120000 at (3/10, 3/8).

4. GPTA variants (variants.py, out/variants.out). Each value is the minimum over 35 value-orders; OPT = 33126821/5120000.
- V1 (literal Def.1): 33135893/5120000, gap 567/320000.
- V1t (free tie-break): same as V1.
- Returned unit to position 1: same as V1.
- Returned unit to position 2 or 3: 33186293/5120000, gap 3717/320000.
- Returned unit to the end: 33212123/5120000, gap 42651/2560000.
- Smaller-q unit tested: gap 95013/1280000.
- First-in-queue unit tested: 266203/40960, gap 74277/2560000.
- Second-in-queue unit tested: gap 3771/80000.
- Free choice of which unit to test: 33135893/5120000, gap 567/320000.
- Returned unit tested alone at once: 1307/200.
- Variants that reach OPT exactly (gap 0):
  - V4: a fixed insertion rule that depends only on how many units remain; 720 rules checked; the best is k=(0,0,0,0,0,3) with order LHLHLLH. Only after the first pair does the returned unit go to position 3.
  - V5: the returned unit inserted anywhere, chosen per state.
  - V10: free tested unit plus free insertion.
  - V12: fully adaptive pairwise (a different reading).
- No variant consistent with the written Def.1 reaches OPT. V4 contradicts "u_j2, u_3, ..." and the M-S Lemma 1 framework.
- V12 (the adaptive reading) equals OPT in every instance where ADAPT was computed (N up to 11, more than 400k instances).

5. Mechanism: the optimum always pairs a returned high-p unit with a fresh low-p unit. In the best fixed order LHLHLLH, the branch with two consecutive returns pairs a returned H with a fresh H.

PART 2: MECHANISM AND MINIMALITY

(a) N=7 region.
- Two-valued vectors, j units at a and 7-j at b, a<b, step 0.001 (7832 pairs per j):
  - j=4 violates at 7832/7832 pairs;
  - j=1, 2, 3, 5, 6 violate at 0.
- Step 0.0005 (31506 ordered pairs): violation iff a<b (15753/15753).
  - Smallest gap: 35628107641/4e15 = 8.91e-6 at (586,587)/2000.
  - Largest gap: 8196953262393/4e15 = 2.049e-3 at (586,763)/2000.
- Theorem (computer-assisted, exact, region_proof.py): for all 35 orders, E[GPTA,o] - E_tree is divisible by (b-a).
  - With R_o = (E[GPTA,o] - E_tree)/(b-a), exact-rational interval bounds with subdivision prove R_o >= a^2 b(1-a) on [0.29289, 0.38197]^2.
  - Strict inequality holds for 33 orders; LHLHLLH and HLLHLLH give equality.
  - Hence GPTA* - OPT_nested >= GPTA* - E_tree = a^2 b (1-a)(b-a) > 0 for all a<b in the closed range, boundary values included.
  - OPT = E_tree at all 15753 grid points, so the bound is attained there. Equality off the grid is not proved.
- General vectors: violation iff p_(4) < p_(5), with no exception in 357,539 instances. Breakdown (violations / instances; every non-violating instance has p_(4) = p_(5)):
  - full grid M=100: 3432 / 6435;
  - full grid M=200: 245157 / 346104;
  - random k/10000: 4988 / 5000 (the 12 others are ties);
  - smallest positive gap seen: 2.06e-6.

(b) N<=6, exact, violations = 0 in every search; 175,029,009 instances in total:
- N=6:
  - all multisets of k/400 (k=118..152) plus boundary points 0.2929 and 0.38195: 5,245,786;
  - all multisets of k/500: 13,983,816;
  - two-valued at step 0.0005: 78,765;
  - three-valued at step 0.0005: 9,241,760;
  - random k/100000: 1,000,000.
- N=5: full grid at step 0.001: 51,971,283; random: 1,000,000.
- N=4: full grid at step 0.0005: 43,252,665; random: 1,000,000.
- N=3: full grid at step 0.00025: 7,583,156; random: 1,000,000.
- N=2: full grid at step 0.00001: 39,671,778.

(c) Larger N, two-valued (j low, h=N-j high), step 0.005, 306 pairs per j. Every pair violates for the listed j and no pair violates for any other j:
- N=8: j=5;
- N=9: j=5, 6;
- N=10: j=6, 7;
- N=11 (3 points only): j=6, 7, 8.
- Empirical rule: a violation appears iff h>=3 and j>h. The smallest N where that is possible is 7 (4+3), which explains why 7 is minimal.
- N=8 full grid M=100: violation iff p_(5) < p_(6) (6435 of 12870).
- Exact gaps at (3/10, 3/8):
  - N=8, j=5: 2079/800000;
  - N=9, j=5: 100359/25600000; j=6: 6237/4000000;
  - N=10, j=6: 637497/128000000; j=7: 134379/160000000;
  - N=11, j=6: 12061791/2048000000; j=7: 12354363/2560000000; j=8: 1566621/3200000000.
- ADAPT != OPT in 0 of the 120 large-N instances.

Reproduce: see README_RUN.txt. Build with gcc -O2 -o gscan gscan.c; the binary was deleted.

## Problems and limits

1. REPORT.md was not created. The harness blocks subagents from writing .md report files, so the report content is in "details".
2. One N=7 random run with M=100000 hit the __int128 overflow assertion (it would need 7e35) and aborted without output. I reran it with M=10000; no wrong value was produced.
3. My crosscheck imports created __pycache__ in ../../work and ../../verification, which are outside my folder. I deleted both and added sys.dont_write_bytecode to the scripts.
4. Open limits:
   - "N<=6 never violates" and the rules "p_(4)<p_(5)" and "h>=3 and j>h" rest on finite samples and are not proofs.
   - The region theorem is a rigorous lower bound; that it is attained (OPT = E_tree) is shown only on the grid.
   - All code comes from the same model family, so agreement is correlated evidence.
   - The main residual risk is unchanged: whether the authors meant the fixed-order reading. Under the adaptive reading (V12) the optimum equals OPT everywhere checked. This is for a human expert to settle.
5. The scratchpad holds PDFs not listed in SOURCES.md (enc.pdf, vu_thesis.pdf, ymcv.pdf, mdsoar_*). enc.pdf may be the 2025 encyclopedia entry flagged as an unread gap. I did not read them; that is outside my task.

## Files

* `red_team/redteam_minN_2026-10-03/gscan.c`
* `red_team/redteam_minN_2026-10-03/gen.py`
* `red_team/redteam_minN_2026-10-03/summarize.py`
* `red_team/redteam_minN_2026-10-03/pattern_summary.py`
* `red_team/redteam_minN_2026-10-03/hyp_check.py`
* `red_team/redteam_minN_2026-10-03/crosscheck.py`
* `red_team/redteam_minN_2026-10-03/crosscheck.out`
* `red_team/redteam_minN_2026-10-03/largeN_crosscheck.py`
* `red_team/redteam_minN_2026-10-03/variants.py`
* `red_team/redteam_minN_2026-10-03/symbolic_gap.py`
* `red_team/redteam_minN_2026-10-03/symbolic_orders.py`
* `red_team/redteam_minN_2026-10-03/region_proof.py`
* `red_team/redteam_minN_2026-10-03/largeN.py`
* `red_team/redteam_minN_2026-10-03/run_small_N.sh`
* `red_team/redteam_minN_2026-10-03/README_RUN.txt`
* `red_team/redteam_minN_2026-10-03/out/ (variants.out, region_proof.out, symbolic_gap.out, symbolic_orders.out, largeN.out, largeN_crosscheck.out, hyp_check.out, N*_full_*.txt, N*_rand_*.summary, N*_pattern_*.summary, gzipped N7/N8 raw data)`
