# Statement-fidelity memo: F06 (helix family) and F09 (swap-schedule instances) vs the A357269 / Knuth question

Opportunity: PS-L041 · Date: 2026-10-03 · Brief §9 statement-fidelity check · Checker:
`verification/check_fidelity.py` (output `verification/check_fidelity.out`, PASS).
Author: a separate research-agent session (Claude). It is not the session that produced F06/F09, but it is the same
model family, so it is correlated with them.

## 1. The question, as stated in the sources on file

**OEIS A357269** (saved as `literature/A357269.txt`, rev. #30, May 2025; quoted verbatim):

> %N A357269 Maximum number of stable matchings in the stable marriage problem of order n.
> %C A357269 Finding a(n) (denoted f(n) in the literature) is a research problem posed by Knuth in 1976 and reiterated
> by Gusfield and Irving in 1989.
> %C A357269 A357271 gives lower bounds for a(n) reported by Thurber, previously known to be exact up to n=4, [...]

The DATA line is 1, 2, 3, 10, 16, so exact values are known only for n <= 5. The references are D. E. Knuth,
*Mariages Stables*, 1976 (Research Problem #5), and Gusfield-Irving 1989 (Open Problem #1).

**What "the stable marriage problem of order n" means.** The OEIS entry gives no formal definition. The standard
definition is used by Knuth 1976, Gusfield-Irving 1989 and Thurber 2002: n men and n women; each person has a
**complete, strict** preference list, i.e. a total order with no ties, over all n members of the other sex; a
perfect matching M is **stable** iff there is no **blocking pair** (m, w), not matched to each other in M, such that m
strictly prefers w to M(m) and w strictly prefers m to M(w). f(n) is the maximum, over all such instances, of the
number of stable matchings. `UNVERIFIED_FROM_MEMORY`: Knuth's French text and the Gusfield-Irving book were not
re-read in this run, so this paragraph is a recalled paraphrase, not a quotation. Two pieces of on-file evidence
support it:
(i) A357269's own comments count "reduced instances of order 5" against A351409 (the total number of instances).
That count is only meaningful for complete strict lists.
(ii) The Ong et al. file (below) uses n x n ranking tables in which every man ranks every woman, and vice versa,
with distinct ranks.

**Ong et al. 2025 lower-bound file** (OEIS A357271 linked file a357271_1.txt, saved as
`literature/oeis_a357271_1_ong2025.txt`; quoted verbatim from its header):

> ranking tables (not preference lists) for new best-known lower bounds (lb) for the number of stable matches for
> order n, lb(7)=81 (previously 71) lb(9)=365 (previously 330) lb(11)=1690 (previously 1231) lb(13)=7123 (previously
> 6720) lb(15)=27059 (previously 25011, or 26424 shown in A371810)
>
> For example, in order 7 below, the "1,5" in row 3, column 4 means that Man 3 ranks Woman 4 as his 1st choice,
> and she ranks him as her 5th choice.
>
> The assignments to n, rankWomen, and rankMen allow this file to work with the MiniZinc Stable-Marriage program
> that counts stable matches, shown in The MiniZinc Handbook, Listing 2.2.12, stable-marriage.mzn [...]

So the published values use exactly the model above, written as rank matrices. From the order-7 block, rankMen[m][w]
is the rank man m gives woman w, and rankWomen[w][m] is the rank woman w gives man m. Rank 1 is best, and every row
is a permutation of 1..n. The stability notion is the one in the MiniZinc model, i.e. no blocking pair (the model
text was not re-read: `UNVERIFIED_FROM_MEMORY`). As a calibration, our counters reproduce 81, 365, 1690, 7123 and
27059 from this file, which means our counting uses the same stability notion:
- `verification/uncorrelated/recount_results.tsv` (clingo and CaDiCaL, independent parser): all 5 values, MATCH.
- `red_team/L041defects_v8tfe7/rt_calib_ong.out` (SAT): n = 7, 9, 11, 13.

## 2. Our instances, and the claims they support

**File convention** (F03/F04/F06/F09): first data line n; then n rows of men's preference lists over women; then n
rows of women's lists over men. Entries are 1-based and listed best first; `#` lines are comments. This is a
preference-list encoding. It is the inverse permutation of each row of the Ong ranking tables. The checker converts
every instance to rankMen/rankWomen and back, without loss. The independent replicator's control
(`uncorrelated/RECOUNT.md`, FORMAT rows) shows that only this reading reproduces the expected counts.

**Checker output** (`check_fidelity.out`):

| check | result |
|---|---|
| instance files scanned (F03: 2, F04: 1, F06: 9, F09: 4) | 16 |
| every file: n men and n women, exactly 2n rows of n entries | 16 / 16 |
| every row is a permutation of 1..n (complete list, no repeats, so strict with no ties; no 0-based or out-of-range entries) | 340 / 340 lists |
| ranking-table (Ong convention) round trip | 16 / 16 |
| listed stable matchings: each a perfect matching, none repeated, no blocking pair (standard definition, all pairs) | 60227 matchings in 9 files |
| listed count = count claimed in the file header (F03 83/85, F04 388, F09 420/1855/9936/37622) | 7 / 7 headers with a claim; the F06 headers give the target poset, not a count, so their counts are in F06's FINDING.md |

The checker does not show that the lists are *complete* sets of stable matchings. Completeness is established
elsewhere:
- `verification/check_f09.py`: lattice counter, DFS, and C brute force over all n! matchings for n = 9 and 11.
- The red-team SAT enumeration, which finds exactly the listed sets for all four F09 instances.
- `uncorrelated/recount_results.tsv`, which covers F03, F04 and F06 n = 3..19.
- `check_f09_realisation.py`: for F09, {M_I} equals the listed set, and the PROOF_realisation theorem identifies
  {M_I} with the full stable set.

## 3. Fidelity verdict

* **Same problem:** yes. n men and n women, complete strict lists, stability means no blocking pair, and the
  quantity counted is the number of stable matchings. All 16 instance files satisfy the format conditions
  mechanically.
* **What is claimed:** lower bounds only:
  - F09: f(9) >= 420, f(11) >= 1855, f(13) >= 9936, f(15) >= 37622.
  - F06: f(2k+1) >= #ideals H(2k^2; k, k+1), e.g. f(17) >= 154684 and f(19) >= 666498. For n = 17 these are below
    published values (Ong et al. file / A357271), so they are not improvements.

  A lower bound needs only one valid instance and an exact count of its stable matchings. Both are present.
* **Not claimed, and must not be claimed:** exact values of f(n), or any statement for even n.
* **Comparison targets:** the Ong et al. 2025 file values lb(9) = 365, lb(11) = 1690, lb(13) = 7123 and
  lb(15) = 27059, re-read from the saved file. A357271 (rev. 23) has the older values 330, 1231, 6720 and 25011.
  A357269 has exact data only for n <= 5. So no published *exact* value is contradicted. The F09 numbers exceed the
  best published lower bounds known to us. Not checked: Thurber 2002 full text, Eilers' unpublished work, and any
  2025-2026 literature beyond the short searches recorded in F09's Novelty section.
* **Residual fidelity risks:**
  (a) The model definition is recalled, not re-read from Knuth or Gusfield-Irving (`UNVERIFIED_FROM_MEMORY`).
  Calibration against the published Ong instances makes a mismatch very unlikely.
  (b) Same model family for every agent involved.
