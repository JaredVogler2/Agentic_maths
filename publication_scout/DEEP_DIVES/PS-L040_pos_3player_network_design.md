# PS-L040 (= PS-L031) — Worst-case price of stability of 3-player undirected Shapley network design games: gap [1769/1126, 286/175]

**Deep dive written:** 2026-09-27 by a deep-dive auditor subagent (publication_scout program).
**Lead records:** `raw_leads.json` PS-L031 (scout S3-04, `scout_reliability_combopt.md`) and PS-L040 (scout S4-04,
`scout_tierB_adjacent.md`) — the same question found twice, treated here as one candidate.
**Pilot code:** `DEEP_DIVES/pilots/PS-L040/` (see §3).

---

## 1. Frozen statement

**Game (as defined in Disser–Feldmann–Klimm–Mihalák (DFKM), TCS 562 (2015), §1, full text read 2026-09-27).**
Undirected graph `G = (V, E)` with edge costs `c_e > 0`; players `i = 1..k`, each with a pair `(s_i, t_i)` (pairs may share
vertices). A strategy of player i is a **simple** `s_i`–`t_i` path `P_i`. In profile `P`, `n_e(P)` = number of players using
`e`; player i pays `Σ_{e∈P_i} c_e / n_e(P)`; the social cost is `cost(P) = Σ_{e : n_e(P) >= 1} c_e`. `P` is a (pure) Nash
equilibrium (NE) if no player can switch to another simple path with **strictly** smaller individual cost. `OPT` = min
social cost over all profiles (= min-cost Steiner forest for the pairs).
`PoS(game) = min_{N ∈ NE} cost(N) / OPT`; `PoS(k) = sup over all undirected games with k players`.
Potential-optimal variants (Kawase–Makino): POPoS/POPoA use only the global minimisers of Rosenthal's potential.

**Known (verified in DFKM full text):** `PoS(2) = 4/3` (upper bound tight, refs [1,7] of DFKM: Anshelevich et al.,
Christodoulou et al.); for k = 3: `1769/1126 ≈ 1.5710 <= PoS(3) <= 286/175 ≈ 1.6343` (upper bound Bilò–Bove 2011,
proved through inequalities valid for potential minima; DFKM show `POPoS(3) = POPoA(3) = 286/175` exactly, so the
Bilò–Bove technique cannot go lower). For general k: `(1 − Θ(1/k^4)) H_k` upper (DFKM), `H_{k/2} + ε` for large k
(Mamageishvili–Mihalák–Montemezzani), lower `348/155 ≈ 2.245` asymptotically (Bilò–Caragiannis–Fanelli–Monaco).

**Frozen questions.**

| id | question | what counts |
|---|---|---|
| Q1 (main) | improve the lower bound on `PoS(3)` beyond 1769/1126 | an explicit game (graph, integer costs, 3 pairs) whose every NE costs `> 1769/1126 · OPT`, certified by exhaustive enumeration of all simple-path profiles in exact arithmetic (two independent checkers) |
| Q2 (stretch) | determine `PoS(3)` exactly | matching upper bound: `PoS(3) = 286/175` via a lower-bound family approaching it, or an upper bound `< 286/175` by an argument that uses more than potential-minimum inequalities |
| Q3 (secondary) | explicit small-k lower bounds for k = 4, 5 | certified instances; any value above what the general constructions give at that k |

**Partial results that count:** a certified improved lower bound for k = 3 (Q1) — the minimum publishable unit only if the
improvement is not negligible or comes with structure (a family, a limit value, or a local-optimality proof on a
topology class); first certified small-k tables for k = 3, 4, 5.
**Not a result:** instances found only in floating point; instances whose PoS is a supremum not attained (strict
inequalities) unless the limit is argued rigorously.

## 2. Prior-art audit (all accesses 2026-09-27)

Inspection levels as in the template (`full_text`, `abstract`, `metadata`, `snippet`); `UNVERIFIED_FROM_MEMORY` marks
recollections not confirmed in this session.

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partial | E. Anshelevich, A. Dasgupta, J. Kleinberg, É. Tardos, T. Wexler, T. Roughgarden, *The price of stability for network design with fair cost allocation*, SIAM J. Comput. 38(4):1602–1623, 2008 (`metadata`, via DFKM reference list); G. Christodoulou, C. Chung, K. Ligett, E. Pyrga, R. van Stee, *On the price of stability for undirected network design*, WAOA 2009, pp. 86–97 (`metadata`, via DFKM and IJGT reference lists). | Per DFKM (`full_text`): `PoS <= H_k` (tight on directed graphs); "For k = 2 players, the price of stability is at most 4/3 … and this is tight [1,7]"; before DFKM "the worst example known has a price of stability of 74/48 ≈ 1.542 [7]" for k = 3. The original WAOA paper was not opened. |
| strongest current work | yes | Y. Disser, A. E. Feldmann, M. Klimm, M. Mihalák, *Improving the H_k-bound on the price of stability in undirected Shapley network design games*, TCS 562:557–564 (2015), doi:10.1016/j.tcs.2014.10.037, PDF <https://www2.mathematik.tu-darmstadt.de/~disser/pdfs/DisserFeldmannKlimmMihalak15.pdf> (`full_text`, 8 pp., sha256 `f234f8fa…a92f`; figure page rendered and read); arXiv:1211.2090 PDF also downloaded (sha256 `40dcc4f3…1001`, not compared line by line). | §1: "already for k = 3 players, the exact worst-case price of stability is unknown"; §4 Thm 5: `POPoS(3) = POPoA(3) = 286/175` (Fig. 2(a), costs 209+ε, 396, 374, 374, 282+ε, 209+ε); "it is impossible to push the upper bound … below 286/175 by using inequalities that are only valid for global minima of the potential function"; Fig. 2(b): 5 vertices, 7 edges (s1–T 549, s1–s2 113, T–t2 318, T–s3 664, s2–t2 556, t2–s3 418, s2–s3 277, T = t1 = t3), "only the strategy profile in which each player i uses the edge (si, ti) is a Nash equilibrium", PoS = 1769/1126 — found/verified "by exhaustive enumeration of all strategy profiles"; no systematic search is described. |
| upper bound source | partial | V. Bilò, R. Bove, *Bounds on the price of stability of undirected network design games with three players*, J. Interconnection Networks 12(1–2):1–17 (2011), doi:10.1142/S0219265911002824 (`metadata`: OpenAlex `W2014925795`, `cited_by_count = 27`; World Scientific abstract page returned HTTP 403). | Content known only through DFKM's full text ("at most 1.634", "[3, Theorem 3.1]", bound derived for potential minima). The full paper was not read (paywalled) — a project must read it before claiming anything about k = 3 upper bounds. |
| papers citing the strongest work (list checked) | yes (8/14) | DFKM TCS: OpenAlex `W2027154380`, `cited_by_count = 14`; OpenCitations index (8 citing DOIs) with titles from Crossref (`metadata`): Harks–Huber–Surek (LNCS 2017) and Harks–Schedel–Surek (SIDMA 2019) *A characterization of undirected graphs admitting optimal cost shares*; Christodoulou–Gairing, *Price of stability in polynomial congestion games* (TEAC 2015); Mamageishvili–Mihalák–Montemezzani, *Improved bounds on equilibria solutions in the network design game* (IJGT 47(4), 2018; abstract via search `snippet`: `H_{n/2}+ε` upper bound and multicast on a ring); Erlebach–Radoja, *Further results on capacitated network design games* (LNCS 2015); Harks–Hoefer–Schedel–Surek, *Efficient black-box reductions for separable cost sharing* (MOR 2021); Bouchery–Slikker–Fransoo, *Intermodal hinterland network design games* (Transp. Sci. 2020); one book reference list (doi:10.1201/9781315383149-16). OpenAlex `filter=cites:` was rate-limited, so 6 of OpenAlex's 14 citers are unlisted. | None improves the k = 3 bounds; the citers are different models (cost-sharing design, capacitated games, polynomial congestion games) or general-k bounds. |
| papers citing Bilò–Bove (list checked) | yes (20/27) | OpenCitations (20 DOIs), titles via Crossref (`metadata`): Chawla–Naor–Panigrahi–Singh–Umboh, *Timing matters* (LNCS 2018; TEAC 2021); Bilò–Flammini–Moscardelli, broadcast PoS constant (FOCS 2013; GEB 2020); Lee–Ligett, *Improved bounds on the price of stability in network cost sharing games* (EC 2013, two DOIs); Christodoulou–Gairing (LNCS 2013; TEAC 2015); Mamageishvili et al. (MFCS 2014; IJGT 2018); Roughgarden–Schrijvers, *Network cost-sharing without anonymity* (LNCS 2014; TEAC 2016); Christodoulou–Leonardi–Sgouritsa (LNCS 2016); Christodoulou–Sgouritsa, *Designing networks with good equilibria under uncertainty* (SICOMP 2019); Freeman–Haney–Panigrahi, multicast (WINE 2016); Harks et al. (2017/2019); DFKM (CIAC 2013; TCS 2015); M. A. Fiol, an unrelated erratum in the same journal. | Only DFKM improves the k = 3 bounds. The Lee–Ligett EC 2013 paper was not opened (title-level only); its title suggests general bounds — to be read before a project claim. |
| exact equations / distinctive numbers searched | yes | WebSearch `"1769/1126" OR "1.571" "price of stability" three players undirected network design lower bound` (`snippet`); scout searches for `286/175`, `1.634`, `1.571` (scout log #23, #26; tierB S4-04). | "1769/1126" appears only in DFKM (arXiv, CIAC, TCS, ResearchGate copies). No later value for k = 3 found. |
| equivalent formulations / older terminology | yes | "fair cost allocation", "Shapley cost sharing", "network cost-sharing games", "network design games", "global connection games", "potential-optimal price of stability / anarchy", "inefficiency ratio of stable equilibria". | Same body of literature; no small-k computational study found. |
| recent preprints (arXiv 2024–2026) | yes | WebSearch `price of stability undirected Shapley network design game fair cost sharing new lower bound 2024 2025 2026 arXiv` (`snippet`); scout found arXiv:2312.02668 (approximate NE computation, irrelevant). | Nothing on small-k PoS since DFKM (2013/2015) and Freeman–Haney–Panigrahi (2016). |
| theses / dissertations | no | Candidate theses (Montemezzani, Mamageishvili — ETH Zurich; Pyrga; Chung) not searched (web budget). | `OPENNESS_UNCONFIRMED` for theses. |
| code and data repositories | yes (negative) | No code or instance repository is referenced by DFKM or the citers checked. | Pilot code is the only implementation known to us. |
| author pages / errata | partial | DFKM PDF from Disser's page (full text). DFKM acknowledge "Julian Mestre for pointing out a mistake in the proof of Lemma 1 in an earlier version" (TCS acknowledgements). | Lemma 1 concerns the general-k upper bound, not the k = 3 examples. |
| negative results that could rule out the idea | yes | DFKM Thm 5 and the sentence quoted above (potential-minimum inequalities cannot beat 286/175). | Constrains only the **upper-bound** side (Q2). Nothing rules out lower-bound improvements (Q1); the pilot found one immediately (§3). |

**Openness label:** `OPEN_CONFIRMED_AS_OF_2026-09-27` for "PoS(3) exact value" and for "any lower bound above 1769/1126"
(DFKM full text, 24 distinct citing works of DFKM / Bilò–Bove checked at title level, exact-number search), with residual risk from the unread
Bilò–Bove and Lee–Ligett full texts and from unsearched theses.

## 3. Feasibility pilot (exploratory — not a result)

Code, instances and commands: `DEEP_DIVES/pilots/PS-L040/` (`README.md` there). Exact arithmetic (`fractions`), numpy
for the search loop, scipy/HiGHS for the LP polish; seeds 1, 2, 3, 5, 7, 11 as listed; single thread; about 9 CPU-minutes.

**Reproduction of the literature (exact).** `pos_exact.py` (profile enumeration) and `verify_independent.py` (Steiner-forest
brute force + Dijkstra best responses — different algorithms) both give, for DFKM Fig. 2(b) with the costs read from the
published figure: 125 profiles, a **unique** NE (every player on its edge `s_i t_i`), PoS = **1769/1126** — exactly DFKM's
claim. DFKM Fig. 2(a): PoS = 1 and POPoS = POPoA = 1144/(700 + 3ε) → **286/175** (ε = 1/100, 1/10000). For k = 2 we
reproduced the tight value 4/3 as a supremum with our own triangle family (u–v 1, u–w 1, v–w 1/2 + δ; players u→v, u→w):
PoS = 2/(3/2 + δ) → 4/3, PoS = 1 at δ = 0 (the tie makes the optimum an equilibrium).

**Search signal (the main finding of the pilot).**
* A 60-second multiplicative hill-climb starting from DFKM's Fig. 2(b) costs raised the (float) PoS to 1.57347; the
  exact re-check of a rational rounding confirmed ≈ 1.5734659 with a unique NE.
* With a robustness margin and integer rounding: **PoS = 61137/38863 ≈ 1.573142** (integer costs, unique NE).
* An LP polish (fix the target NE, an optimum and one improving deviation per cheaper profile; solve the LP in the costs;
  round; re-verify) reached the local optimum ≈ 1.5737124 of this topology/pattern and the integer instance
  s1–T 189633, s1–s2 38772, T–t2 109568, s3–T 229662, s2–t2 192161, s3–t2 144127, s2–s3 96077 (T = t1 = t3; players
  s1→T, s2→t2, s3→T) with **PoS = 9554/6071 ≈ 1.573711**, unique NE, confirmed by both independent checkers.
  This exceeds 1769/1126 ≈ 1.571048 by 0.0027, i.e. it closes about 4.2 % of the gap to 286/175.
* Negative/inconclusive: from random starts the same hill-climb stays at PoS = 1 on the Fig. 2(b) topology (flat,
  discontinuous landscape) and reaches only 1.515 on K5; a K5 embedding run was inconclusive (normalisation made the
  robustness margin too strict). Integer rounding without a margin destroyed the effect (PoS = 1) — near-ties matter.

**Interpretation.** DFKM's instance is not locally optimal even on its own topology, and a certified improvement is
cheap to produce and to verify. The size of the improvement from local moves is small; whether systematic search over
other topologies/terminal identifications moves the bound materially (towards 286/175) is the real research question.
**Label:** `CANDIDATE_CONSTRUCTION` (pilot); needs a third implementation, the unread-source checks of §2 and an AGT
expert's confirmation of the model conventions before any claim.

## 4. Scores (0–5)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | DFKM (full text) state that the k = 3 value is unknown and no later bound was found among 24 distinct citers of DFKM / Bilò–Bove or in 2024–2026 searches; the pilot beat 1769/1126 within minutes, so the gap is real and open. |
| Publication significance | 2 | The pilot's improvement is in the third decimal (1.5710 → 1.5737); only a substantial move toward 286/175 or an exact PoS(3) would interest more than a small AGT audience (DFKM's remark that the H_k gap is "wide open" concerns general k). |
| LLM/coding-agent tractability | 5 | A naive hill-climb plus a 7-variable LP polish produced a certified improvement in under 3 CPU-minutes (pilot `pos_refine.py`, `pos_lp_polish.py`). |
| Verification strength | 5 | A claim is one explicit integer instance whose 125 profiles are checked exactly in milliseconds by two independent algorithms (`pos_exact.py`, `verify_independent.py`). |
| Compute feasibility | 4 | Evaluations take milliseconds on 5-vertex graphs; systematic search over all topologies with <= 6–7 vertices and deviation patterns (LP/MILP) is hours to days on 4 CPUs, while K6 already has 65^3 ≈ 2.7·10^5 profiles per evaluation. |
| Data accessibility | 5 | No data are needed; instances are generated (pilot). |
| Time to first falsifiable result | 5 | The first improved certified instance appeared within the pilot (minutes). |
| Path to minimum publishable unit | 3 | "Improved certified lower bounds for PoS(3) plus first small-k tables for k = 4, 5" is a coherent short note, but an improvement of 0.003 alone may not pass refereeing. |
| Prior-art saturation risk (5 = low risk) | 4 | Small, quiet literature (last k = 3 progress 2013/2015); residual risk from the unread Bilò–Bove and Lee–Ligett full texts and unsearched theses (§2). |
| Venue fit | 3 | Information Processing Letters, Operations Research Letters, Theoretical Computer Science (short), Optimization Letters or SAGT/WINE are realistic; top AGT venues are not, unless PoS(3) is settled. |
| Reproducibility | 5 | Each instance JSON is re-verified from a clean checkout in under a second by either checker (pilot README). |
| Human-expert dependency (5 = low) | 4 | Conventions (simple-path strategies, strict-improvement pure NE, shared terminals allowed) follow DFKM §1 but should be confirmed by an AGT expert; everything else is mechanical. |

**Competition (2024–2026), recorded separately.** Low: no 2024–2026 paper on small-k PoS for undirected Shapley network
design was found (§2); recent AGT work in the area concerns broadcast/multicast, cost-sharing design and approximate
equilibria. Because the improvement is easy, independent rediscovery is possible but nobody visibly works on it.

## 5. Decision

**PROMOTE** — the most immediately productive of the three candidates audited here (a certified improvement already
exists as a pilot artifact), with the explicit caveat that its publication value depends on how far a systematic search
moves the bound.

Plan for the project: (1) read Bilò–Bove (2011), Christodoulou et al. (WAOA 2009; the 74/48 instance) and Lee–Ligett
(EC 2013) in full; search ETH theses (Montemezzani, Mamageishvili); (2) systematic search: all connected graphs with
<= 6 (then 7) vertices from `nauty-geng`, all terminal identifications for 3 players up to symmetry, hill-climb +
LP polish over deviation patterns, exact certification of every record; (3) compute the exact rational local suprema
(δ → 0) of the best patterns; (4) same pipeline for k = 4, 5; (5) certificate package + two checkers.

**Kill / stop criteria.**
1. Prior-art collision: any source (Bilò–Bove full text, a thesis, an unlisted citer) with a k = 3 lower bound
   `>= 9554/6071` → stop or reframe as k = 4, 5 only.
2. If the systematic search over all topologies with <= 6 vertices cannot exceed ≈ 1.58 (improvement < 0.01 over
   1769/1126) within 3 agent-days, stop the k = 3 attack and decide with a human whether a short note (k = 3 + k = 4, 5
   tables) is worth submitting.
3. If an AGT expert says the literature's model differs (e.g. walks allowed, weak NE, or mixed equilibria), re-verify every
   instance under that model before continuing; stop if the effect disappears.
4. Any disagreement between the two checkers on a claimed instance → stop and audit.
