# PS-L065 deep dive: critical leaf number n_r for r = 6, 7

## 1. Frozen statement

Definitions (S1 = Li-Long arXiv:2606.06905 Sec. 1-2; S3 = Huber-Linz-Moulton-Semple EJC 2024 Sec. 2, quoted in
`literature/SOURCES.md`):
* A character on X is a partition of X; an *r-state character* uses **at most** r states (S1; S2 uses "exactly r").
* chi is *convex* on a phylogenetic X-tree T if the minimal subtrees T(A), A in chi, are pairwise vertex-disjoint.
* C *defines* T if C is convex on T and every phylogenetic X-tree on which C is convex is isomorphic to T (identity on
  X). Then T is binary.
* d_r(n) = max over binary phylogenetic trees T with n leaves of min{|C| : C a set of r-state characters defining T};
  Semple-Steel: d_r(n) >= ceil((n-3)/(r-1)).
* **n_r = min{N : d_r(n) = ceil((n-3)/(r-1)) for every n >= N}.**

Question: determine n_6 and n_7. Known: n_2 = 3, n_3 = 8, n_4 = 13 (Bordewich-Semple 2015), n_5 = 16 (Long-Wang 2025,
preprint), and for r >= 4: 3r+1 <= n_r <= ceil(64(r-1)log2(r+1)) + 3 (Li-Long June 2026, preprint), with
**Conjecture 7.1 (S1): n_r = 3r+1 for all r >= 4**, i.e. conjecturally n_6 = 19, n_7 = 22.

Hence: n_6 >= 19 and n_7 >= 22 are already published (snowflake obstruction, S1 Prop. 6.1). The open content is the
upper bound: every binary tree with n >= 19 leaves is defined by ceil((n-3)/5) 6-state characters (r = 6), resp.
n >= 22 and ceil((n-3)/6) 7-state characters (r = 7). Known upper bounds: n_6 <= ceil(320 log2 7)+3 = 902,
n_7 <= ceil(384*3)+3 = 1155 (S1 Thm 5.2, our arithmetic).

What counts: (a) a counterexample tree with n >= 3r+1 leaves not definable by ceil((n-3)/(r-1)) r-state characters
would disprove Conjecture 7.1 for that r (significance 5); (b) a proof n_6 = 19 (finite base cases certified by computer
+ an inductive step) answers a case of a question posed in print (S1 Conj. 7.1, S2 Sec. 6) (significance 5 for the
named case); (c) certified verification of all trees in a finite window (e.g. 19 <= n <= 23 for r = 6) is a partial
result (significance 3).

Equivalent formulation used by the checker (self-proved, see `verification/SPEC.md`): for a binary T and C convex on
T, C defines T iff T is the unique *binary* phylogenetic X-tree displaying the quartet set
Q(C) = {aa'|bb' : a,a' in A, b,b' in B, A != B in chi, chi in C}.

## 2. Prior-art audit (§12), done 2026-10-03 before any computation beyond tree counting

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Semple-Steel 2002 (citation only), Huber-Moulton-Steel 2005 (snippet), Bordewich-Semple 2015 (abstract) | lower bound ceil((n-3)/(r-1)); eventual sharpness; n_4 = 13 |
| strongest current work | yes | S1 Li-Long arXiv:2606.06905 (full text, 2026-10-03) | 3r+1 <= n_r <= O(r log r); Conjecture 7.1 n_r = 3r+1; no value of n_6, n_7 |
| papers citing the strongest work | yes | Semantic Scholar citations of S1: 0; of S2: 1 (= S1); of Bordewich-Semple 2015: S1, S2, S3, arXiv:1503.00831 (metadata, 2026-10-03) | no r = 6, 7 result |
| exact equations / distinctive numbers | yes | web searches "n_6", "6-state characters", "Semple-Steel bound" "3r+1" (2026-10-03) | only S1, S2 |
| equivalent formulations / older terminology | yes | "convexly define", "quartet certificate", "CDT problem", "minimum number of r-state characters" | S1, S2, S3, S6 only |
| recent preprints (24 months) | yes | arXiv / web search; S2 (Aug 2025), S1 (Jun 2026) | S1 is the newest; it states the conjecture open |
| theses / dissertations | partial | web search for Canterbury thesis (S2 mentions a Semple master's student with n_3 = 8) | not found online; that thesis concerns r = 3 only per S2 |
| code and data repositories | yes | web search; S1, S2 report no code or computer search | no computational treatment found |
| author pages / errata | partial | arXiv listing pages of S1 (v1 only), S2 (v1 only) | no later versions as of 2026-10-03 |
| negative results that could rule out the idea | yes | S1 Sec. 7: linked-transition certificates have logarithmic length on complete binary cores; a linear proof "is likely to require a different certificate mechanism" | warns that a uniform proof is hard; does not preclude finite verification |
| source posing the question verbatim | yes | S1 Conj. 7.1 (quoted in SOURCES.md); S2 abstract "n_r remain largely unknown" | open as of Jun 2026 |
| competition (AI-assisted preprints) | yes | S1 declares AI use for language/LaTeX only; same group (Long) active: S2 Aug 2025 -> S1 Jun 2026 | **competition risk: the Long group is actively working on exactly this conjecture** |
| "assume already solved": 2-3 most likely sources read in full | yes | S1, S2, S3 read in full text | none determines n_6 or n_7 |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (for n_6, n_7 and Conjecture 7.1 at r = 6, 7). Caveat: Bordewich-
Semple 2015 full text not read (only abstract); it proves n_4 = 13 and a general eventual bound, so it cannot contain
n_6 (S1, written 2026 by an author in the field, says the r >= 6 values are unknown).

## 3. Feasibility pilot (2026-10-03, ~50 CPU-minutes on one core)

Scripts: `work/phylo.py` (shapes, edge-cut characters, 5-point closure, SAT), `work/search.py`, `work/targeted.py`,
independent `verification/verify_independent.py`. Seeds: 1 (search), 1001 (uniform samples), 7 (adversarial pool).
Results table: `work/results/table_all_runs.txt`.

* Baseline (F01): all shapes for (r,n) = (3,7..9), (4,12..15), (5,15..19) classified; exactly the published boundaries
  appear (non-definable trees at n = 7, 12, 15; none at n = 8, 9, 13-15, 16-19).
* r = 6 (F02): all 5098 shapes at n = 19 and 11020 at n = 20 have explicit 4-character certificates; random search
  needed <= 2 partitions per shape. Per-shape cost ~0.03-0.06 s at n = 20-23.
* Tight probes (F04): r = 6, n = 23: 400 uniform + 200 adversarial trees all definable (<= 3 tries); r = 7: n = 22 (300)
  and n = 27 (60 adversarial) all definable.
* Upper/lower bounds in the paper's framework: published n_6 in [19, 902], n_7 in [22, 1155] (S1 Thm 1.1). The pilot
  gives no reason to doubt n_6 = 19: the only obstruction mechanism seen (F03: snowflake and >= r internal-3-star
  centres at n = 3r) disappears at n = 3r+1 in every tested case.
* First falsifiable signal: Conjecture 7.1 survives at r = 6 for all n = 19, 20 (exhaustive) and in samples at the tight
  value n = 23. Full n = 21..23 enumeration is estimated at ~3 CPU-hours with current code.
* Feasibility of the infinite part: Long-Wang's induction (n -> n-4 by deleting a leaf from each of 4 cherries pairwise
  >= 3 internal edges apart, plus Lemma 2/3 and separate handling of "Y-like" trees) has an evident r = 6 analogue
  (n -> n-5 with 5 cherries; base window n = 19..23). Trees lacking 5 such cherries form an infinite family that needs a
  separate argument (as Y-like trees did for r = 5); this is the main non-computational risk.

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | S1 (Jun 2026) states n_r = 3r+1 as Conjecture 7.1 and no source gives n_6 or n_7; 0 citing papers of S1 as of 2026-10-03. |
| Significance | 4 | Settling n_6 = 19 answers a named case of Li-Long 2026 Conjecture 7.1 (arXiv:2606.06905, p. 9) (would be 5 for the full case; realistic intermediate output is the finite window, 3). |
| Agent comparative advantage | 4 | S2 Sec. 6 names "exponential complexity of base case verification" as the bottleneck for r >= 6; the pilot certifies 16118 base shapes in ~8 minutes. |
| Verification strength | 4 | Each positive is an explicit character set checkable in milliseconds by closure and independently by tree enumeration (549 re-checked, negative controls rejected); negatives come with explicit SAT alternative trees. |
| Compute feasibility | 4 | n = 19, 20 took 2 + 6 minutes; n = 21-23 estimated ~3 CPU-hours, shardable. |
| Data accessibility | 5 | Purely combinatorial; no data. |
| Time to first falsifiable result | 5 | First r = 6 results within the first hour of this run. |
| Path to MPU | 3 | Finite base cases + a generalized induction would make a short paper (n_6 = 19); base cases alone are a weak note; the induction's special-tree case is unproved. |
| Prior-art saturation risk (5 = low) | 2 | The Long group posted S2 (Aug 2025) and S1 (Jun 2026) on exactly this sequence and conjecture; scoop risk is real. |
| Venue fit | 4 | S1 targets SIAM-type venues; J. Math. Biol., Adv. Appl. Math., SIDMA, EJC publish such thresholds (n_4 = 13 appeared in SIDMA 2015). |
| Reproducibility | 5 | One-command scripts, deterministic seeds, certificates in results files; minutes to rerun n <= 20. |
| Human-expert dependency (5 = low) | 3 | The inductive step and the special-tree family need careful proof checking by a phylogenetics combinatorialist. |

Competition (checked 2026-10-03): Long group active (S2, S1); no r = 6 result found. Lead class: finite combinatorics
with an open conjecture and computer-checkable base cases. Gates for track P: advantage 4 >= 3, verification 4 >= 3: pass.
EV per run (ordinal): P(correct and novel) moderate-high for finite results (sound certificates) but moderate for the
full n_6 (needs induction; scoop risk) x value high (named conjecture case) x P(terminal) moderate / expected remaining
runs 3-6 -> medium-high among exploratory leads.

## 5. Decision
Gates: safety PASS (pure mathematics); data ethics n/a; IP none; licenses: sources read, not redistributed (hashes only).

High-ceiling test: significance 4-5, named conjecture, cheap verification, small community - most items hold, but the
infinite part needs a proof idea; candidate for the high-ceiling shortlist at the owner's/orchestrator's discretion.

**Decision: GO** (bounded: 2-3 runs). Reason: openness confirmed against the newest source, baseline reproduced, first
r = 6 data obtained cheaply with sound certificates, and a concrete next gate (exhaustive n = 21..23) of ~3 CPU-hours.
Kill/park criteria: PRIOR_ART_COLLISION if a paper settles n_6; PARK if after 2 runs the inductive step for r = 6 has no
workable form (keep the finite data as an observation); a certified non-definable tree at n >= 19 converts the project
into a counterexample to Conjecture 7.1 (high-value signal).
