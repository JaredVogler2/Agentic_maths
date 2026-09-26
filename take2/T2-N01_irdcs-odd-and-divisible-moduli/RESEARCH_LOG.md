# T2-N01 research log

All times are wall-clock; all computations single-threaded (CP-SAT num_workers=1).

## 1. Openness / prior art (hostile check), 2026-09-26

Sources read in full (text extracted locally from the PDFs/HTML; hashes are of the downloaded files):

| source | URL (accessed 2026-09-26) | what was read | sha256 |
|---|---|---|---|
| P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, INTEGERS 12A (2012) #A8 (Selfridge memorial issue) | https://math.colgate.edu/~integers/a8self/a8self.pdf | all 6 pages | `abab1c54a6ebafe80418e561eea13232e3ea91cf46c1a7905be6744d00be78c5` |
| P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie Univ. 2011 (figshare 19441907) | https://ndownloader.figshare.com/files/34541747 (`02whole.pdf`) | Chapter 6 (pp. 97-107, "IRDCS with only odd moduli"), §2.4 divisibility passages | `0d1f003a77a02f33a58705c90ca590c86dd27db8052741bf3c3f8b6084a980c8` (same hash as the 2026-09-25 repository audit) |
| MathOverflow 462981, community-wiki answer by G. Myerson (last edit 2026-08-17) | https://mathoverflow.net/questions/462981 | Q1-Q4 and the updates of 2026-08-09 and 2026-08-16, plus comments | `c9cd47d74ce036287963cd6ed735bec287a15e4eaffd51519f9971758eb35134` (HTML, fetched 07:12 UTC) |

**Emanuel 2012 / thesis Ch. 6 (odd IRDCS), exact content.**
* Definition = MPS IRDCS (distinct moduli, exact cover of [1,n], every class >= 2 points), "odd" = every modulus odd.
* Exhaustive search: shortest odd IRDCS has length 83, unique up to reversal, min modulus 9, heft 1.02042, order 27.
* **Theorem 2 (= thesis Thm 6.1): odd IRDCS exist for lengths 83 to 101 inclusive.** Exhaustive counts (with
  reversals): n=84: 14 (7 up to reversal); 85: 80; 86: 382; 87: 474; 88: 152; 89: 80; 90: 4. For n >= 91 one example per
  length (Knuth DLX); for n = 99 (second example), 100, 101 the search *assumed the middle position is covered by 9*.
  Examples are printed in compact notation for 90, 91-101 (thesis) and are re-verified in `certs/emanuel/` (see §3).
* Every odd IRDCS in the exhaustive range 83..90 has minimum modulus 9 (thesis tables).
* **Open questions (Emanuel 2012 §2, verbatim in substance):** (E1) "Is it true that all odd IRDCS must use moduli at
  least as large as 9?" (E2) is the middle position always covered by 9, and why? (E3) the number of odd IRDCS decays
  from 87 to 90 "so we do not know what is happening for larger lengths"; (E4) "Are there any odd IRDCS with heft less
  than 1?" Nothing in the paper or thesis asserts existence for any length > 101 or for all large lengths.

**MathOverflow 462981 (Myerson's answer, community wiki).** Q1 (>= 3 hits) and Q2 (m_1 >= 3 for every n >= 17) are
stated without solution. Q3 ("Is there, for some n, a cover of length n with every modulus a multiple of 4?") has the
update of **9 August 2026**: *a positive answer with n = 344 and 50 distinct moduli, all divisible by 4*, compact
notation printed; "found by OpenAI Codex after a prompt from Josiah Wilson on 20 July 2026. No earlier example is known
to us; references to prior or smaller constructions are welcome." Myerson (comment 2026-08-09): "The update 9 August 2026
is not my work. I checked it and approved it." So Q3 is answered by **one length only (344)**; no statement about
other lengths, about all large lengths, about 8 | m, or about general k. Q4 (heft) update of 2026-08-16.

**MPS 2009 (via the repository audit `research/PRIOR_ART_AUDIT_2026-09-25.md`, primary source read there).**
Open Problem (3): "does an IRDCS exist with every modulus divisible by k for any value of k?" Doubling gives k = 2; the
three-lane construction from two disjoint IRDCS of length 43 gives k = 3 at length 129. MPS also ask for IRDCS "in which
no modulus is even" (= odd IRDCS, answered by Emanuel at 83..101).

**Searches for later work (2026-09-26):** WebSearch for "Odd incongruent restricted disjoint covering systems",
"incongruent restricted disjoint covering" 2025/2026, "restricted disjoint covering" 2025/2026, the Codex/Josiah Wilson
note: only MPS 2007/2009, Emanuel 2011/2012, OEIS A123298, MathOverflow 462981 and unrelated classical covering-system
papers (Hough-Nielsen restricted divisibility, Balister et al. odd coverings) were found. OpenAlex was rate-limited and
the arXiv API returned empty responses (recorded as not checked today); the repository audit of 2026-09-25 found no
citations of Emanuel 2012 in Semantic Scholar/OpenCitations/OpenAlex. The Codex certificate/note mentioned on MO was
not located by search.

**Openness verdict (label: `OPEN_AS_FAR_AS_FOUND_2026-09-26`, not a proof of openness):**
* "odd IRDCS for every n >= N0": no source claims it; the only positive data are 83..101 (Emanuel). Emanuel explicitly
  says he does not know what happens beyond 101.
* "every modulus divisible by 4 for every large n", "by 2^k", "by k (k >= 4)": no source claims any length except 344
  (k = 4). For k = 3 the repository's T2-R05 work (repository P05) gives all n >= 109 (and 98..107), `PROOF_DRAFT`.
* Emanuel's questions E1 (min modulus 9) and E4 (heft < 1) are explicitly open in the 2012 paper.

## 2. Lane-lifting design
_(in progress)_

## 3. Base certificate search (computations; all single-threaded)

### 3.1 Tools
* `t2n01_check.py` — own exact checker (definition check + stepping check must agree; family predicates
  odd, div:K, v2:J, ...; normalisation 1 <= a <= m required). Every certificate is also run through
  `verifiers/p05_verify.py --min-modulus M` (repository verifier; it checks the IRDCS definition and a minimum modulus,
  not divisibility/parity, which `t2n01_check.py` checks).
* `t2n01_published.py` — decodes the compact/alternate notations printed by Emanuel and by MathOverflow.
* `t2n01_search.py` — CP-SAT model (as src/p05/base_search.py, with a modulus predicate), 1 worker.
* `t2n01_sat.py` — same model as CNF (sequential-counter at-most-one), solved by the `cadical` 1.7.3 binary with -t.
* `t2n01_dlx.c` — dancing links (Algorithm X, MRV, random row order, restarts).
* `t2n01_lanes.py` — lane search for "every modulus divisible by q": one lane = single class (r,q), one lane fixed to a
  doubling-chain cover, remaining lanes solved by SAT with pairwise disjoint lane-modulus sets; lifted and checked.
* `t2n01_extend.py` — solver-free: re-reads a certificate's classes as residue classes of Z and tests all nearby
  intervals [s, e] for exactness (gives neighbouring lengths for free).
* `search_ledger.jsonl` — one JSON line per solver run (status, time, seed, constraints).

### 3.2 Pilot and published examples (2026-09-26 07:30-07:55 UTC)
* All published odd IRDCS decode and verify (`certs/emanuel/`, 22 files: 83, 84 (13 + reversed 83 extension), 90a,
  90b, 90a read at 91-94, 91, 92, 93, 93->94, 94, 95, 96, 97, 98, 98->99, 99, 100, 100->101, 101); min modulus 9 in all.
  So Emanuel's Theorem 2 (83..101) is independently re-verified from his printed data (`VERIFIED_FINITE_RESULT`, prior
  art). `t2n01_extend.py` (window 6) finds no extension of any published example beyond 101.
* The MathOverflow length-344 cover decodes and verifies (`certs/mo344/n0344.json`). Its lane structure mod 4: lane 1 =
  single class (1,4); lanes 2, 3, 4 carry IRDCS of length 86 with pairwise disjoint lane-modulus sets
  {2,4,8,24,32,40,48,72} (= doubling chain 2,4,8 over 8*{3,4,5,6,9}, the length-11 IRDCS), {3,6,9,12,18,27,34,36,37,41,
  42,44,45,47,60}, {5,10,19,...,85}.
* **CP-SAT with one worker is too weak**: odd n = 83 UNKNOWN after 120 s, n = 82 UNKNOWN after 60 s (seed 1).
* DLX (MRV, random order, restarts): no odd solution in 30 s for n = 85, 87, 89 (hundreds of solutions exist) nor
  in 20 s for 150, 200, 300. Abandoned.
* SAT: python-sat's CaDiCaL 1.5.3 found odd n = 87 in 23.1 s and odd n = 150 in 6.6 s (scratch run, not stored; the
  150 solution had minimum modulus 11). The cadical 1.7.3 binary then failed on odd n = 150 with seeds 0-5
  (8-30 s each): heavy-tailed run times. The in-process python-sat interrupt did not stop CaDiCaL; one run
  (odd, n = 200/150 with a modulus in {3,5,7} forced, 45 s limit) was killed by the outer timeout after 200 s with no
  answer (lost CPU recorded here; nothing concluded).
* Flat SAT for all-divisible-by-4 at N = 200, 240, 280, 320: UNKNOWN after 25 s each.

### 3.3 All moduli divisible by 4 (lane search, cadical 1.7.3, seed 0)
| N | lane lengths | lanes | result | time |
|---|---|---|---|---|
| 344 | 86,86,86,86 | 1 = single, 2 = chain {2,4,20,...}, 3-4 SAT | **SAT**, 54 classes (`certs/div4/n0344.json`, differs from the MO cover) | 51.5 s |
| 320 | 80,80,80,80 | 1 = single, 2 = chain, 3-4 SAT | **SAT**, 51 classes (`certs/div4/n0320.json`) | 48.1 s |
| 300 | 75,75,75,75 | same | UNKNOWN (70 s limit) | 70.0 s |

`certs/div4/n0320.json`: lane-modulus sets lane 1 {1}; lane 2 {2,4,12,24,28,32,36,44,64}; lane 3 {8,11,13,15,17,19,20,21,
22,23,25,26,30,35,38,39,40,45,46,49,50,51,52,62}; lane 4 {3,6,9,18,27,29,31,33,34,37,41,42,43,47,48,53,54}.
Verified: `t2n01_check.py --family div:4` ACCEPT; `verifiers/p05_verify.py --min-modulus 4` ACCEPT (exit 0), and an
inline all(m % 4 == 0) check. **`VERIFIED_FINITE_RESULT`: an IRDCS of length 320 with every modulus divisible by 4
exists.** Novelty: MathOverflow (fetched 2026-09-26) knows only 344 and invites smaller examples -> `POTENTIALLY_NOVEL`
(minimality of 320 NOT claimed; 300 is merely unresolved).

## 4. Consequences (divisible by 2, 4, 2^k, k)
_(in progress)_

## 5. Failed designs
_(in progress)_

## 6. Session 2 (resumed 2026-09-26 ~11:40 UTC after the usage-limit cut-off)

Re-read: this log, `search_ledger.jsonl`, all tool scripts. Heft definition re-checked in the sources:
MathOverflow 462981 (Myerson's answer, fetched copy of 2026-09-26): "Given a cover, we let h = sum_1^r m_i^{-1}, and
call h the heft of the cover"; Emanuel 2012 uses the same word with the same values (length-83 odd IRDCS: heft
1.02042). So **heft = sum of the reciprocals of the moduli**; E4 asks for an odd IRDCS with sum 1/m_i < 1 (Emanuel
2012 §2: "Every odd IRDCS found to date has heft at least 1.003 ... Are there any odd IRDCS with heft less than 1?").
E2 wording (Emanuel 2012 §2, verbatim in substance): "all of the odd IRDCS found, excluding those of length 90, use the
modulus 9 to cover the middle position. Is there a good reason for this, or is it just chance?" (so length 90 is
already an exception in Emanuel's own data; for even n there are two middle positions n/2 and n/2+1, see §6.x).

CPU accounting for this session is kept in `cpu_budget_session2.txt` (sum of solver wall-clock times, 1 thread).

### 6.1 New tools (session 2)
* `t2n01_multi.py` — randomized-restart SAT driver: CNF rebuilt per try with a seed-dependent permutation of the
  variables/clauses, cadical options per try, forced classes (`--force A M`), `--full` (only "full" classes, see §6.5),
  exact-bookkept heft bound (`--heft-lt`, pseudo-Boolean constraint by an ordered decision diagram; tested against
  brute force on 40 random small instances, 0 mismatches), one ledger line per try, CPU seconds appended to
  `cpu_budget_session2.txt`.
* `t2n01_lns.py` — large-neighbourhood search across lengths: place a known cover of length n0 on [1, n1] with a shift,
  keep a subset of its classes (small-modulus "core", or random subsets), let SAT complete the rest (short limits).
  `--adaptive`: random source from a pool of nearby lengths, random shift, k random small classes fixed, k adapted
  (down after quick UNSAT, up after UNKNOWN); optional heft bound.
* `t2n01_pysat_run.py` — runs one python-sat back-end on a DIMACS file (always under the shell's `timeout`).

### 6.2 E3 (odd IRDCS of lengths > 101): results
LNS walk from Emanuel's length-101 example (`certs/emanuel/n101_101.json`), 2026-09-26 ~11:50 UTC:
| n | from | neighbourhood | fixed classes | solver time | cert |
|---|---|---|---|---|---|
| 102 | 101 | core T=33, shift 0 | (5th try) | < 0.1 s | `certs/odd/n0102.json` |
| 103 | 102 | core T=45, shift 0 | 1st try | < 0.1 s | `certs/odd/n0103.json` |
| 104 | 103 | core T=45, shift 1 | 2nd try | < 0.1 s | `certs/odd/n0104.json` |
| 105 | 103 | core T=19, shift 2 (walk 2, pool of sources) | 5 | 0.5 s | `certs/odd/n0105.json` |
| 106 | 105 | core T=19, shift 0 | 9th try | 0.7 s total | `certs/odd/n0106.json` |
All five pass `t2n01_check.py --family odd` and `verifiers/p05_verify.py --min-modulus 3` (exit 0) (all certificates re-run in §6.8).
Minimum modulus 9 in all five; hefts 1.01834 (102), 1.01834 (103), 1.01808 (104), 1.01657 (105), 1.00568 (106).
`t2n01_extend.py 6` on 102..106: no length beyond 106.

Failures (all logged in the ledger): LNS 107..110 (walk: 118 tries / 191 s at 107; adaptive: ~26 s each at 107,
108, 109, 110 from sources 103..106): neighbourhoods with >= 7 fixed classes are UNSAT in < 0.3 s, with <= 6 fixed
classes UNKNOWN at 2-4 s. Plain randomized SAT (1 try x 6 s, cadical --sat) at n = 110, 115, ..., 200 (step 5, 150
excluded): all 18 UNKNOWN. n = 150: 4 x 8 s (--sat --phase=0), 5 x 8 s (python-sat kissat404, cadical195, cadical153,
maplechrono, glucose4 on one CNF), 2 x 10 s (--full): all UNKNOWN. So the length-150 hit of session 1 (6.6 s) was
luck; plain SAT at 107..200 is out of reach at a few seconds per try.

### 6.3 E1 (a modulus 3, 5 or 7 in an odd IRDCS): attempts so far
* n = 180, class (2,3) forced: 2 x 12 s UNKNOWN. n = 120, (4,7) forced: 8 s UNKNOWN; n = 150, (4,7): 8 s UNKNOWN;
  n = 150, (3,5): 8 s UNKNOWN.
* Capacity heuristic (not a proof): with (r,7) forced, every other class with >= 7 points must have 7 | m, so at
  n = 150 only odd moduli >= 21 are usable; the maximal point counts sum_{odd m in [21,149]} ceil(150/m) ~ 188 exceed
  the 128 points to cover, so length 150 is not excluded by counting. With (r,3) forced every class with >= 3 points
  must have 3 | m (the rest are 2-point "cross" classes between the two other lanes); counting is tight at n ~ 150.
* Pure lane lifting (single class (r,3) + lifts of two odd IRDCS with disjoint modulus sets on the other two lanes)
  would need two odd IRDCS with disjoint modulus sets at the lane length L; both need heft ~1 from odd moduli >= 9
  (if E1 is true for them), and sum_{odd m in [9, L]} 1/m ~ (1/2) ln(L/9) reaches 2 only near L ~ 490, i.e. n ~ 1500.
  So the lifting route to E1 is out of computational reach; E1 needs non-lift ("cross-class") covers.

### 6.4 E4 (odd IRDCS with heft < 1): attempts so far
* Heft-constrained adaptive LNS (`t2n01_lns.py --adaptive --same-length --heft-lt 1`, sources = every odd certificate
  within +-2 of the target, k0 = 10, 2 s per try, ~9 s per target) at n = 106, 105, ..., 97: no cover with heft < 1
  (neighbourhoods UNSAT or UNKNOWN). `t2n01_multi.py --full` (only "full" classes, which forces heft <= 1) at n = 150:
  2 x 10 s UNKNOWN.
* Useful identity (elementary): for a class (a, m) with N points in [1, n], put e = N - n/m. Then sum_i N_i = n gives
  heft = 1 - (sum_i e_i)/n, and e > 0 iff a + (n - last point) < m. So heft < 1 iff the "full" classes win: 2-point
  classes with m > n/2 have e = 2 - n/m > 0, 2-point classes with n/3 < m < n/2 have e < 0 (these "wasteful"
  classes, e.g. moduli 35..49 at n = 101, are what pushes all known odd covers above heft 1).
* Lowest heft among the odd covers known to us: 1.00568 (n = 106, ours); Emanuel: "at least 1.003" for his data.

### 6.5 E2 (is the middle position always covered by 9?)
Reading "middle position" as x = (n+1)/2 for odd n (Emanuel's thesis §2: "n = 2r - 1 ... the middle position,
position r") and x in {n/2, n/2+1} for even n, the moduli covering the centre in the certificates are:
| n | cert | centre -> modulus |
|---|---|---|
| 83 | Emanuel (unique up to reversal) | 42 -> 11 (9 covers 41) |
| 84 | 13 + length-83 | 42 -> 9, 43 -> 11 |
| 90 | 90a / 90b | 45 -> 45, 46 -> 19 |
| 91 | 91 / 90a read at 91 | 46 -> 23 / 46 -> 19 |
| 92 | 92 / 90a | (46,47) -> (13,29) / (19,15) |
| 93 | 93 / 90a | 47 -> 15 / 47 -> 15 |
| 94 | 94 / 93-as-94 / 90a | (47,48) -> (17,25) / (35,15) / (15,35) |
| 95, 96, 97 | Emanuel | 48 -> 17; (48,49) -> (15,19); 49 -> 15 |
| 98, 99 | 98 / 98-as-99 / 99 | (49,50) -> (29,17); 50 -> 29; 50 -> 33 |
| 100, 101 | Emanuel | (50,51) -> (29,9); 51 -> 9 (101) and 51 -> 29 (100-as-101) |
| 102 | ours | (51,52) -> (9,47) |
| 103 | ours | **52 -> 47** (9 covers 51) |
| 104 | ours | (52,53) -> (9,47) |
| 105 | ours | 53 -> 9 |
| 106 | ours | (53,54) -> (9,53) |
So under this literal reading the centre is covered by 9 only in some examples (84, 100, 101, 102, 104, 105, 106), and
Emanuel's own printed length-83 example already has 11 at the centre (read directly from his "alternate notation",
which lists the covering modulus position by position: position 41 -> 9, position 42 -> 11). Hence E2 cannot be meant
literally for the printed examples (the thesis says only that every exhaustively searched length other than 90 "had at
least one solution with middle modulus 9"). Our odd length-103 cover has the centre covered by 47. Label:
`EXPERIMENTAL_OBSERVATION` (data table; no claim about Emanuel's intended convention).

### 6.6 Every modulus divisible by 4: new lengths (session 2)
* **Solver-free window extension** (`t2n01_extend.py 8`, the classes read as residue classes of Z, every window
  [s, e] with |s - 1| <= 8, |e - n| <= 8 tested): n0320 -> 314..323; our n0344 -> 342, 343, 345..349; the MathOverflow
  n0344 -> 341..343, 345..347 (`certs/div4_ext/`). W = 30 gives nothing more.
* **Adaptive LNS with family div:4** (`t2n01_lns.py --family div:4 --adaptive`, pool = all div-4 certificates within
  +-10, k0 = 25, 2 s per try): 340, 339, 338, 337, 336, 335, 334, 333, 332, 331, 330 (each in < 1 s of solver time,
  walking down from the 344 family), then 329, 328, 327, 326 (<= 6 s each); 325 and 324 FAILED (10 s each);
  313 FAILED (10 s). Window extension of 326..340 gives nothing new (only lengths inside 326..343).
* Lane SAT (`t2n01_lanes.py`, 1 = single, 2 = chain, 3-4 SAT) at N = 332: UNKNOWN at 60 s (the LNS then found 332).
* Odd-lane design (`t2n01_div4_odd.py`: single + lifted odd IRDCS + lifted doubling chain + one SAT lane) at N = 360:
  2 x 10 s UNKNOWN; the odd lane takes almost all odd moduli >= 9, which pushes the last lane into an all-even,
  Div4-like structure. Sequential / random-split lane SAT (`t2n01_div4_seq.py`) at N = 300: 40 + 34 cheap attempts,
  all failed (last lane UNSAT, or UNKNOWN at 1-2 s). Recorded as failed designs.

## 7. Theory: lane-lifting systems (session 2)

### 7.1 Lane lemma (as T2-R05 Lemma 2.3; MPS)
For q >= 2 and N, lane r (1 <= r <= q) = {x in [1, N] : x = r mod q} has l_r = floor((N - r)/q) + 1 points. If C is an
IRDCS of [1, l_r], the classes (r + q(c-1), q d), (c, d) in C, partition lane r and each has as many points as (c, d)
has in [1, l_r]; the single class (r, q) ("lane modulus 1") covers lane r (>= 2 points iff l_r >= 2). So "single class
on one lane + lifts of IRDCS on the other q - 1 lanes" is an IRDCS of length N iff the lane-modulus sets of the lane
covers are pairwise disjoint. All moduli are divisible by q, and all are odd iff q and all lane moduli are odd.

### 7.2 Designs that work (for comparison)
* Every modulus even (k = 2): doubling {(1,2)} + 2*C(floor(N/2)) (MPS).
* Every modulus divisible by 3: M3 = single(3) + 3*N3 + 3*M3, N3 = {(1,2)} + 2*N3 ("no modulus divisible by 3"); the
  two lane families are separated a priori (3 | m versus 3 does not divide m). T2-R05 (PROOF_DRAFT) gets all n >= 109.
* **Lemma C (every modulus divisible by 4, conditional on odd IRDCS; `PROOF_DRAFT`).** Suppose odd IRDCS exist for
  every length >= a, and IRDCS with every modulus divisible by 4 ("Div4") exist for every N in [N1, 4 N1 + 3], where
  N1 >= 2a. Then Div4 IRDCS exist for every N >= N1.
  Proof. Induction on N >= 4 N1 + 4. Every lane mod 4 has length l_r >= floor(N/4) >= N1 + 1 and < N. Put the single
  class (r0, 4) on one lane; on a second lane the lift of an odd IRDCS O of length l_r1 (exists: l_r1 >= N1 + 1 > a);
  on a third lane the lift of E = {(s, 2)} + 2*O' where (s, 2) is the single class of lane s mod 2 of [1, l_r2] and O'
  an odd IRDCS of the other half-lane (length >= floor(l_r2/2) >= N1/2 >= a) -- all moduli of E are = 2 mod 4; on the
  fourth lane the lift of a Div4 IRDCS F of length l_r3 (induction). Lifted moduli: 4 and 4*odd (v2 = 2; 4d != 4 as
  d >= 3), 8 and 8*odd (v2 = 3), 16*... (v2 >= 4): pairwise distinct; every class keeps >= 2 points. QED.
  The same 2-adic "slots" (v2 = 0, 1, >= 2) are the natural separation; a scheme for 8 | m via lanes mod 8 needs 7
  pairwise disjoint lane families, i.e. several pairwise disjoint ODD families (e.g. slots v2 = 0 twice), which is
  exactly what Theorem A below rules out for lifting systems.

### 7.3 Theorem A (no lane-lifting proof of "odd IRDCS for all large n"; `PROOF_DRAFT`, short)
Setting. A *family* F assigns an IRDCS F(n) to every large n. A *single-class rule* for F with factor q and lane
families G_1..G_{q-1}: F(n) = {(r0, q)} + sum_i q*G_i(l_{r_i}). *A priori separation*: every family F has an admissible
set A_F of integers containing every modulus of every F(n), and in every rule the admissible sets of the lane families
are pairwise disjoint (this is what makes a rule valid for all n at once: valuation slots, divisibility classes, etc.).
A *lane-lifting system* is a finite set of families, each produced at every sufficiently large length by one of
finitely many single-class rules whose lane families are in the system (finitely many base covers below).
**Theorem A.** No family of a lane-lifting system consists of odd IRDCS at all large lengths.
Proof. Suppose not. Let Q be the largest factor of a rule that some odd family uses at arbitrarily large lengths; Q is
odd (the single class (r0, Q) belongs to an odd IRDCS), Q >= 3. Take such an odd family F and rule. Its Q - 1 lane
families are used at arbitrarily large lengths and have odd covers there (Q d odd => d odd), so each G_i uses, at
arbitrarily large lengths, some rule of factor q_i: q_i is odd, 3 <= q_i <= Q (maximality of Q), and q_i is in A_{G_i}
(the single class of that rule). The A_{G_i} are pairwise disjoint, so q_1, ..., q_{Q-1} are Q - 1 distinct odd
integers in [3, Q]; there are only (Q - 1)/2 such integers. Contradiction. QED.
Scope: the theorem does NOT cover (i) rules without a single class (all q lanes lifted; then q pairwise disjoint lane
families are needed), (ii) schemes that check disjointness separately for every n (no uniform separation), (iii)
constructions that are not lifts at all (e.g. covers with "cross" classes that meet several lanes). Any proof of
"odd IRDCS for every n >= N0" (Emanuel's E3 in its strong form) must use (ii) or (iii) or rules of type (i).

### 7.4 Exhaustive search over small systems (`t2n01_systems.py`; `EXPERIMENTAL_OBSERVATION`/finite check)
Model: K families, each with ONE rule (single-class with q - 1 distinct lane families, or optionally without single
class with q distinct lane families); admissible sets = least fixed point A_i = {q_i (if single)} + {base_i} +
union_j q_i*A_j, where base_i is a generic symbol for the moduli of family i's base covers (lifts keep the symbol);
conflict = a common element of two lane families of one rule (checked up to 1000; a found conflict is exact).
Multi-rule families reduce to single-rule ones (dropping rules only shrinks the A's), so the search is complete for the
stated K. Results (2026-09-26):
* single-class rules only, K <= 4 (all 50,625 systems for K = 4, bases ignored): conflict-free systems with a family
  whose admissible set is inside 3Z exist from K = 2 on (N3 + M3 = the T2-R05 system); **none with an all-odd family
  and none with a Div4 family**;
* single-class rules and rules without single class, K <= 4 (factors <= 4), generic base symbols
  (`t2n01_systems.py 1000 dfs 4 nosingle`): **no conflict-free
  system with a Div4 family or an odd family** (6,580 and 30,885 DFS nodes);
* single-class rules, K = 5 (factors <= 6), bases ignored (`t2n01_systems.py 1000 dfs 5 nobase`, depth-first with exact
  pruning): **no conflict-free system with a Div4 family (294,882 nodes, 17.5 s) or with an odd family (729,631
  nodes, 44.6 s)**. Ignoring bases only removes conflicts, so this also holds with any base covers. (A rerun with
  generic base symbols was stopped after ~260 s; it is not needed for the statement.)
* caveat: one rule per family and a priori separation are part of the model; per-length disjointness checks and
  non-lift constructions are outside it (as in Theorem A).
So within these bounds, Div4-for-all-large-N cannot come from a closed lifting system; Lemma C shows what an external
odd supply would give.

### 6.7 E1: the modulus 3 cannot occur for lengths <= 112 (solver result)
`t2n01_e1_sweep.py 3 83 130 5`: for every n and every residue r of the class (r, 3) (up to the reversal
x -> n+1-x, which maps (r,3) to the class of n+1-r), the odd model with (r, 3) forced was given to cadical 1.7.3
(--unsat, 5 s). **UNSAT for every residue at n = 83..112, 114, 117** (max 4.0 s per run, 96 runs, 176.6 s in total);
UNKNOWN (5 s) for at least one residue at n = 113, 115, 116, 118..130; no SAT. Cross-check with a second solver
(python-sat kissat 4.0.4, same CNF, 12 s limit) at n = 91, 95, 100, 103, 106, 107, 109, 110, 111, 112 (all residues up
to reversal): UNSAT in every case (<= 3.6 s). Together with Emanuel's exhaustive result "no odd IRDCS of length < 83"
(prior art, not re-verified here): **no odd IRDCS of length n <= 112 uses the modulus 3** -- label
`EXPERIMENTAL_OBSERVATION` (two SAT solvers agree; no DRAT/LRAT proof archived; the encoding is the one that produced
the verified certificates 102..106). This extends, for the modulus 3 only, Emanuel's exhaustive observation (min
modulus 9 for n = 83..90) to n <= 112. Moduli 5 and 7: n = 100 with (1,5), (3,5), (1,7), (4,7) forced: UNKNOWN at
10 s each -- open even at n = 100. E1 itself (moduli 3, 5, 7 for all lengths) stays OPEN.

### 6.8 Verification of every certificate (2026-09-26, end of session 2)
`t2n01_manifest.py` re-checks all 122 certificate files under `certs/` with `t2n01_check.check` (family odd or div:4
by folder) and with `verifiers/p05_verify.py --min-modulus 3|4`; **122 accepted by both, 0 failures**; sha256 of every
file in `MANIFEST.tsv`. A third inline check (coverage array, hits >= 2, distinct moduli, parity/divisibility,
normalisation) on the 41 session-2 files (odd 102..106, div-4 files): all OK.

### 6.9 CPU accounting, session 2
Solver wall-clock seconds (single-threaded) from `cpu_budget_session2.txt`: ~1716 s (28.6 min), including ~340 s of
pure-Python systems search; Python-side CNF building adds a few minutes. Stopped runs: the div-4 LNS walk below 313
was killed by hand during n = 309 (its partial tries appear only in the CPU file, not in the ledger); the K = 5
systems DFS with base symbols was killed after ~260 s (the K = 5 run without base symbols finished: §7.4).

## 8. Status at the end of session 2 (2026-09-26)
| item | status | label |
|---|---|---|
| E3: odd IRDCS of lengths 102, 103, 104, 105, 106 | certificates `certs/odd/`, 2 checkers | `VERIFIED_FINITE_RESULT`; `POTENTIALLY_NOVEL` (Emanuel 2012 knows 83..101 and says he does not know what happens beyond; nothing later found) |
| E3: 107..200 | not found (LNS wall at 107; plain SAT fails at 6-10 s per try for 110..200) | open |
| E3 strong form (all n >= N0) | Theorem A: impossible by type-separated single-class lane lifting | `PROOF_DRAFT` (Theorem A), problem open |
| E1: modulus 3 at lengths <= 112 | impossible (2 solvers) | `EXPERIMENTAL_OBSERVATION` |
| E1: moduli 5, 7; modulus 3 beyond 112 | open | -- |
| E2 | literal reading already fails in Emanuel's own length-83 example; our length-103 cover has 47 at the centre | `EXPERIMENTAL_OBSERVATION` |
| E4 | no odd cover with heft < 1 found (lowest known: 1.00568 at n = 106, ours) | open |
| every modulus divisible by 4 | lengths 314..323 and 325..349 (35 lengths; 324 not found; 344 was known) | `VERIFIED_FINITE_RESULT`; `POTENTIALLY_NOVEL` except 344 (`PRIOR_ART_FOUND`, MathOverflow 2026-08-09) |
| Div4 for all large N | Lemma C: follows from odd IRDCS for all large n + a finite base range; small closed systems cannot do it (§7.4) | `PROOF_DRAFT` (Lemma C); problem open |

Next steps: (1) E3 beyond 106 needs either a much stronger search (portfolio with long runs, or a DLX/SAT hybrid that
fills from the centre as Emanuel did) or a new construction; (2) certify E1-modulus-3 with DRAT proofs for n <= 112
(small instances) and push the sweep further with longer limits; (3) Div4 at 324 and below 314 (LNS with longer
limits, or a lane SAT seeded at 300-312 followed by window extension); (4) E4 at larger lengths once odd covers there
exist; (5) expert review of Theorem A / Lemma C.
