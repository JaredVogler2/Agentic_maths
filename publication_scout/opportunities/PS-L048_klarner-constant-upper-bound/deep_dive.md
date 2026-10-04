# PS-L048 deep dive: rigorous upper bound on Klarner's constant (polyomino growth constant)

## 1. Frozen statement
Klarner's constant lambda = lim A(n)^{1/n}, A(n) = number of fixed (translation-classes) polyominoes with n cells
(OEIS A001168). Bui (arXiv:2511.00461v2): "Using a small system of convolution-type recurrences, we obtain
lambda <= 4.5238." Target: a rigorous lambda <= B with B < 4.5238 and an exactly checkable certificate. Lead's
minimal publishable improvement: "A certified upper bound below about 4.50 ... with an exactly checkable
certificate". Ambiguity: none in the constant; "rigorous" here means a complete proof, which for the F04 route
includes Bui's (unrefereed) Lemma 'full'.

(Section 2, the novelty/openness gate, was written at 05:25 UTC on 2026-10-04, before any computation beyond reading.)

## 2. Prior-art audit (§12) -- gate written before compute
See literature/sources.md for full source notes. Access date for everything: 2026-10-04.

| step | done? | what was searched / read (inspection level) | finding |
|---|---|---|---|
| earliest relevant work | yes (via secondary) | Eden 1961 (27/4), Klarner-Rivest 1973 (4.649551, 2+2sqrt2) as summarised in Bui 2412.20143 and 2511.00461 (full text of Bui) | UNVERIFIED_FROM_MEMORY for primary texts; values as quoted by Bui |
| strongest current work | yes | Bui arXiv:2511.00461 v2 (6 May 2026), PDF + TeX source read in full; v1 abstract read | lambda <= 4.5238, 17-type convolution system, rational certificate (zeta = 10000/45238) |
| papers citing strongest work | partial | arXiv API full-text searches (Klarner; polyomino AND growth; polyominoes AND "upper bound"; polyominoes newest 12) | no paper after 2511.00461v2 improves 4.5238; Semantic Scholar/Google Scholar citation lists not checked |
| distinctive numbers | yes | web search "4.5238", "Klarner's constant upper bound 2026" | only Bui's paper |
| equivalent formulations | yes | "lattice animals" "growth constant" (arXiv API); polyiamond analogue (Bui 2510.06806; Barequet-Rote-Shalah polyiamond paper, full text read sec. 1-2) | BRS used exact counts T(n), n<=75, inside a dominating recurrence (polyiamonds); BRS EuroComb 2015 polyomino version was found erroneous (per BRS polyiamond paper) |
| recent preprints (24 months) | yes | arXiv API sorted by date (to 2026-09-24) | Bui 2412.20143 (Dec 2024), Bui 2511.00461 v1 (Nov 2025)/v2 (May 2026), Bui 2510.06806 (polyiamonds, v2 Jan 2026); no Barequet polyomino-bound paper since 2019/2022 |
| theses | no | not searched (Shalah PhD thesis, Technion, likely contains BS computations) | gap |
| code/data repos | no | GitHub not searched | gap |
| author pages | partial | Bui FU Berlin page has 'klarner-recur.pdf' (search hit, not opened) | - |
| negative results | yes | BRS polyiamond paper: polyomino composition bound of BRS 2015 invalid | relevant caveat for count-based methods |
| competition / AI | yes | arXiv: polyomino AND (LLM OR AlphaEvolve OR agent) | AI papers touch polyomino *packing* only; 0 AI-credited Klarner results in last 30 days |

**Openness:** As of 2026-10-04 the best rigorous upper bound found is lambda <= 4.5238 (Bui, arXiv:2511.00461v2).
No later improvement found. Label: OPEN_CONFIRMED_AS_OF_20261004 (observed; a literature search can miss things,
especially theses and non-arXiv proceedings).

**Competition:** HIGH, single active author. Bui's v1 abstract says "The framework can be extended, with modest
computational assistance, to further tighten the bound" -- i.e. the obvious computational extension is announced by
the author. Not a heavily AI-targeted list; §5 park rule (3+ AI-credited results in 30 days) not triggered.

## 3. Feasibility pilot (two work blocks, about 20 CPU-minutes total)
* Reproduction (F02): Bui's three bounds reproduced exactly; A001168 reproduced to n = 18; Bui's 17-type system
  threshold is about 4.52354, so its 4.5238 is essentially tight.
* Finite check (F03): Bui's inequalities hold for all n <= 18 (468 instances).
* One improvement idea (F04): start Bui's dominating sequences from exact counts for n <= N instead of n = 1. Proof
  sketch in F04; certificate N = 18 gives lambda <= 4.4980 (exact check by an independent sympy-based checker,
  9/9 negative controls rejected). Float trend (F05): still falling about 0.003 per extra exact term at N = 18.

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | Gap confirmed 2026-10-04 (F01) and F04 already goes below the published 4.5238; but the idea is the obvious extension Bui announced. |
| Significance | 3 | A certified improvement of the best upper bound on a classical constant (Bui 2025/2026 abstract calls 4.5238 an improvement of the "state-of-the-art"); not a named open question, incremental (0.026). |
| Comparative advantage | 4 | Exact enumeration / transfer-matrix counting at scale plus exact certificates is precisely agent work (levers 2, 3, 1); F04 took one work block. |
| Verification strength | 4 | Rational certificate checked in seconds by an independent checker; counts cross-checked (OEIS, second algorithm n <= 12); remaining dependency on Bui's hand lemma. |
| Compute feasibility | 4 | N = 18 in 11 core-minutes; N = 20 in 2 x 12.8 core-minutes with RT01's enumerator (corrected after RT01 C2); a TM counter would reach N ~ 30 on 4 CPUs (estimate). |
| Data accessibility | 5 | Everything synthetic / public (arXiv, OEIS). |
| Time to first falsifiable result | 5 | Done in this run (F04). |
| Path to minimum publishable unit | 3 | A short note "exact initial terms in convolution systems" with a bound well below 4.50 is plausible; at 4.498 it is thin. |
| Prior-art saturation (5 = low risk) | 2 | Active single author (Bui) explicitly planning computational extensions; BRS used counts for polyiamonds. |
| Venue fit | 3 | EJC, Discrete Math., ANALCO/LATIN short paper, or a joint note with Bui. |
| Reproducibility | 5 | One C file + three Python scripts, minutes. |
| Human-expert dependency (5 = low) | 3 | Proof relies on Bui's hand lemma; an expert (or Bui) should check the combined argument. |

Lead class (§5.1): rank 1 (certified bound with checkable certificate). Gates for track P: comparative advantage 4 >= 3,
verification 4 >= 3: PASS. EV per run (ordinal): high for the next 1-2 runs (cheap, likely to push the bound to
~4.47-4.48 with N ~ 22-26), then dominated by the competition risk with Bui.

## 5. Decision
Gates: safety pass (pure mathematics); data ethics n/a; IP/employment pass; licences: arXiv full texts not committed
(only notes and hashes), OEIS data CC BY-SA (b-file stored with attribution header).

High-ceiling test: not a high-ceiling problem (significance 3).

**GO** (ladder 3, recommended role: secondary). Reason: in one work block the pilot produced an exactly certified
bound below the best published one (4.4980 < 4.5238, conditional on Bui's lemma), with a clear, cheap next lever
(more exact terms via faster counting) and cheap verification. The decisive risk is competition from Bui, so the next
runs should be short and decisive.

Kill criteria (pre-registered 2026-10-04): see STATUS.md (K1-K4).

## 6. Red team and integration (2026-10-04)
RT01 (`red_team/RT01_20261004.md`): **SURVIVES_WITH_CORRECTIONS.** The F04 argument (steps 1-4) was re-derived on
paper and is correct; a second, differently rooted enumerator reproduced all 306 counts for n <= 18; the 4.4980 boundary
was reproduced independently (4.4979 fails); Lemma 'full' holds for n = 2..20; no literature collision.
Corrections applied by the integrator: C1 (the checker's `nsimplify` could silently alter rationals) fixed — `ev()`
now uses exact Rational substitution with an `is_Rational` assertion; all certificates re-checked (discovery
N = 18 / N = 14 outputs byte-identical to before; an alternative N = 18 certificate that crashed before now passes);
negative controls extended to 11 (two at slack scale), 11/11 rejected. C2 timing corrected. New finding F06: certified
λ <= 4.4922 at N = 20 (two checkers; n = 19, 20 counts single-implementation). Score changes: verification strength
stays 4 (two independent checkers and enumerators now, but the hand lemma remains); compute feasibility stays 4.

## 7. Final decision
**GO** (ladder 3, recommended role: secondary). Reason: the certified improvement survived an adversarial red team
with only a verifier-hygiene correction, and extended to λ <= 4.4922 (N = 20) exactly as F05 predicted. Remaining
blockers are well-defined and cheap: an independent line-by-line read of Bui's Lemma 'full' appendix and a second count
for n = 19, 20; then push N >= 22. Competition with Bui remains the dominant risk, so runs should stay short.
Kill criteria K1-K4 unchanged (STATUS.md).
