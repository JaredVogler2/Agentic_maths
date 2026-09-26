# verify_T2-N05 — adversarial openness check + feasibility pilot

T2-N05 (smallest snark of girth at least 7; scout key G-SNARK-G7; record in `SCOUTING/scout_graphs.md` § G-SNARK-G7).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N05 files existed on disk, so this
run starts from scratch). Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N05/`.

Definition used (Brinkmann-Goedgebeur convention, as in the scout record): a *snark* is a cyclically 4-edge-connected
cubic graph of girth >= 5 with chromatic index 4. s7 = minimum order of a snark of girth >= 7.
Scout claim to test: 44 <= s7 <= 298 (lower bound: exhaustive generation to 42 vertices; upper bound: Kochol-type
construction with 298 vertices).

## Part 1 — hostile literature check (all sources accessed 2026-09-26)

### 1.1 Primary source for both bounds (re-read)
* G. Brinkmann, J. Goedgebeur, "Generation of cubic graphs and snarks with large girth", J. Graph Theory 86 (2017)
  255-272, arXiv:1512.05944 (ar5iv HTML https://ar5iv.labs.arxiv.org/html/1512.05944, fetched with curl and grepped).
  Verbatim: "Jaeger and Swart conjectured that all snarks have girth at most 6 [18]. Kochol disproved this conjecture by
  giving a method for constructing snarks with arbitrarily large girth [19]. However the smallest snark with girth 7 is
  currently still unknown. The smallest snark with girth 7 obtained by Kochol's method has 298 vertices, but there is no
  reason to assume that this is the smallest snark with girth 7. Using the new generators, we show that there are no
  snarks with girth at least 7 up to 42 vertices." [19] = M. Kochol, "Snarks without small cycles", JCTB 67 (1996) 34-47.
  **Source defect / gap:** the number 298 is stated without a construction or a pointer to where it is computed; the
  298-vertex graph itself is not given in the paper. (Coincidence to avoid confusing later readers: the same paper's
  Observation 23 says "There are at least 298 strong snarks with 38 vertices" — unrelated to the girth-7 bound.)

### 1.2 Newest dated source on the lower bound: Brinkmann-Van Overberghe 2026 (read in full)
* G. Brinkmann, S. Van Overberghe, "Algorithms for the Generation of Snarks", arXiv:2603.17789v1 [math.CO],
  18 Mar 2026 (https://arxiv.org/html/2603.17789, fetched with curl, HTML stripped, grepped); journal version
  Ann. Combin. (2026), https://link.springer.com/article/10.1007/s00026-026-00858-2 (landing page only).
  Table 1 ("Numbers of snarks") has columns "proper snarks with girth 6" and "proper snarks with girth 7". Girth-6
  column: 28:1, 30:1, 32:0, 34:0, 36:1, 38:39, **40:276** (40 is new in 2026). Girth-7 column: 0 for every order listed,
  last row **42: 0**. Text: "The test for the existence of snarks with girth 7 on 42 vertices took slightly more than
  5 CPU years" (new algorithm; the 2017 paper needed ~12 CPU years). **No girth-7 search at 44 vertices is reported**,
  and the paper does not mention any upper bound for girth 7 (the string "298" occurs only as the count of strong proper
  snarks on 38 vertices, Table 3). So the lower bound s7 >= 44 is current as of 2026-03-18, and the scout's range
  statement is accurate.
* This paper is the scout's "2026 Ann. Combin. paper unread" item: now read; it does not kill the candidate.

TODO (more searches below)

## Part 2 — feasibility pilot

TODO

## Verdict

TODO
