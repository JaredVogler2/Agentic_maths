# verify_T2-N02 — adversarial openness check + feasibility pilot

T2-N02 (Bulgarian solitaire basin sizes: Pham's geometric-growth conjecture |O_{P^k}| = c_P^{k-1} |O_P|).
Scout key OEIS-BULGARIAN; full record: `SCOUTING/scout_oeis.md` § OEIS-BULGARIAN. Date of this check: 2026-09-26.
Status of this file: COMPLETE (2026-09-26). Pilot code/data: `SCOUTING/pilots/T2-N02/`.

## 0. Frozen statement used here (from the source text, re-read 2026-09-26)

Source: N. Pham, "Combinatorics of Bulgarian Solitaire", Univ. of Minnesota senior (honors) thesis,
https://www-users.cse.umn.edu/~reiner/HonorsTheses/NhungPham_thesis.pdf (text cached by the scout; re-read 2026-09-26).

- Bulgarian solitaire B: from a partition mu, subtract 1 from every part (drop zeros) and add a new part equal to the
  number of parts l(mu) of mu.
- Brandt (1982): write n = C(m,2) + r with 0 <= r <= m-1 (m unique). The recurrent (cyclic) partitions are
  lambda_i = (m - i) + eps_i (i = 1..m, zero part dropped), eps in {0,1}^m with r ones; B rotates eps cyclically.
  Cycles <-> binary necklaces N of length m with r black beads (black = 1). Orbit O_N = basin of the cycle of N
  (all partitions of n whose trajectory ends in that cycle). For N = P^k (P primitive, |P| = p, b(P) black beads):
  n = C(pk, 2) + k b(P) (thesis §3.1, checked against its table below).
- Conjecture 3.1.3 (thesis): for k = 2,3,4,...: |O_{P^k}| = c_P^{k-1} |O_P| with c_P = 15 (P = BWWW, BBBW),
  10 (BBWW), 17 (WBWBW, BWBWB), 27 (BBWWW, WWBBB), 44 (BWWWW, WBBBB).
- Conjecture 3.1.4 (thesis): for every primitive necklace P with |P| >= 3 there is an integer c_P with
  |O_{P^k}| = c_P^{k-1} |O_P| for all k >= 2; moreover c_P = c_{P'} when P' is P with colours swapped.
- Proved in the thesis: |O_{(BW)^k}| = T_k(2) (Chebyshev), |O_{(BWW)^k}| = 5^k, |O_{(BBW)^k}| = 7*5^(k-1)
  (so the |P| = 3 cases of 3.1.4 are theorems there, c = 5).
- Thesis data table (the only data behind 3.1.3): BWWW 15/225/3375/50625; BBWW 15/150/1500/15000;
  BBBW 30/450/6750/101250; BBWWW 45/1215/32805; BBBWW 67/1809/48843; WBWBW 32/544/9248; BWBWB 34/578/9826;
  BWWWW 56/2464; BBBBW 135/5940 (k = 1,2,3,4 as available). Remark 3.1.7: no data for |P| > 6, nor for |P| in {5,6}
  with k > 3 (Sage full enumeration of P(n)).
- Minor inconsistency noticed in the source: the table row "W 1, W^2 3, W^3 11, W^4 42" is p(C(k+1,2)), while Remark 3.1.6
  says |O_{W^k}| = p(C(k,2)); with the convention above W^k <-> n = C(k,2). Irrelevant to 3.1.4 (|P| >= 3).

## 1. Part 1 — hostile literature check (all accessed 2026-09-26)

Goal: kill the candidate (solved? data already pushed further? heavy competition? misstated?). Sources checked:

| source | what it says about the orbit-size conjecture 3.1.3/3.1.4 |
|---|---|
| Pham, senior thesis (UMN, advisor V. Reiner), https://www-users.cse.umn.edu/~reiner/HonorsTheses/NhungPham_thesis.pdf | ONLY source of 3.1.3/3.1.4. Data by full Sage enumeration of P(n); Remark 3.1.7 states the data limit (no |P| > 6; no |P| in {5,6} with k > 3). Undated in the text read; latest reference 2017. |
| N. Pham, "Limiting behavior in growth of Bulgarian Solitaire orbits", arXiv:2208.14496 (v1 2022-08-30, only version), https://arxiv.org/abs/2208.14496 ; published Integers (2023), Zenodo record https://zenodo.org/records/8214839 (dated 2023-08-04, DOI 10.5281/zenodo.8214839) | Abstract + HTML text (fetched via summariser): level generating functions H_P only (Theorem 1.1 for (BW)^k, rationality + degree bounds). No orbit-size conjecture, no c_P constants, no orbit-size tables were found in it (summariser-level check, not a full manual read). |
| A. J. Harris, S. Nguyen, "Bulgarian Solitaire: a new representation for depth generating functions", arXiv:2308.05321, Australas. J. Combin. 93 (2025) 224-, https://arxiv.org/html/2308.05321 | Conjecture 1.1 (attributed to Pham): H_P and H_{P*} share a denominator of degree |P|, where P* = reverse P then swap B<->W. Proves two instances. Nothing on orbit sizes. |
| R. Mestrovic, "A short survey of the game Bulgarian solitaire and related games", arXiv:2607.17194 (v1 2026-07-19), https://arxiv.org/abs/2607.17194 | Mentions only that Harris-Nguyen "proved two instances of Pham's conjecture" (the denominator one). No orbit-size conjecture, no data. |
| "Floridian Solitaire: A New Variant of Bulgarian Solitaire", arXiv:2608.08313 (Aug 2026), https://arxiv.org/html/2608.08313 | Variant (separated partitions, 4-cycles), per search snippets; not about basin sizes. Not read in full. |
| OEIS (https://oeis.org/search?q=Bulgarian+solitaire , ...+cycle) | 33 / 9 hits; first page and the cycle list contain no per-necklace orbit (basin) size sequence. Thesis data 45,1215,32805 -> no OEIS match. 2,7,26,97 -> A001075 (Chebyshev T_k(2)), no Bulgarian-solitaire link. Only the first result page of the 33 was inspected. |
| MathOverflow, GitHub (web search) | nothing about orbit sizes; GitHub hits are game simulators only. |

Assessment (Part 1):
- No evidence that 3.1.3/3.1.4 is solved, refuted, or that anyone computed beyond the thesis range. No evidence of an
  AI-lab / distributed attack. Competition risk LOW (niche; small UMN-Reiner / Harris-Nguyen community).
- The orbit-size conjecture 3.1.4 exists only in an unrefereed senior thesis; it was NOT restated in Pham's refereed
  2023 Integers paper, nor in Harris-Nguyen 2025 or the 2026 survey (which instead carry the denominator conjecture).
  So no dated source after the thesis confirms it is open. Openness label from literature alone: UNCLEAR/LIKELY_OPEN
  (no dated confirmation; absence of evidence only).
- Source-accuracy flags: (i) the W^k row of the thesis table is inconsistent with Remark 3.1.6 (see §0);
  (ii) the thesis symmetry is "colour swap P -> P'", while the later literature's duality is P* = reverse + swap.
  These agree for |P| <= 5 (all binary necklaces of length <= 5 equal their reversal up to rotation) but differ from
  |P| = 6 on: the chiral pair {BBWBWW, BBWWBW} is swapped by colour swap, while each is self-dual under P*.
  So "c_P = c_{P'}" at |P| = 6 is really a REVERSAL-symmetry claim, which the pilot can test directly.

## 2. Part 2 — feasibility pilot

### 2.0 Interim finding (written as soon as it appeared; full details below)

- All primitive P with |P| <= 6 give exactly geometric orbit sizes |O_{P^k}| = c_P^{k-1}|O_P| for every k computed
  (k up to 4..12, see table), with the thesis constants 15, 10, 17, 27, 44 reproduced and extended.
- The colour-swap clause of Conjecture 3.1.4 FAILS at |P| = 6: P = BBWBWW and P' = BBWWBW are colour swaps of each other
  (swap(BBWBWW) = WWBWBB, a rotation of BBWWBW), both at n = C(6k,2) + 3k, but
  |O_P| = 65, |O_{P^2}| = 1950 (forces c_P = 30) while |O_{P'}| = 80, |O_{P'^2}| = 3040 (forces c_{P'} = 38).
  The clause is convention-independent (colour relabelling and reading direction commute with colour swap).
  The Harris-Nguyen duality P* = reverse+swap fixes each of the two words, so c_P = c_{P*} is NOT contradicted.
  Label: VERIFIED_FINITE_RESULT (independent check at n = 18 and n = 72 by complete forward enumeration DONE, see §2.3 and F1).

### 2.1 Exact definitions used (all code)

- B(mu) = (mu_i - 1 for mu_i >= 2) U {l(mu)}. For n write n = C(m,2) + r with 0 <= r <= m-1.
- Recurrent partitions: lambda_i = (m-i) + eps_i, i = 1..m (a zero last part is dropped), eps in {0,1}^m with r ones;
  one step of B maps eps to (eps_m, eps_1, ..., eps_{m-1}). The necklace word is eps_1 ... eps_m (eps_1 sits on the
  largest part), black B = 1, white W = 0. O_N = all partitions of n whose trajectory ends in the cycle of N; the
  cycle elements are included in |O_N|. This reproduces every number in the thesis (n = C(pk,2) + k b(P) for N = P^k).
- Tables use the least rotation under ASCII order (B < W) as the canonical word. Thesis names -> ours:
  WBWBW = BWBWW, BWBWB = BBWBW, WWBBB = BBBWW, WBBBB = BBBBW.
- c_P := |O_{P^2}| / |O_P| (forced by Conjecture 3.1.4 at k = 2). swap(P) = colour swap; rev(P) = reversal;
  P* = rev(swap(P)) (Harris-Nguyen dual). All up to rotation.
- Preimages (used by the backward counter): lambda with L parts has one preimage for each DISTINCT part value c >= L-1,
  namely mu = {lambda_j + 1 : j != one copy of c} U {1^(c-L+1)} (then l(mu) = c and B(mu) = lambda). Each cycle element
  has exactly one recurrent preimage (its cycle predecessor), which is skipped (the code asserts exactly one).

### 2.2 Code (in `SCOUTING/pilots/T2-N02/`)

- `bsorb.c`: recursive DFS over the backward forest; parts stored as counts at index value - depth + BASE,
  so "add 1 to all parts" costs nothing; cost is linear in |O_N|, memory is negligible (depth = max level <= a few hundred).
- `fwd.c` (independent): enumerates all partitions of n, runs B forward with Floyd cycle detection, picks the
  lexicographically largest cycle element, and only then derives eps (checking eps in {0,1}^m, i.e. checking Brandt)
  and the cycle length (= primitive period of eps).
- `validate.py` contains a third, pure-Python backward counter (tuple based, checks B(mu) = lambda for every preimage).
- Build: `gcc -O2 -march=native -o bsorb bsorb.c; gcc -O2 -march=native -o fwd fwd.c` (binaries not kept in the repo).

### 2.3 Validation (reproduce known cases first) — all passed, 0 failures

Command: `python3 validate.py 60 100` (wall 54.9 s), log in `data/validation_log.txt`:
1. forward (`fwd`) vs backward (`bsorb all`) for EVERY necklace at EVERY n = 1..60: 344 orbits, all equal; forward totals = p(n).
2. sum over all necklaces of the backward counts = p(n) (sympy) for n = 61..100 (e.g. 190,569,292 at n = 100, 3.6 s).
3. the thesis data table (40 values, including BW, BWW, BBW rows) reproduced exactly; Theorem 3.1.1 |O_{(BW)^k}| = T_k(2)
   for k <= 12; Theorem 3.1.2 (5^k, 7*5^(k-1)) for k <= 10.
4. thesis Table 1 (level sizes of (BW)^k, k <= 10, d <= 10) reproduced exactly.
5. pure-Python backward counter = C counter on 41 orbits (|P| <= 8, k <= 3, sizes <= 2e5).
Plus: `fwd 72` (all 5,392,783 = p(72) partitions, 18.5 s) agrees with `bsorb all 72` on all 80 necklace orbits.
Also reproduced: Prop. 3.3.1 (max length 4k-2 in O_{(BW)^k}, k <= 6) and Prop. 3.3.2 (9k-5 for (BWW)^k, k <= 6).

### 2.4 Main computation (commands, runtimes)

- `python3 run_table.py 3 5 2.5e8 250 12` (26.0 s), `python3 run_table.py 6 6 2.5e8 250 12` (12.8 s),
  `python3 run_table.py 7 8 1.2e8 330 12` (28.8 s), plus a k-extension for 7 cases with budget 1.3e9 nodes (89.6 s:
  BWWWWW k=4, BWBWWW k=5, BBBWBW k=5, BBBBWW k=4, BBWWWBW k=4, BBBWWBW k=4, BBBWBWW k=4). Rule: go to k+1 only if the
  predicted size s_k^2/s_{k-1} is below the node budget. Every call had a hard timeout; no background processes.
- Coverage: ALL 68 primitive necklaces (Lyndon words) with 3 <= |P| <= 8; every one has k >= 2; 55 have k >= 3 (a real
  test of geometric growth). Max k: 12 (BWW), 11 (BBW), 6-8 (|P| = 4), 4-6 (|P| = 5), 3-5 (|P| = 6), 2-4 (|P| = 7),
  2-3 (|P| = 8). Largest orbit counted: 1,049,433,973 ((BBBWBW)^5, m = 30, n = 455, 25.4 s).
- Total compute for the whole pilot about 6 CPU-minutes (one core).

### 2.5 Results table (exact; from `data/orbit_table.md`; raw data with n, period, levels, lengths in `data/orbit_sizes.csv`)

| P | p | b | n (k=1) | |O_{P^k}| for k = 1,2,... | c = |O_{P^2}|/|O_P| | exact geometric through k = | swap(P) : c | P* = rev(swap P) : c | rev(P) : c |
|---|---|---|---|---|---|---|---|---|---|
| BWW | 3 | 1 | 4 | 5, 25, 125, 625, 3125, 15625, 78125, 390625, 1953125, 9765625, 48828125, 244140625 | 5 | 12 | BBW : 5 | BBW : 5 | BWW : 5 |
| BBW | 3 | 2 | 5 | 7, 35, 175, 875, 4375, 21875, 109375, 546875, 2734375, 13671875, 68359375 | 5 | 11 | BWW : 5 | BWW : 5 | BBW : 5 |
| BWWW | 4 | 1 | 7 | 15, 225, 3375, 50625, 759375, 11390625, 170859375 | 15 | 7 | BBBW : 15 | BBBW : 15 | BWWW : 15 |
| BBWW | 4 | 2 | 8 | 15, 150, 1500, 15000, 150000, 1500000, 15000000, 150000000 | 10 | 8 | BBWW : 10 | BBWW : 10 | BBWW : 10 |
| BBBW | 4 | 3 | 9 | 30, 450, 6750, 101250, 1518750, 22781250 | 15 | 6 | BWWW : 15 | BWWW : 15 | BBBW : 15 |
| BWWWW | 5 | 1 | 11 | 56, 2464, 108416, 4770304, 209893376 | 44 | 5 | BBBBW : 44 | BBBBW : 44 | BWWWW : 44 |
| BBWWW | 5 | 2 | 12 | 45, 1215, 32805, 885735, 23914845 | 27 | 5 | BBBWW : 27 | BBBWW : 27 | BBWWW : 27 |
| BWBWW | 5 | 2 | 12 | 32, 544, 9248, 157216, 2672672, 45435424 | 17 | 6 | BBWBW : 17 | BBWBW : 17 | BWBWW : 17 |
| BBBWW | 5 | 3 | 13 | 67, 1809, 48843, 1318761, 35606547 | 27 | 5 | BBWWW : 27 | BBWWW : 27 | BBBWW : 27 |
| BBWBW | 5 | 3 | 13 | 34, 578, 9826, 167042, 2839714, 48275138 | 17 | 6 | BWBWW : 17 | BWBWW : 17 | BBWBW : 17 |
| BBBBW | 5 | 4 | 14 | 135, 5940, 261360, 11499840 | 44 | 4 | BWWWW : 44 | BWWWW : 44 | BBBBW : 44 |
| BWWWWW | 6 | 1 | 16 | 231, 37884, 6212976, 1018928064 | 164 | 4 | BBBBBW : 164 | BBBBBW : 164 | BWWWWW : 164 |
| BBWWWW | 6 | 2 | 17 | 185, 17760, 1704960, 163676160 | 96 | 4 | BBBBWW : 96 | BBBBWW : 96 | BBWWWW : 96 |
| BWBWWW | 6 | 2 | 17 | 87, 4611, 244383, 12952299, 686471847 | 53 | 5 | BBBWBW : 53 | BBBWBW : 53 | BWBWWW : 53 |
| BBBWWW | 6 | 3 | 18 | 214, 17120, 1369600, 109568000 | 80 | 4 | BBBWWW : 80 | BBBWWW : 80 | BBBWWW : 80 |
| BBWBWW | 6 | 3 | 18 | 65, 1950, 58500, 1755000, 52650000 | 30 | 5 | BBWWBW : 38 | BBWBWW : 30 | BBWWBW : 38 |
| BBWWBW | 6 | 3 | 18 | 80, 3040, 115520, 4389760, 166810880 | 38 | 5 | BBWBWW : 30 | BBWWBW : 38 | BBWBWW : 30 |
| BBBBWW | 6 | 4 | 19 | 322, 30912, 2967552, 284884992 | 96 | 4 | BBWWWW : 96 | BBWWWW : 96 | BBBBWW : 96 |
| BBBWBW | 6 | 4 | 19 | 133, 7049, 373597, 19800641, 1049433973 | 53 | 5 | BWBWWW : 53 | BWBWWW : 53 | BBBWBW : 53 |
| BBBBBW | 6 | 5 | 20 | 627, 102828, 16863792 | 164 | 3 | BWWWWW : 164 | BWWWWW : 164 | BBBBBW : 164 |
| BWWWWWW | 7 | 1 | 22 | 1002, 579156 | 578 | 2 | BBBBBBW : 578 | BBBBBBW : 578 | BWWWWWW : 578 |
| BBWWWWW | 7 | 2 | 23 | 811, 284661, 99916011 | 351 | 3 | BBBBBWW : 351 | BBBBBWW : 351 | BBWWWWW : 351 |
| BWBWWWW | 7 | 2 | 23 | 294, 44688, 6792576 | 152 | 3 | BBBBWBW : 152 | BBBBWBW : 152 | BWBWWWW : 152 |
| BWWBWWW | 7 | 2 | 23 | 150, 11250, 843750, 63281250 | 75 | 4 | BBBWBBW : 75 | BBBWBBW : 75 | BWWBWWW : 75 |
| BBBWWWW | 7 | 3 | 24 | 777, 225330, 65345700 | 290 | 3 | BBBBWWW : 290 | BBBBWWW : 290 | BBBWWWW : 290 |
| BBWBWWW | 7 | 3 | 24 | 189, 15309, 1240029, 100442349 | 81 | 4 | BBBWWBW : 94 | BBBWBWW : 81 | BBWWWBW : 94 |
| BBWWBWW | 7 | 3 | 24 | 125, 6250, 312500, 15625000 | 50 | 4 | BBWBBWW : 50 | BBWBBWW : 50 | BBWWBWW : 50 |
| BBWWWBW | 7 | 3 | 24 | 336, 31584, 2968896, 279076224 | 94 | 4 | BBBWBWW : 81 | BBBWWBW : 94 | BBWBWWW : 81 |
| BWBWBWW | 7 | 3 | 24 | 148, 9324, 587412, 37006956 | 63 | 4 | BBWBWBW : 63 | BBWBWBW : 63 | BWBWBWW : 63 |
| BBBBWWW | 7 | 4 | 25 | 1114, 323060, 93687400 | 290 | 3 | BBBWWWW : 290 | BBBWWWW : 290 | BBBBWWW : 290 |
| BBBWBWW | 7 | 4 | 25 | 255, 20655, 1673055, 135517455 | 81 | 4 | BBWWWBW : 94 | BBWBWWW : 81 | BBBWWBW : 94 |
| BBBWWBW | 7 | 4 | 25 | 286, 26884, 2527096, 237547024 | 94 | 4 | BBWBWWW : 81 | BBWWWBW : 94 | BBBWBWW : 81 |
| BBWBBWW | 7 | 4 | 25 | 145, 7250, 362500, 18125000 | 50 | 4 | BBWWBWW : 50 | BBWWBWW : 50 | BBWBBWW : 50 |
| BBWBWBW | 7 | 4 | 25 | 158, 9954, 627102, 39507426 | 63 | 4 | BWBWBWW : 63 | BWBWBWW : 63 | BBWBWBW : 63 |
| BBBBBWW | 7 | 5 | 26 | 1637, 574587 | 351 | 2 | BBWWWWW : 351 | BBWWWWW : 351 | BBBBBWW : 351 |
| BBBBWBW | 7 | 5 | 26 | 544, 82688, 12568576 | 152 | 3 | BWBWWWW : 152 | BWBWWWW : 152 | BBBBWBW : 152 |
| BBBWBBW | 7 | 5 | 26 | 255, 19125, 1434375, 107578125 | 75 | 4 | BWWBWWW : 75 | BWWBWWW : 75 | BBBWBBW : 75 |
| BBBBBBW | 7 | 6 | 27 | 3010, 1739780 | 578 | 2 | BWWWWWW : 578 | BWWWWWW : 578 | BBBBBBW : 578 |
| BWWWWWWW | 8 | 1 | 29 | 4565, 10558845 | 2313 | 2 | BBBBBBBW : 2313 | BBBBBBBW : 2313 | BWWWWWWW : 2313 |
| BBWWWWWW | 8 | 2 | 30 | 3727, 5314702 | 1426 | 2 | BBBBBBWW : 1426 | BBBBBBWW : 1426 | BBWWWWWW : 1426 |
| BWBWWWWW | 8 | 2 | 30 | 1152, 647424 | 562 | 2 | BBBBBWBW : 562 | BBBBBWBW : 562 | BWBWWWWW : 562 |
| BWWBWWWW | 8 | 2 | 30 | 500, 110000, 24200000 | 220 | 3 | BBBBWBBW : 220 | BBBBWBBW : 220 | BWWBWWWW : 220 |
| BBBWWWWW | 8 | 3 | 31 | 3880, 4597800 | 1185 | 2 | BBBBBWWW : 1185 | BBBBBWWW : 1185 | BBBWWWWW : 1185 |
| BBWBWWWW | 8 | 3 | 31 | 747, 215136, 61959168 | 288 | 3 | BBBBWWBW : 273 | BBBBWBWW : 288 | BBWWWWBW : 273 |
| BBWWBWWW | 8 | 3 | 31 | 360, 48600, 6561000 | 135 | 3 | BBBWWBBW : 150 | BBBWBBWW : 135 | BBWWWBWW : 150 |
| BBWWWBWW | 8 | 3 | 31 | 375, 56250, 8437500 | 150 | 3 | BBBWBBWW : 135 | BBBWWBBW : 150 | BBWWBWWW : 135 |
| BBWWWWBW | 8 | 3 | 31 | 815, 222495, 60741135 | 273 | 3 | BBBBWBWW : 288 | BBBBWWBW : 273 | BBWBWWWW : 288 |
| BWBWBWWW | 8 | 3 | 31 | 420, 82740, 16299780 | 197 | 3 | BBBWBWBW : 197 | BBBWBWBW : 197 | BWBWBWWW : 197 |
| BWBWWBWW | 8 | 3 | 31 | 245, 20825, 1770125 | 85 | 3 | BBWBBWBW : 85 | BBWBBWBW : 85 | BWBWWBWW : 85 |
| BBBBWWWW | 8 | 4 | 32 | 4420, 4225520 | 956 | 2 | BBBBWWWW : 956 | BBBBWWWW : 956 | BBBBWWWW : 956 |
| BBBWBWWW | 8 | 4 | 32 | 802, 192480, 46195200 | 240 | 3 | BBBWWWBW : 436 | BBBWBWWW : 240 | BBBWWWBW : 436 |
| BBBWWBWW | 8 | 4 | 32 | 470, 63450, 8565750 | 135 | 3 | BBWBBWWW : 135 | BBWBBWWW : 135 | BBBWWBWW : 135 |
| BBBWWWBW | 8 | 4 | 32 | 1076, 469136 | 436 | 2 | BBBWBWWW : 240 | BBBWWWBW : 436 | BBBWBWWW : 240 |
| BBWBBWWW | 8 | 4 | 32 | 414, 55890, 7545150 | 135 | 3 | BBBWWBWW : 135 | BBBWWBWW : 135 | BBWBBWWW : 135 |
| BBWBWBWW | 8 | 4 | 32 | 295, 32450, 3569500 | 110 | 3 | BBWWBWBW : 97 | BBWBWBWW : 110 | BBWWBWBW : 97 |
| BBWBWWBW | 8 | 4 | 32 | 316, 36024, 4106736 | 114 | 3 | BBWBWWBW : 114 | BBWBWWBW : 114 | BBWBWWBW : 114 |
| BBWWBWBW | 8 | 4 | 32 | 309, 29973, 2907381 | 97 | 3 | BBWBWBWW : 110 | BBWWBWBW : 97 | BBWBWBWW : 110 |
| BBBBBWWW | 8 | 5 | 33 | 5972, 7076820 | 1185 | 2 | BBBWWWWW : 1185 | BBBWWWWW : 1185 | BBBBBWWW : 1185 |
| BBBBWBWW | 8 | 5 | 33 | 1158, 333504, 96049152 | 288 | 3 | BBWWWWBW : 273 | BBWBWWWW : 288 | BBBBWWBW : 273 |
| BBBBWWBW | 8 | 5 | 33 | 1082, 295386, 80640378 | 273 | 3 | BBWBWWWW : 288 | BBWWWWBW : 273 | BBBBWBWW : 288 |
| BBBWBBWW | 8 | 5 | 33 | 524, 70740, 9549900 | 135 | 3 | BBWWWBWW : 150 | BBWWBWWW : 135 | BBBWWBBW : 150 |
| BBBWBWBW | 8 | 5 | 33 | 593, 116821, 23013737 | 197 | 3 | BWBWBWWW : 197 | BWBWBWWW : 197 | BBBWBWBW : 197 |
| BBBWWBBW | 8 | 5 | 33 | 525, 78750, 11812500 | 150 | 3 | BBWWBWWW : 135 | BBWWWBWW : 150 | BBBWBBWW : 135 |
| BBWBBWBW | 8 | 5 | 33 | 289, 24565, 2088025 | 85 | 3 | BWBWWBWW : 85 | BWBWWBWW : 85 | BBWBBWBW : 85 |
| BBBBBBWW | 8 | 6 | 34 | 8463, 12068238 | 1426 | 2 | BBWWWWWW : 1426 | BBWWWWWW : 1426 | BBBBBBWW : 1426 |
| BBBBBWBW | 8 | 6 | 34 | 2414, 1356668 | 562 | 2 | BWBWWWWW : 562 | BWBWWWWW : 562 | BBBBBWBW : 562 |
| BBBBWBBW | 8 | 6 | 34 | 983, 216260, 47577200 | 220 | 3 | BWWBWWWW : 220 | BWWBWWWW : 220 | BBBBWBBW : 220 |
| BBBBBBBW | 8 | 7 | 35 | 14883, 34424379 | 2313 | 2 | BWWWWWWW : 2313 | BWWWWWWW : 2313 | BBBBBBBW : 2313 |

primitive necklaces with data: 68; with k>=2: 68; with k>=3 (a real geometric test): 55
non-integer c = |O_P2|/|O_P|: []
exact geometric growth violated: []
colour-swap violations (P, swap P): [('BBWBWW', 'BBWWBW'), ('BBWBWWW', 'BBBWWBW'), ('BBWWWBW', 'BBBWBWW'), ('BBWBWWWW', 'BBBBWWBW'), ('BBWWBWWW', 'BBBWWBBW'), ('BBWWWBWW', 'BBBWBBWW'), ('BBWWWWBW', 'BBBBWBWW'), ('BBBWBWWW', 'BBBWWWBW'), ('BBWBWBWW', 'BBWWBWBW')]
reversal violations (P, rev P): [('BBWBWW', 'BBWWBW'), ('BBWBWWW', 'BBWWWBW'), ('BBBWBWW', 'BBBWWBW'), ('BBWBWWWW', 'BBWWWWBW'), ('BBWWBWWW', 'BBWWWBWW'), ('BBBWBWWW', 'BBBWWWBW'), ('BBWBWBWW', 'BBWWBWBW'), ('BBBBWBWW', 'BBBBWWBW'), ('BBBWBBWW', 'BBBWWBBW')]
dual P* violations (P, P*): []
chiral primitive necklaces with data: 18


### 2.6 Findings (Prompt2 labels)

F1 — VERIFIED_FINITE_RESULT: Conjecture 3.1.4 as literally stated is FALSE (its colour-swap clause).
  P = BBWBWW, P' = swap(P) = BBWWBW (both at n = 18 for k = 1 and n = 72 for k = 2):
  |O_P| = 65, |O_{P^2}| = 1950 (c_P = 30); |O_{P'}| = 80, |O_{P'^2}| = 3040 (c_{P'} = 38).
  Three independent implementations agree; the k = 2 values are also confirmed by complete forward enumeration of all
  p(72) partitions. Certificate: `pilots/T2-N02/data/CERTIFICATE_colour_swap.md`. Convention-independent (see there).
  In total 9 colour-swap pairs with |P| <= 8 have c_P != c_{swap P} (1 at |P| = 6, 2 at |P| = 7, 6 at |P| = 8).
  Novelty: NO_PRIOR_ART_FOUND, but NOVELTY_REQUIRES_EXPERT_REVIEW: the later literature (Harris-Nguyen, Conj. 1.1,
  attributed to Pham) uses the dual P* = rev(swap P), so the thesis wording may be a known slip. Low weight on its own.
F2 — EXPERIMENTAL_OBSERVATION: the main (growth) clause survives every test. For all 68 P, c_P = |O_{P^2}|/|O_P| is an
  integer, and |O_{P^k}| = c_P^{k-1}|O_P| holds exactly for every k computed (55 cases with k >= 3; up to k = 12).
  The thesis constants 15, 10, 17, 27, 44 are confirmed to k = 6-8 (|P| = 4) and k = 4-6 (|P| = 5).
  New constants: |P| = 6: 164 (BWWWWW, BBBBBW), 96 (BBWWWW, BBBBWW), 80 (BBBWWW), 53 (BWBWWW, BBBWBW), 38 (BBWWBW), 30 (BBWBWW);
  |P| = 7: 578, 351, 290, 152, 94, 81, 75, 63, 50; |P| = 8: see table. Finite data only; no proof.
F3 — EXPERIMENTAL_OBSERVATION + CONJECTURE (refined; ours): c_P = c_{P*} for all 68 P (non-trivially: at |P| = 7 the pairs
  P, P* sit at different n), while c_P != c_{rev P} for EVERY one of the 9 chiral mirror pairs with |P| <= 8.
  Refined conjecture: for every primitive P with |P| >= 3, |O_{P^k}| = c_P^{k-1}|O_P| for all k >= 1, with integer
  c_P = c_{P*}. (Consistent with the P* form of the denominator conjecture of Harris-Nguyen.)
F4 — Correction to the scout record + EXPERIMENTAL_OBSERVATION: the scout record's reading of Conjecture 3.3.3
  ("l(lambda) <= |P| k/2 + gamma_P") is wrong; it would contradict the thesis's own Props 3.3.1/3.3.2 (4k-2, 9k-5).
  The PDF reads l(lambda) <= |P|^2 k + gamma_P. In our data max l(lambda) over O_{P^k} grows by an exact constant s_P per
  k (s_P = |P|^2 for P = B W^{p-1}, B^{p-1}W, BBWW, BBBW, BBWWW, BBBWW, BBBWWW, ...; smaller multiples of |P| otherwise,
  e.g. 15 for BWBWW, 18 for BBWWBW, 24 for BBWBWW), so the |P|^2 form holds on all data. Conjecture 3.3.4
  (min length >= k) holds on all data.
F5 — EXPERIMENTAL_OBSERVATION (negative, guides proofs): the level generating functions do NOT satisfy a first-order
  recurrence D_{P^k}(x) = p(x) D_{P^{k-1}}(x) + q(x) with fixed polynomials (E_{k+1}/E_k is not a polynomial for any of
  BWW, BBW, BWWW, BBWW, BBBW, BWBWW, BBWWW, BBWBWW, BBWWBW; `levels_recurrence.py`). A proof of geometric growth must use
  a size-level (not depth-preserving) mechanism.
F6 — the constants c for P = B W^{p-1}, p = 3..8, are 5, 15, 44, 164, 578, 2313 (= c for B^{p-1} W). OEIS search for
  this sequence returned no match (https://oeis.org/search?q=5,15,44,164,578,2313 , 2026-09-26).

### 2.7 Scaling and honest extrapolation

- Measured rate: 4-5 x 10^7 orbit elements per second per core, time linear in |O_N| (e.g. 2.85e8 in 6.7 s,
  1.02e9 in 22.8 s, 1.05e9 in 25.4 s); memory negligible. Forward enumeration costs about p(n) x trajectory length
  (n = 72: 18.5 s) and is only usable as a check for n <= ~75.
- One more k costs a factor c_P. Examples: (BWWWWW)^5 about 1.7e11 nodes (about 1 CPU-hour); (BWWWWWW)^4 about 1.9e11
  (about 1 h); (BWWWWWWW)^3 about 2.4e10 (about 9 min); (BWWWWWWW)^4 about 5.6e13 (weeks). So plain DFS is saturated
  at about 1e10-1e11 per orbit. Going further needs a smarter counter (memoised subtree sizes on a canonical local
  "shape", i.e. a transfer-matrix version of Pham's quasi-infinite forest), which would itself be most of a proof.
- Information gain of more brute force: LOW. The growth clause held exactly in all 55 real tests. The symmetry
  question is already settled for |P| <= 8. A counterexample to the growth clause at larger |P| or k cannot be ruled
  out, but nothing hints at one.

### 2.8 Verdict

- Openness (literature): no source found settles the growth clause, and no data beyond the thesis were found. The
  conjecture appears only in the thesis, with no dated post-thesis restatement, so openness stays UNCLEAR by the rule.
  The literal conjecture is now refuted by F1; the growth clause (with P* symmetry) is the live question.
- Feasibility: the computational side is cheap and essentially finished (about 6 CPU-min). It gave one exact
  counterexample (to a secondary clause) and a 68-necklace data set. The remaining valuable target is a PROOF of
  |O_{P^k}| = c_P^{k-1}|O_P| (and c_P = c_{P*}, and a formula for c_P). Medium conceptual difficulty; F5 shows the naive
  generating-function route fails. The |P| = 4 cases (15^k, 15*10^(k-1), 30*15^(k-1)) are a natural first theorem,
  since the thesis says its tree technique already handles level convergence for |P| <= 4.
- Publication potential: now a short note (Tier D): refutation of the literal Conjecture 3.1.4 + data for all |P| <= 8
  + refined conjecture with P*. A proof for |P| = 4, or in general, would lift it to a combinatorics paper (Tier C).
- Recommended queue: ACTIVE, time-boxed. Next steps: (1) expert-style check whether the colour-swap wording is a known
  slip (email-level question for the Reiner/Pham/Harris-Nguyen circle; human decision); (2) attempt a proof for the
  |P| = 4 cases by explicit backward-forest analysis assisted by the counter (subtree-size memoisation by local shape);
  (3) look for a formula for c_P using the 68 constants (e.g. relation to H_P(1) or to the denominator of H_P).
