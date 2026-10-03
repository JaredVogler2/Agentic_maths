# PS-L026 deep dive: is the optimal appointment schedule dome-shaped (one server, i.i.d. exponential services)?

Run claude/jolly-faraday-hmxakl, 2026-10-03, discovery agent. Sources: `literature/SOURCES.md` (S1-S17).
Sections 1-2 were written after about 3 CPU-minutes of compute (reproduction + first float sweep), before any
certification run.

## 1. Frozen statement
Lead PS-L026 (`raw_leads.json`): "For n customers with i.i.d. exponential service times served by one server, with
deterministic appointment times chosen to minimize a weighted sum of expected waiting, idle time and overtime (no
no-shows), are the optimal inter-appointment times always dome-shaped (increasing then decreasing)?"

How the sources state it (no source states it as a conjecture or as a theorem):
* S2 (Hassin-Mendel 2008, Sec. 2.5.1, exponential service, p = 1): "The interval width increases for the first few
  customers, then stays almost constant until it decreases for the last few customers."
* S3 (Kaandorp-Koole 2007, discrete slots): "In all cases the times between consecutive arrivals first increases and
  then decreases again. This is the dome-shaped form that we discussed in the literature overview."
* S1 (Bauerhenne-Kolisch-Schulz 2024/2026): "the well-known dome-shaped pattern"; "variants of the well-known
  plateau-dome pattern ... with an initial increase, a plateau, and a decline toward the end of the horizon."

Model variants frozen for this run (mean service time 1, punctual customers, FCFS, t_1 = 0, gaps x_i = t_{i+1}-t_i >= 0):
* **V1 (Pegden-Rosenshine / Wang / Hassin-Mendel p = 1 / Kuiper-Kemper-Mandjes / S4):**
  F = (1-omega) * sum_{i=1}^n E W_i + omega * sum_{i=2}^n E I_i, omega in (0,1). Since sum I_i = t_n + W_n - sum_{j<n} S_j,
  this equals S2's (1-gamma) sum w_i + gamma (sum x_i + w_n) with gamma = omega, up to a constant. One parameter.
* **V2 (Denton-Gupta / Kaandorp-Koole style, with overtime):** F = wW sum E W_i + wI sum E I_i + wO E (C_n - T)^+, with
  session length T and C_n the completion time of customer n.

**Dome (definition used).** A vector (x_1..x_{n-1}) is *dome-shaped* (unimodal, ties allowed) iff there is no pair
i < j with x_{i+1} - x_i < 0 and x_{j+1} - x_j > 0 (no "valley"). Plateaus and zero gaps are allowed. A
counterexample is a cost vector and n whose (unique) optimum has a certified valley.

Ambiguities noted: (a) "increasing then decreasing" could be read strictly; we use the weak version, which is the
one the sources' plateau-dome language supports; (b) overtime models differ in whether idle time after the last
arrival before T counts; we freeze V2 as written; (c) S4's "n = 40" counts interarrival times (see the reproduction).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | S9 Pegden-Rosenshine 1990 (snippet), S10 Stein-Côté 1994 (snippet via S2), S7 Wang 1993 (abstract) | exponential model; convexity proved only for n = 2 (S9 per snippet); Wang's papers are computational (abstracts) |
| strongest current work | yes | S2 (full text), S3 (full text, relevant sections), S4 (full text Secs. 1, 4), S1 (Sec. 2.2, 4) | the dome is described in each as an observation from numerical optima; no theorem, no counterexample |
| papers citing the strongest work | NO | Semantic Scholar / OpenAlex APIs were rate-limited on 2026-10-03 | forward-citation check of S2 and S5 is outstanding |
| exact equations / distinctive numbers | yes | S4 table values reproduced; searched "dome" with "appointment" on arXiv API (0 hits for abs:dome+appointment) | nothing |
| equivalent formulations / older terminology | partly | "unimodal", "plateau-dome", "job allowances" (Ding/UBC constant-allowance paper, snippet), "server availability cost", "zigzag" | asymptotic/plateau results (S12, S13, constant-allowance bounds) only |
| recent preprints (last 24 months) | yes | arXiv title/abstract API sweep for appointment scheduling (20 hits incl. 2602.21995, 2609.27016), S1 v2 (Jan 2026), S4 | none proves or refutes the dome in this model |
| theses / dissertations | partly | S14 (Karunarathne 2023 thesis abstract); Mendel (2006) MSc thesis cited in S2 not located; Vink (VU) thesis link seen, not read | nothing decisive |
| code and data repositories | no | not searched | — |
| author pages / errata | partly | Hassin TAU page (author copy of S2) | no erratum seen |
| negative results that could rule out the idea | yes | non-dome reports exist only in *other* models: quantile objective (semi-dome, Sang et al. 2021), service interruptions (Luo-Kulkarni-Ziya 2012), multiple servers (MS 2022) | none in V1/V2 |
| source that poses the question verbatim | no | no source poses it as an open question; it is folklore ("well-known", S1) | significance limited accordingly |
| competition | yes, 2026-10-03 | no AI-contribution forum; arXiv shows active groups (Mandjes et al., Kong/Teo, Zacharias) on computation, not on a dome proof | low competition for this exact question |
| "assume it is already solved": 2-3 most likely sources | partly | S2 read in full, S3 read in the relevant sections, S4 read in full; S5 (Kuiper et al. 2015) NOT obtained | the most likely place for a proof, S5 and Wang 1997 (S8), are not read in full |

Two facts from first principles that the older literature treats as open:
* **Convexity is elementary.** By the Lindley recursion, W_i = max(0, max_{j<i} (S_j + ... + S_{i-1} - (t_i - t_j))) is
  pathwise a maximum of affine functions of t, and so is C_n = max_j (t_j + S_j + ... + S_n); sum I_i = t_n + W_n - sum_{j<n} S_j.
  Hence V1 and V2 are convex in t (and in x) for *any* service distribution. S2 (2008) still wrote that the
  Pegden-Rosenshine objective "is believed to be convex ... although no one has been able to prove the convexity";
  S4 cites convexity to Kuiper et al. 2015. Denton-Gupta 2003 (stochastic-LP recourse) is the likely
  earlier source (UNVERIFIED_FROM_MEMORY). We treat convexity as known, not as ours.
* For V1 the objective depends on one parameter omega (and n), so a dense certified sweep is cheap.

Openness label: `OPENNESS_UNCONFIRMED` moving to *open as folklore*: we found no proof and no counterexample in the
sources read; the forward-citation step and S5/S8 full texts are missing, so `OPEN_CONFIRMED_AS_OF_20261003` is NOT
claimed. Novelty class of any finite certification: "stronger or certified verification of a known claim".

## 3. Feasibility pilot
Total compute: about 35 CPU-minutes (2 cores at most), wall time about 70 minutes.
1. **Baseline (F01).** `work/A1_poisson_chain/chain.py`: exact objective by the Poisson-depletion chain, generic over
   the number type. It reproduces all five scv = 1 values of S4 Tables 1-3 (34.53, 23.40, 23.19, 36.17, 22.45) to
   the printed precision, provided the system has 41 clients (S4's "n = 40" counts gaps). It matches a symbolic
   Lindley-convolution closed form (independent algorithm) at 46 rational points to 1e-40, and a Monte Carlo check.
2. **Float sweep (A2).** V1: n = 3..15 x 15 values of omega in [0.01, 0.99]. V2: n = 3..10 x 48 (wI, wO, T)
   settings. In total 579 optima, 0 dome violations.
3. **Certification (A3, F02).** Each of the 579 optima, plus large-n spot checks up to n = 30, is certified as the
   unique global minimiser in a 1e-40 ball (Krawczyk + convexity); all are certified DOME. The smallest difference
   that had to be sign-decided was 1.6e-9 for n <= 15 and 1.5e-13 at n = 30.
4. **Plateau mechanism (A4).** Pre-registered hypothesis: an oscillatory approach to the plateau value would create
   a valley for large n. It is **not** observed. The differences decay geometrically and monotonically from both
   ends (n = 20, 25, 30).
5. **Side observation (F03).** In some regimes the optimum is monotone non-decreasing, with no final decline: V1 at
   n = 3 for every omega, V1 at omega >= 0.95 for small n, and V2 with heavy overtime weight. This is still a weak
   dome.

Outcome: **no signal** (§9.6). The folklore survived every instance tried. Nothing contradicts a published claim, and
the certified grid is an extension of numerical evidence, not a theorem.

## 4. Scores (0-5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | No proof was found in S1-S4 and S11, but the question is folklore rather than posed as open, and S5/S8 plus forward citations are unread. |
| Significance / impact if correct | 2 | A proof for all n would answer a question that S1 (2024/2026) and S2 (2008) describe only as a numerical regularity. A counterexample would have been a 4, but the search found none, and a finite certified grid is a 1. |
| Agent comparative advantage | 2 | Certification is cheap (all 584 instances in under 30 CPU-min), but the remaining value is in a structural proof, where compute gives no lever. |
| Verification strength | 4 | Krawczyk certificates in arb plus convexity are rigorous per instance, and an independent symbolic check covers n <= 5. |
| Compute feasibility | 5 | n <= 15 certifies in seconds; n = 30 takes about 2 minutes. |
| Data accessibility | 5 | Synthetic only. |
| Time to first falsifiable result | 5 | The first certified instance came within the first hour. |
| Path to minimum publishable unit | 1 | Without a proof or a counterexample there is no unit; a certified table alone is not publishable. |
| Prior-art saturation (5 = low risk) | 2 | The appointment-scheduling literature is large and active (Mandjes group, Kong/Teo, Zacharias), and a proof could sit in unread sources (S5, S8, Mendel 2006 thesis). |
| Venue fit | 2 | ORL / Stochastic Models only with a proof. |
| Reproducibility | 5 | `bash verification/run_all.sh` re-runs every check from committed artifacts in about 10 minutes. |
| Human-expert dependency (5 = low) | 3 | A proof attempt would benefit from an applied-probability expert's view of the KKT system. |

Lead class (§5.1): rank 4 (applied probability / queueing conjecture; exact verification only for finite cases, a proof carries
the weight). Gates for track P: comparative advantage 2 < 3, so the lead **fails the track-P gate** (§8.2).
EV per run: low. P(counterexample) now looks small, since the margins are uniform and smooth across 584 certified
instances. P(proof by agent) is small. The value of the certified grid alone is about 1.

## 5. Decision
Gates: safety pass; data ethics n/a (synthetic); IP n/a; licences n/a.
High-ceiling test (§5.1): not posed verbatim as an open question; no finite reformulation of the full claim; small
cases are computable (done). Fails most items, so it is not added to the high-ceiling shortlist.

**PARK.** Reason: the counterexample route (the only route where the agent's lever is strong) produced no signal over
579 certified instances (V1 n <= 15, V2 n <= 10) and large-n spot checks to n = 30, with uniform, smooth margins. The
remaining route is a structural proof for all weights and n, which fails the comparative-advantage gate. The
minimum publishable unit would be either:
(a) a proof that the KKT system forces unimodality (theory; not agent-advantaged); or
(b) a parametric computer-assisted proof "dome for all omega in [0.01, 0.99] and all n <= N0", which needs Taylor
models in omega because plateau differences reach 1e-9 (1e-13 at n = 30). That is perhaps a short note, but significance stays at 2-3.
Reopen if: (i) S5 (Kuiper et al. 2015) or Wang 1997 turn out to state the dome as an open question or conjecture,
which would raise significance; or (ii) a cheap probe of the no-show variant (Hassin-Mendel p < 1) or of
non-exponential services (scv != 1, phase type) finds a certified valley. Such a valley would be a §9.6 signal and
a new lead.
Kill criteria if reopened: no certified valley in the no-show / phase-type probe within one run (about 1 CPU-hour), and no
written proof idea for n = 4 within one further run, gives KILL.
