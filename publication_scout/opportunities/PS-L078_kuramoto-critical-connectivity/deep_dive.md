# PS-L078 deep dive (high-ceiling probe, 2026-10-03)

## 1. Frozen statement

Source S1 (Lepsveridze-Zhang, arXiv:2608.20010v1, p. 1), quoted:

> "Let G = (V, E) be a finite simple graph on n vertices, with adjacency matrix (w_uv). ... E_G(θ) := 1/2 Σ_{u,v} w_uv (1 − cos(θ_u − θ_v)). ... We say that G is globally synchronizing if these [the fully synchronized states] are its only local minima. ... define the connectivity by µ(G) := (min_v deg v + 1)/|V|. Then, the critical connectivity is defined by µc := inf{µ ∈ [0, 1] : every finite graph G with µ(G) ≥ µ is globally synchronizing}."
> "... Canale constructed non-circulant graphs with strict nontrivial local minima and normalized minimum degree tending to 11/16 [4]. Consequently, before the present work the best rigorous bounds were 11/16 ≤ µc ≤ 3/4."
> "Theorem 1. There is an absolute constant η > 0 such that every finite simple graph G on n vertices satisfying min deg(v) ≥ (3/4 − η) n is globally synchronizing."

Ambiguities noted:
* Normalisation. S1 uses (δ+1)/n; S2-S4 and S7 use δ/(n-1) ("strong density"). Always (δ+1)/n − δ/(n−1) = (n−1−δ)/(n(n−1)) ≥ 0, so (δ+1)/n is slightly larger (equal only for complete graphs). Both agree in the limit, and every lower bound quoted is a limit of a family, so the asymptotic constant is the same. A finite witness claimed with δ/(n−1) > x also has (δ+1)/n > x.
* "Globally synchronizing" (no non-synchronous local minimum) vs the almost-every-initial-condition version (S1 footnote 1, S2). A strict local minimum (Hessian positive definite on the complement of the rotation direction) is an attractor with positive-measure basin, so it defeats both definitions. All constructions here certify that stronger property.
* What counts: a finite simple graph G and a phase vector θ, not all equal, with ∇E_G(θ) = 0 and ∇²E_G(θ) ≻ 0 on 1^⊥. Each such pair gives µc ≥ µ(G). A family with µ(G_k) → L gives µc ≥ L.

Target of the probe: certify a graph (or family) with µ above the best known lower bound.

## 2. Novelty gate (30-minute probe check, §8.5 step 2; §12 steps 2, 3, 6, 11 + §5 competition)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Taylor 2012 and Canale-Monzon 2015 as cited in S1/S2 (metadata only) | upper 0.9395, lower 0.6809 / 0.6818 historically |
| strongest current work | yes | S1 (full text intro), S2 (full text), S3, S4 (skim) | published bounds 11/16 ≤ µc ≤ 3/4 − η (S1, Aug 2026) |
| papers citing the strongest work | yes | Semantic Scholar citations of S2, S3, S4 (2026-10-03) | no published / arXiv lower-bound improvement found |
| distinctive numbers searched | yes | web: "0.6915", "0.69155", "above 11/16" with Kuramoto | found S7 (GitHub repo) only |
| equivalent formulations | partly | "stable twisted state", "non-synchronizing dense graph", "spurious local minima Kuramoto minimum degree" | nothing new beyond S5, S4 |
| recent preprints (24 months) | yes | arXiv API, Semantic Scholar forward citations | S1, S8, S9, S10 (none raises the lower bound) |
| theses | no | not searched in this probe | gap; needed before any further compute (§8.5) |
| code and data repositories | yes | web search hit on GitHub | **S7: ssiddhantsood/kuramoto-11-16-witness**, 2026-07-29 .. 2026-09-26, apparently AI-agent produced (commit co-author "cursoragent", branch "codex/hessian-stability-certificate"); claims certified finite witnesses up to µ = 0.691553760567 |
| author pages / errata | no | not checked | - |
| negative results | yes | S2 abstract: Yoneda et al.'s circulant analysis "close[s] the possibility of finding new ones from circulant graphs" | circulants are capped at ~0.6838 (S4, S2) |
| source posing the question | yes | S6 Conjecture 5 (3/4 sharp; now refuted by S1); S1 states the gap [11/16, 3/4 − η] | open question in print |
| competition | yes | S7 (very active, AI-assisted, public); S1 (MIT SPUR, ChatGPT used for proofs); problem on Randomstrasse101 list | HIGH |
| "assume it is solved" | partly | S7 read at README/spec level | the "beat 11/16" target is already claimed publicly (S7, unrefereed). Our only open niche is beyond S7's value, or a different mechanism |

Key consequences for the probe:
1. The ILP-over-circulant-connection-sets lever of the recipe is exactly Yoneda-Tatsukawa-Teramae (S4): prior art; circulants cap at 0.6838.
2. "Weighted template + blow-up" (Canale) is exactly what S7 does at scale, with six classes and reflection symmetry, reaching (claimed) 0.69155. Their transverse modes are certified by a crude biregular norm bound (README of S7), which is a genuine extra constraint for their residue-orbit blocks.
3. Therefore the effective baseline to beat is 0.691553760567 (S7, unrefereed, not re-verified by us), not 11/16.

Openness label: OPEN_CONFIRMED_AS_OF_20261003 for the question "is µc > 0.6916?" (no source claims more); the "µc > 11/16" target is PARTIAL_PRIOR_ART (claimed by S7, unrefereed).

## 3. Feasibility pilot (probe steps 3-4)

Reformulation used (standard blow-up reasoning, written out here; not claimed as new): a template T = (p, W, φ)
with m classes, masses p, densities W ∈ [0,1] (W_uu = 1, each class a clique) and class phases φ blows up to
graphs with µ → min_u Σ_v p_v W_uv. Stability needs (i) template equilibrium, (ii) class Hessian positive definite on
1-perp, (iii) transverse modes; for quasi-random cross blocks (iii) reduces to λ_u = Σ_v p_v W_uv cos(φ_u − φ_v) > 0
in the limit. Every finite graph is itself a template (p = 1/n, W ∈ {0,1}), so the sup over templates equals the
sup over linearly stable finite constructions. For FIXED (p, φ), all constraints are linear in W except (ii),
which is an LMI linear in W: maximising µ over W is a small SDP (`work/A1_template/inner_margin.py`, CVXPY +
Clarabel, ~3 ms for m = 6). The outer problem over (p, φ) is non-convex.

What was run (one core, seeds fixed in `work/A1_template/schedule3.sh`, ~45 CPU-min):
* Reproduction. Inner SDP at S7's phases and masses returns S7's densities and µ = 0.69155375 (template.py
  report), i.e. S7's W is SDP-optimal for its phases. Canale's phases give 11/16.
* Margin landscape at target µ0 (maximise class gap g with degree ≥ µ0): at S7's point g(0.69) = 1.9e−5,
  g(0.6915) = 6.6e−7, g(0.6916) = −6.9e−5.
* Search at µ0 = 0.6916 from S7-seeded, four-cluster-seeded and random starts, m = 6, 8, 10, 12 classes:
  see F03 and `work/A1_template/summary_runs3.json`.
* Calibration: random starts at µ0 = 0.69 (m = 6) did not reach S7's margin 1.9e−5; best ≈ 4e−8, at
  near-degenerate four-cluster configurations (phases ≈ kπ/2), the KST/S1 barrier family whose gap tends to 0
  (S1 shows it is not a local minimum at cubic order). The outer optimiser is therefore too weak for a negative
  conclusion.
* Bug found and fixed: soft penalty µ + 20 g traded negative gap for degree (bogus values 0.746), and the
  full-space LMI (H and the mass matrix both annihilate 1) is never strictly feasible; fixed by restricting to
  1-perp and a hard margin formulation. Discarded runs kept in `work/A1_template/old_buggy/`.

Verifiers (`verification/`, see SPEC.md): finite-graph and template certifiers, 19 controlled cases pass (F02).

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | The published gap [11/16, 3/4 − η] is open (S1, Aug 2026), but S7 publicly claims up to 0.69155 since Jul-Sep 2026, so only "beat 0.69155" is left. |
| Significance if correct | 4 | Raising the lower bound is a substantial special case of the question S1 (p. 2, "11/16 ≤ µc ≤ 3/4") and Randomstrasse101 Conjecture 5 (Bandeira et al. 2025, Entry 2) pose; not a full answer. |
| Agent comparative advantage | 2 | The method that works (template SDP + certificates) is exactly what S7's agent pipeline already runs at scale (its top record.json carries "source_approach": 167, suggesting many tried variants). |
| Verification strength | 4 | Template and finite-graph certificates in ball arithmetic run in seconds (F02); finite realisation of huge blow-ups needs a structured transverse argument. |
| Compute feasibility | 4 | Inner SDP is 3 ms for m = 6; the bottleneck is outer non-convex search, fine on 1-4 cores. |
| Data accessibility | 5 | Purely synthetic. |
| Time to first falsifiable result | 4 | Reproductions and a first search took one run. |
| Path to minimum publishable unit | 2 | A template above 0.69155 with a finite realisation would publish; otherwise little is left that S7 has not already posted. |
| Prior-art saturation (5 = low risk) | 1 | Heavily targeted: public AI-agent repo active a week ago, MIT SPUR paper in Aug 2026, Randomstrasse101 listing. |
| Venue fit | 3 | Chaos / SIADS / Experimental Math accept constructions of this kind (S3, S4 appeared in Chaos). |
| Reproducibility | 4 | `bash verification/verify_all.sh` reproduces all certificates in about 2 minutes. |
| Human-expert dependency (5 = low) | 4 | Certificates are self-contained; a finite-graph realisation argument would need a careful proof review. |

Lead class (brief §5.1): extremal construction with a cheap exact certificate. Gates for track P: comparative
advantage 2 < 3, so the lead fails the track-P gate as it stands. EV per run: low; P(correct and novel) is small
because S7 is ahead with the same method, and value would be one number above S7's.

## 5. Decision

Gates: safety PASS (pure mathematics); data ethics n/a; IP none; licences: S7 has no stated licence, so none of its
files are copied into the repo (only numbers are quoted; its spec was read from /tmp).

High-ceiling test: significance 4 holds, cheap verification holds, finite reformulation holds; low competition and
"agent advantage" fail.

**Decision: PARK.** Reason: the probe produced no signal (no template with certified margin above S7's value), the
target of the lead (beat 11/16) is already publicly claimed by an AI-agent repository (F01), and our search did not
even pass its own calibration, so neither a positive nor a negative result is in reach without a stronger outer
optimiser. Revival conditions and kill criteria are in STATUS.md.

## Red-team addendum (2026-10-03; see `red_team/REDTEAM_2026-10-03.md`)

The decision above is unchanged and remains **PARK**. The red team recommends treating the lead as close to KILL.

- **Replication.** An independent replication with different algorithms reproduces F02 and F03. No labels changed.
  One remark in F02 about Canale's "first k = 34" was corrected: odd k gives smaller first k under every
  normalisation.
- **New competition.** On 2026-10-03 the S7 author opened public repositories on finite-dimensional block
  optimisation and step-graphon persistence (S13, S14). These cover this deep dive's §3 model (the quotient plus
  transverse λ_u condition), a clique blow-up stability theorem, and the planned optimality within the six-block
  topology near µ ≈ 0.691553760598.
- **Missing source.** Bramburger-Holzer-Williams, arXiv:2402.09276 (S11), was not in this deep dive. It is the
  published reference for graphon-to-graph persistence.
- **Score recommendations.** Novelty opportunity 2 → 1. Agent comparative advantage 2 → 1-2. Significance 4 → 3-4.
  The other scores stand.
- **Kill criterion (1)** for any revival is partly triggered: the method is now covered in a public repository,
  though not yet in a preprint.
