# verify_T2-N02 — adversarial openness check + feasibility pilot

T2-N02 (Bulgarian solitaire basin sizes: Pham's geometric-growth conjecture |O_{P^k}| = c_P^{k-1} |O_P|).
Scout key OEIS-BULGARIAN; full record: `SCOUTING/scout_oeis.md` § OEIS-BULGARIAN. Date of this check: 2026-09-26.
Status of this file: IN PROGRESS (written incrementally).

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

(in progress)

### 2.0 Interim finding (written as soon as it appeared; full details below)

- All primitive P with |P| <= 6 give exactly geometric orbit sizes |O_{P^k}| = c_P^{k-1}|O_P| for every k computed
  (k up to 4..12, see table), with the thesis constants 15, 10, 17, 27, 44 reproduced and extended.
- The colour-swap clause of Conjecture 3.1.4 FAILS at |P| = 6: P = BBWBWW and P' = BBWWBW are colour swaps of each other
  (swap(BBWBWW) = WWBWBB, a rotation of BBWWBW), both at n = C(6k,2) + 3k, but
  |O_P| = 65, |O_{P^2}| = 1950 (forces c_P = 30) while |O_{P'}| = 80, |O_{P'^2}| = 3040 (forces c_{P'} = 38).
  The clause is convention-independent (colour relabelling and reading direction commute with colour swap).
  The Harris-Nguyen duality P* = reverse+swap fixes each of the two words, so c_P = c_{P*} is NOT contradicted.
  Label: VERIFIED_FINITE_RESULT pending the second independent check at n = 72 (forward enumeration), see §2.3.
