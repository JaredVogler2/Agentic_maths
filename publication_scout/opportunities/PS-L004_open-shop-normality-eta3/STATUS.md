# PS-L004 status

Track: P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: active · Claim owner: Jared Vogler (pending review)

**Frozen statement (2026-10-02).**
Instance of O3||Cmax: n jobs, 3 machines, job j has operation lengths p_1j, p_2j, p_3j >= 0 (open shop: a job's
operations may be processed in any order, never two at a time; a machine processes one operation at a time; no
preemption). L_i = sum_j p_ij, Lmax = max_i L_i, d_j = sum_i p_ij, dmax = max_j d_j, omax = max_{i,j} p_ij.
LB = max(Lmax, dmax) <= OPT always. The instance is **normal** iff OPT = LB.
eta(3) = Nor(3) = inf{ x : every instance with Lmax >= x * omax is normal }.
For x >= 3 we have dmax <= 3 omax <= Lmax, so in the relevant range normal means OPT = Lmax.
Known (sources: Sevastyanov 2019, SEMR 16, §3.1 and Thm 3, read in full by the scout on 2026-09-27; Sevastianov 1998,
Ann. Oper. Res. 83, only as reported in Sevastyanov 2019): **4 <= eta(3) <= 7**. The lower bound comes from abnormal
instances with Lmax/omax -> 4: the proportionate instance (1,1,1) + 3 x (a,a,a), a = 1 - eps/3. Its integer version
(K,K,K) + 3 x (K-1,K-1,K-1) has ratio 4 - 3/K. The 10-job version (K,K,K) + 3 single-operation fillers of K-1 per
machine has the same ratio. Both were re-derived and checked computationally here (reproduction = level 2).

Finite question frozen for today (done-criterion): for each class
C(N, K, r) = {multisets of 1..N nonzero jobs with integer operations in {0..K}, Lmax/omax >= r}, taken up to
machine permutation, decide normality of every member exactly and report the maximum Lmax/omax over abnormal
members, with all extremal instances.

**Why an agent can win here (§5):** see `lead.md`. Exact normality checks take milliseconds. A certified C screen
classifies about 10^6 instances/s, so exhaustive classes of 10^8 to 10^9 instances fit in one run.

**Strongest prior art (with inspection level):** Sevastyanov 2019 (full text, scout 2026-09-27): eta(3) <= 7 is the
best upper bound, and the exact value is open. Woeginger 2018 STACS (full text, scout) lists it as Open problem 6.
Sevastianov 1998 (metadata only). Kononov–Sevastianov–Tchernykh 1999 (metadata/TLDR only). Today's web check
(2026-10-02, snippets only) found no 2023–2026 work on classical O3 normality. See `deep_dive.md` §2.

**Attack strategies:** A0 pilot (orchestrator, 2026-09-27; being moved to `work/A0_pilot/`): exploratory.
A1 exhaustive classification with a certified screen plus exact CP-SAT: done for 8 classes (see findings).
A2 merge-lemma-irreducible enumeration (rigorous reduction): implemented and tested; pruning only about 3x, so it
does not reach new N.
A3 certificate-guided local search at K = 8..12: see findings.

**Kill criteria (pre-registered 2026-10-02, before the C(6,4), C(7,3) and A3 results were seen):**
1. PRIOR_ART_COLLISION: a full read of Sevastianov 1998, Strusevich 2022 (C&OR 144) and Ahmadian et al. 2021
   (EJOR 295), or of later Chernykh/Sevastyanov work, shows that eta(3) is determined or the window 4..7 has been
   narrowed. Then reframe or kill.
2. PARK: by the end of the 3rd run on this folder, no certified abnormal instance with Lmax/omax > 4 - 3/omax has
   been found in (a) exhaustive classes totalling >= 10^9 canonical instances and (b) >= 4 CPU-hours of
   structured/local search with K in [6, 12], AND no concrete upper-bound route has been written down (a lemma
   that reduces "eta(3) <= r" for some r < 7 to a finite computation).
3. FALSIFIED (claim level): any claimed abnormal instance that fails the independent MILP cross-check, or any
   normal-certificate that fails the definition-level checker, kills that claim. A systematic disagreement between
   the oracles kills the whole classification until it is explained.
4. PARK: the venue check (§14) finds that a finite classification alone is not a publishable unit, and criterion 2
   also holds.

**Evidence so far (files in this folder, checkers, CI runs):** `work/A1_exhaustive/results/*.summary.json`
(counts, extremal instances, runtimes, sha256), `verification/crosscheck_report.json` (MILP cross-check, controls,
enumeration counts), `verification/manifest.sha256`. No CI run.

**Next gate:** see README.md / opportunity.json.

**Human-only items:** obtain and read Sevastianov 1998 (Ann. Oper. Res. 83:179–211; the Springer page is blocked by
a JavaScript challenge) and Strusevich 2022 (paywalled); an expert opinion on whether eta(3) = 4 is believed.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | 0 → 1 | openness: scout's full-text reading of Sevastyanov 2019 §3.1 (2026-09-27), plus today's snippet-level search for 2023–2026 work (nothing found; OpenAlex/S2 rate-limited); `deep_dive.md` §2 |
| 2026-10-02 | 1 → 2 | baseline reproduced: both known abnormal families (ratio 4 - 3/K) decided abnormal by two independent exact oracles for K = 3..8; `verification/crosscheck_report.json` controls |
