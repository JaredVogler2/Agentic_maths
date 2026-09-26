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
| 105 | 104 | (walk 2) | | | `certs/odd/n0105.json` |
| 106 | 105 | core T=19, shift 0 | 9th try | 0.7 s total | `certs/odd/n0106.json` |
All five pass `t2n01_check.py --family odd` and `verifiers/p05_verify.py --min-modulus 3` (exit 0) (re-run in §6.9).
Minimum modulus 9 in all five; hefts 1.01834 (102), 1.01834 (103), 1.01808 (104), see certs (105), 1.00568 (106).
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
