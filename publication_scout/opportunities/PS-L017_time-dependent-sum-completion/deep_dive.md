# PS-L017 deep dive: 1|p_j(t) = 1 + alpha_j t|sum C_j

Run: claude/jolly-faraday-q88f9i, 2026-10-04. Sections 1 and 2 were written before the pilot compute (brief §8.1,
"novelty before compute"); sections 3-5 were written after it.

## 1. Frozen statement

Source S1 (Gawiejnowicz & Kurc 2020, J. Scheduling 23(6):733-744, doi:10.1007/s10951-020-00662-7, CC BY 4.0,
full text read 2026-10-04; local copy `literature/gk2020_CC-BY.pdf`, sha256
fe98043878512626089ffe7e2fb9824418903eda48e3fe896f24c8f8d02137ee).

Model, quoted from S1 Sec. 1:
> "Jobs J0, J1, ..., Jn, where n > 2, have to be scheduled on a single machine, starting from time 0. ... The
> processing time of job Jj linearly deteriorates in time and is equal to pj(t) = 1 + αj t, where t is the starting time
> of the job, αj > 0 is its deterioration rate ... Let a◦ = (a0, a1, ..., an) denote the initial sequence of coefficients
> aj = 1 + αj > 1"
> "Cj(aπ) = Cj−1(aπ) + pπj(Cj−1(aπ)) = 1 + aπj Cj−1(aπ), (1) with C0(aπ) = 0 + 1 + απ0 · 0 = 1, since job Jπ0 starts at
> time t = 0." Objective: minimise sum_{j=0}^{n} Cj(aπ). "we assume that ai ≠ aj whenever i ≠ j".

So: start time t0 = 0 (not general), the first job has C0 = 1 whatever its rate, and C_j = 1 + a_j C_{j-1}. The
objective is a sum of n+1 completion times. By Property 1 the largest a is first; the remaining n elements
a = (a1, ..., an) are the decision. (Equivalently C_j = sum_{i=0}^{j} prod_{k=i+1}^{j} a_k.)

Open question (S1 Sec. 2): "Despite so long research history, the time complexity of problem (P) is still unknown. We
only know that Properties 1–3 allow us to decrease the cardinality of the set containing all possible optimal schedules
for (P) from O(n!) to O(2^{n−1}). Hence, finding a new property for (P) is a challenging research task."
Future work (S1 Sec. 7): "Future research may concern the status of time complexity of problem (P) or algorithms that
effectively generate schedules satisfying the new necessary condition of optimality for the problem. Another interesting
topic for future research is development of sub-optimal algorithms for (P), which start with an initial V-shaped
schedule a and applying alternately the cyclic shifts a(q ← r) or a(q → r) generate new V-shaped schedules with lower
and lower total completion times."

Checkable published claims in S1 (the pilot targets; all quoted from the full text):
- C1 Property 1 (Mosheiov 1991): the first job has the maximal rate. Property 2: (a_{π0}, a_{πn}, ..., a_{π1}) is
  optimal whenever (a_{π0}, ..., a_{πn}) is. Property 3: every optimal schedule is V-shaped.
- C2 Theorem 1(i)/2(i): in an optimal a = (a1..an), the minimum a_m has 1 < m < n.
- C3 Theorem 2 (ii): an optimal schedule satisfies (17)
  Δ_{1,m+1}(a) = sum_{j=1}^{m-1} prod_{k=j}^{m-1} a_k − sum_{i=m+2}^{n} prod_{k=m+2}^{i} a_k ≥ 0 and (18)
  ∇_{1,m−1}(a) = sum_{j=1}^{m-2} prod_{k=j}^{m-2} a_k − sum_{i=m+1}^{n} prod_{k=m+1}^{i} a_k ≤ 0.
  V_II(a◦) = schedules satisfying the "second necessary condition" (Theorem 1/2: V-shaped, 1<m<n, (17), (18)).
- C4 Theorem 3(i): for a V-shaped schedule (the proof uses (17)/(18), so in effect for V_II), d_n < m < g_n with
  d_n = n log u/(log u + log v), g_n = 1 + n log v/(log u + log v), u = min a◦_i, v = max a◦_i (i = 1..n).
- C5 Examples 1-5 (Sec. 6): optimal sequences, optimal values (473,945; 1,511,666,077,882; 23,947,081,624,255;
  8.022563e20; 2.311223e25), |V_I| and |V_II| (20; 1,066; 2,060; 1,214; 3,380), each with exactly two optimal sequences
  listed ("Optimal V-shaped sequences are in the form of ... and ...").
- C6 Table 1: average ratios r_II = 100 |V_II|/|V_I| over 5 and 15 random instances with components drawn without
  repetition from {1, ..., 99}, n = 6..16 (instances not published, so only distributional agreement is testable).

Ambiguities noted: (i) the examples use "n" for the number of elements of a including a0 (Example 1: "n = 9 and
a = (10, 9, ..., 2)", |P(a◦)| = 40,320 = 8!), while Sec. 1 has n+1 jobs J0..Jn; Table 1's "n" is presumably the
example convention (to be checked by matching ratios). (ii) Example 2 prints "a◦ = (15, 13, ..., 2)", evidently a typo
for (15, 14, ..., 2) (|P(a◦)| = 8.717829e10 = 14!). (iii) Theorem 3 is stated for any V-shaped schedule, but its proof
uses (17)/(18); read literally it is false (a V-shaped sequence can put the minimum anywhere). (iv) Table 1 draws
components from {1, ..., 99}, which allows a_j = 1 (α_j = 0), outside the model's α_j > 0.

What counts as a result here: an exact counterexample to C1-C5 (correction of a published claim), an exact
reproduction of C5/C6 (certified verification, a rediscovery-class baseline), or a new necessary condition / polynomial
special case with proof (new result). Settling the complexity would be a major result and is not expected from a pilot.

## 2. Prior-art audit (§12), done 2026-10-04 before the pilot compute

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes (metadata) | Mosheiov, "V-shaped policies for scheduling deteriorating jobs", Oper. Res. 39(6):979-991 (1991), doi:10.1287/opre.39.6.979 (metadata + IDEAS abstract snippet, 2026-10-04) | origin of (P), Properties 1-3. Full text not read (INFORMS, paywalled). |
| strongest current work | yes (full text) | S1 Gawiejnowicz & Kurc 2020 (full text, 2026-10-04); Atsmony & Mosheiov, "Minimizing total completion time with linear deterioration: A new lower bound", CIE 163 (2022) 107867, doi:10.1016/j.cie.2021.107867 (abstract via HUJI CRIS, 2026-10-04) | S1: "the time complexity of problem (P) is still unknown". Atsmony-Mosheiov (abstract): "The complexity status of these problems has been an open question for the last three decades." They give a lower bound and a heuristic; no exact optima claimed in the abstract. |
| papers citing the strongest work | yes (metadata) | OpenAlex cites:W3042884573 (7 works, listed in `literature/SOURCES.md`); Semantic Scholar citation list returned empty; OpenAlex citing works since 2021 for Mosheiov 1991 (16), Atsmony-Mosheiov 2022 (14), GKP 2006 DAM (1), Ocetkiewicz FPTAS 2010 (0) (titles screened 2026-10-04) | No citing title claims a complexity resolution, an exact algorithm, or a disproof for (P). Relevant: Gawiejnowicz & Gajda, CIE 178 (2023) 109081 (V-/Λ-sequence generation; closed, unread) and Gawiejnowicz, EJOR 329(3):719-746 (2025) (survey; abstract only). |
| exact equations / distinctive numbers searched | partial | web search for "1 + alpha_j t" + "total completion time" + complexity; distinctive values 473,945 / 1,511,666,077,882 not searchable meaningfully (snippet level) | nothing beyond S1. |
| equivalent formulations / older terminology | yes (full text of one) | Composition-ordering literature: Kawase, Makino, Seimi arXiv:1601.05480 (abstract); Kubo, Makino, Sakamoto arXiv:2402.10451 (full text grep, 2026-10-04) | (P) is a matrix-multiplication-ordering problem for 3x3 nonnegative upper-triangular matrices (state (S, C, 1), M_j = [[1, a_j, 1], [0, a_j, 1], [0, 0, 1]]). KMS Theorem 4(ii): "strongly NP-hard ... for m × m matrices with m ≥ 3, even if all matrices are nonnegative ... and upper triangular" - a general class containing (P); it does not settle (P). KMS do not mention total completion time (grep "completion": only makespan). |
| recent preprints (last 24 months) | yes | arXiv API: "time-dependent scheduling" (newest 50), deteriorating+completion (newest 50), 2026-10-04 | No preprint on (P). arXiv:2604.25301 (job-scheduling games with time-dependent processing times) and 2307.00627 (uniform deterioration) are different problems. |
| theses / dissertations | no | not searched beyond web search (no hits) | gap; owner task optional. |
| code and data repositories | partial | GitHub not searched specifically; S1 code (GNU Octave) not public | no public code found via web search. |
| author pages / errata | partial | AMU algorithm-group pages (Skowrońska-Gawiejnowicz ECCO 2021 abstract on V-shaped sequence generation; seminar 2021) | no erratum to S1 found. |
| negative results that could rule out the idea | yes | KMS Theorem 4(ii) (above); Ocetkiewicz FPTAS (metadata) | general 3x3 triangular ordering is NP-hard; FPTAS exists for rates bounded below; neither settles (P). |
| source that poses the question verbatim | yes | S1 Sec. 2 and Sec. 7 (quoted in §1) | open as of S1 (2020). |
| competition (date checked) | yes, 2026-10-04 | arXiv, OpenAlex, web; not an AI-targeted list | no AI-credited activity; one active group (Gawiejnowicz) plus Mosheiov's group. |
| "assume it is already solved": most likely surveys read in full | BLOCKED | Gawiejnowicz 2020 review J. Sched. 23:3-47 (closed; Springer IdP redirect); Gawiejnowicz EJOR 2025 (CC BY-NC-ND but ScienceDirect returned 403/Cloudflare from this container); Gawiejnowicz & Gajda CIE 2023 (closed) | owner tasks: read these three (each < 10 min). The 2025 survey's abstract does not mention a resolution. |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` for the complexity question, at the level "S1 (2020) states it open,
Atsmony-Mosheiov (2021/2022) state it open, no citing work (7 + 14 + 16 screened) claims a resolution". Caveat: the
2025 EJOR survey, the 2020 review and the 2023 CIE note were not read in full (blocked) - they are the most likely
places for a newer partial result; the label is therefore at title/abstract level for 2023-2026.

## 3. Feasibility pilot (one work block, about 22 CPU-minutes, at most 2 cores)

Code: `verification/pdef.py` (Python, definition level), `work/A1_exact_enum/venum.c` (C, int128 V-shape enumeration),
drivers in `work/A1_exact_enum/` and `work/A2_structure/`. Ledger: `work/SEARCH_LEDGER.md`. One-command re-check:
`bash verification/verify_all.sh` (about 20 s; output `verification/verify_all_output.txt`).

What it showed. These are exploratory results; each is filed as its own finding.
- **Baseline reproduced (F02).**
  - All 25 published example numbers agree exactly: 5 optima, 5 |V_I|, 5 |V_II|, and 10 sequences that are exactly
    the optimal ones.
  - Properties 1-3, Theorem 1(i) and Theorem 3(i) hold on 990 random instances, 430 of them brute-forced. C and Python
    agree on all 990.
  - Remarks on S1's text: Theorem 3's statement is too broad (it holds on V_II, not on all V-shapes); Example 2 has a
    typo.
- **Table 1 (F03).** 21 of 22 cells are consistent with the stated sampling model. Cell n = 12, k = 15 (12.51) is not:
  no resample of 10^6 reached it, in either pool. This is statistical only.
- **S1 Sec. 7 heuristic (F04).** The cyclic-shift descent has non-optimal local optima. In Example 1,
  (10,9,8,4,2,3,5,6,7) is +1.66 % and is a local optimum for every cyclic shift. Most random instances have such
  traps, with tiny gaps.
- **Regular family (F05).** Certified optima for N = 5..27, unique up to the mirror. All follow one period-4 rank
  pattern.
- **New property candidate (F06).** P4: the two largest of a_1..a_n occupy positions 1 and n. There are 0 violations
  in more than 20,000 optimal sequences, including more than 5,900 instances outside the proved range. Proved when
  n <= c_1 + 3 (Lemma L1, a short exchange argument).
- **Negative (F07).** Three self-posed rank rules are false.
- **Complexity question.** No computational lever was found. The structure of optima varies with the rate
  distribution (F07), and P4 removes only a factor of 2.

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | The complexity is stated open in S1 (2020) and S3 (2022), and no citing work claims a resolution; the most recent surveys (S4, S5, S6) are unread (F01). |
| Significance / impact if correct | 2 | What is within reach is a correction of a table cell (F03), a heuristic remark (F04) and a factor-2 property (F06); only the complexity question (out of reach) would be 4-5. |
| Agent comparative advantage (§5) | 2 | Exact re-checks were cheap and decisive (F02, F03), but the open question needs a proof idea that enumeration does not supply (§3). |
| Verification strength | 5 | Every claim is an exact integer or Fraction computation, with two implementations that agree on 990 instances (F02). |
| Compute feasibility | 5 | Exhaustive optima up to N = 27 in 16 s; the full re-check runs in 20 s. |
| Data accessibility | 5 | Synthetic instances; S1 is CC BY. |
| Time to first falsifiable result | 5 | The first exact reproduction came within the first hour. |
| Path to minimum publishable unit | 2 | A short note (reproduction + Table 1 remark + F04 + L1/P4) is thin unless P4 is proved in full and is novel. |
| Prior-art saturation risk (5 = low risk) | 3 | One small community, but four key sources (GKP 2006, Ocetkiewicz 2013, S4, S6) are unread and may hold P4/F05. |
| Venue fit | 2 | J. Scheduling / ORL short communications might take a proved P4 together with the corrections; little else. |
| Reproducibility | 5 | `verify_all.sh` on a clean checkout needs only python3 and gcc. |
| Human-expert dependency (5 = low) | 3 | Novelty of P4/F05 needs a specialist bibliographic check (paywalled sources). |

Competition (checked 2026-10-04): low; no AI-credited or 2024-2026 activity on (P) found.

Lead class (§5.1): rank 1 (exact re-checks of published claims) for F02/F03; rank 5 (famous long-open question) for
the complexity itself.

Gates for track P: comparative advantage 2 < 3, so the gate fails for the main question. The re-check sub-lead passes
but is nearly exhausted by this pilot.

EV per run (ordinal): P(correct and novel) for a full P4 proof ~0.15 (a proof is unknown; it may be in Ocetkiewicz
2013) × value (small note, 2) × P(terminal) ~0.3, over 2-3 further runs. Low; below the median of the GO queue.

## 5. Decision

Gates: safety pass (§3.1); data ethics n/a; IP n/a; licenses: S1 is CC BY 4.0 (stored with attribution), and our code
is our own.

High-ceiling test (§5.1):
- The question is posed verbatim by outsiders: yes.
- A "yes" is witnessed by a finite object: no. NP-hardness or a polynomial algorithm is a proof, not a finite object.
- The exact verifier is cheap: yes.
- The community is small: yes.
- A stepping stone is publishable: weakly.

Not added to the high-ceiling shortlist.

**Decision: PARK.**
- **Reason.** The pilot met its done-criterion: a certified reproduction of S1's examples, plus a certified optimum
  table for the regular family. It also produced four small banked findings. But the open question has no
  computational lever, and the remaining sub-results are significance <= 2. Raising that needs paywalled reading
  (S4, S6, GKP 2006, Ocetkiewicz 2013) to settle the novelty of P4 and F05.
- **Reopen trigger.** The owner (about 10 minutes per source) finds that neither P4 nor the regular-family pattern
  appears in Ocetkiewicz 2013 or GKP 2006. Then allow one run for a general proof of P4 (K3).

Kill criteria: see `STATUS.md` (K1-K3). They were registered after the pilot, not before; see `LOG.md`.

## Post-decision update (salvage run claude/jolly-faraday-yp0iq0, 2026-10-04)
The q88f9i red team (report in `red_team/`, never integrated because the run died) refuted Conjecture P4 with a
certified n = 13 counterexample (F08) and found Lemma L1's identity in Ocetkiewicz (2009) (F09). Kill criterion K2 fired.
The decision stays PARK only because K2's exception (F05 novel and provable) is undecided; the reopen trigger is now the
owner's F05 reading, not P4.
