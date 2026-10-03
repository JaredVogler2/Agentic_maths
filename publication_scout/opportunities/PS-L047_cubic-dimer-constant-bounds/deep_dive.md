# PS-L047 deep dive: rigorous bounds on the cubic-lattice dimer constant λ_3

Run claude/jolly-faraday-hmxakl, wave 2, 2026-10-03. Template: `templates/deep_dive.md`.

## 1. Frozen statement
He (2026, arXiv:2607.28810v2, eq. 1.2): for positive integers a1,a2,a3 with a1a2a3 even let f(a1,a2,a3) be the number
of perfect matchings of the induced subgraph {0 ≤ x_i < a_i} of Z^3; "ℓ3 := lim (1/(a1a2a3)) log f(a1,a2,a3) exists
... We call ℓ3 the dimer constant of Z^3." Normalisation: **per site** (per vertex). Csikvári 2016 (ln pm(G)/v(G)),
Friedland–Peled 2005 and FKLM 2008 (h~3, divided by |m|_pr = number of sites) use the same normalisation; a per-dimer
normalisation would double all numbers. He eq. (1.3) and Theorem 1.1: (1/2)log(5^5/6^4) + 0.001 = 0.441075... ≤ ℓ3 ≤
0.452130.

Question (lead PS-L047): improve either rigorous bound. Partial results that count: any certified lower bound
> 0.441075; high value: a certified lower bound > 0.44715 (Otsuka–Akutsu 2022 TRG estimate) or upper bound < 0.44988
(Vanderstraeten–Vanhecke–Verstraete 2018 estimate). Ambiguity: none in the definition; the lower-bound value 0.441075
is attributed to Csikvári 2016 by He, but the arXiv v2 of Csikvári's paper does not state a number (published version
not read).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Hammersley 1966 (existence), Minc 1983 / Schrijver 1998 bound; as quoted in He 2026 and FP 2005 (full text of the quoting papers; originals not read), 2026-10-03 | Schrijver ⇒ λ_3 ≥ (1/2)log(5^5/6^4) = 0.440075842629 (recomputed in arb). |
| strongest current work | yes | He 2026 arXiv:2607.28810v2 full text (PDF), 2026-10-03 | Best rigorous: 0.441075 ≤ λ_3 ≤ 0.452130. Footnote 1: Csikvári privately says 0.001 can "plausibly" be improved to ≥ 0.002775 by a non-human-verified GPT computation (would give 0.442851). |
| papers citing the strongest work | partial | He 2026 is 2 months old; arXiv listing search `ti:"dimer constant"` and `au:Csikvari` (latest Csikvári listing 2026-09-16, unrelated) | No citing paper and no Csikvári preprint on λ_3 found as of 2026-10-03. OpenAlex/Semantic Scholar citing lists of Csikvári 2016 NOT checked (red team). |
| exact equations / distinctive numbers searched | yes | WebSearch "0.441" + cubic dimer; arXiv API searches listed in `literature/SOURCES.md` | Only He 2026, FP 2005, FKLM 2008, Friedland–Gurvits 2006 surface. |
| equivalent formulations / older terminology | yes | "dimer entropy h~3", "domino tilings of Z^3", "perfect matchings cubic lattice", "monomer-dimer entropy" | FP 2005 and FKLM 2008 use h~3; Klivans–Saldanha 2025 survey (domino tilings beyond 2D) gives no new numeric bound. |
| recent preprints (last 24 months) | yes | arXiv API 2024–2026: He 2026; Klivans–Saldanha 2025; Chandgotia–Sheffield–Wolfram 2023 (large deviations, no bound) | No newer lower bound. |
| theses / dissertations | no | not searched (Lundow and Markström theses are the likely ones; Umeå) | gap; red team. |
| code and data repositories | partial | none referenced by He (Java code not public in the paper) | — |
| author pages / errata | partial | arXiv listings of Csikvári and Friedland | nothing new. |
| negative results that could rule out the idea | yes | FP 2005 §8: their transfer-matrix dimer lower bound from Table 4 is 0.3794013885, "a weak lower bound"; He 2026: upscaling of torus transfer matrices "computationally prohibitive" | The transfer-matrix lower-bound route is documented as weak; this pilot quantifies how weak (F02, F03). |
| source that poses the question verbatim | yes | He 2026 §1 lists the three conflicting estimates and the bounds; FP 2005 §8 "had we computed β(m1,m2) for larger m1 and m2, we would eventually improve the permanent lower bound" (said for monomer-dimer h_3) | No source poses "separate the numerical estimates" as an open problem verbatim; the lead's framing is the scout's. |
| competition | yes (2026-10-03) | He 2026 footnote 1 and acknowledgment (GPT-5.6 Sol Ultra credited with the diagonal-layer idea; GPT computation behind Csikvári's 0.002775) | Active AI-assisted work by He and by Csikvári on exactly this constant, July–Aug 2026. Priority risk high on both sides. |
| "assume it is already solved" | yes | He 2026, FP 2005 (§§3, 6, 8), Csikvári 2014 arXiv v2 (§§1, 4) read in full on the relevant sections; FKLM 2008 intro | The best rigorous lower-bound techniques are (i) Schrijver/van der Waerden-type permanent bounds (0.440076), (ii) Csikvári's monotone gap g(p) = λ(p) − G_6(p) (0.441075; Remark 4.4 says to compute λ_L(p) for p away from 1 and use g(1) ≥ g(p)), (iii) FP Theorem 6.6 transfer-matrix bounds (0.3794 in FP; 0.38082 here). |

Lower-bound techniques that exist (rigorous): Schrijver 1998 (via Minc's reading), Friedland–Tverberg/Gurvits
density-p bounds (monomer-dimer), Csikvári 2016 monotone gap, Friedland–Peled 2005 Theorem 6.6 (reflection/Rayleigh
transfer-matrix bound). Best rigorous value: **0.441075** (Csikvári via He; the exact derivation of "+0.001" not read).

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for "certified lower bound > 0.441075" (no public improvement found),
with the explicit caveat that an unpublished, non-verified claim of 0.442851 exists (He footnote 1).

## 3. Feasibility pilot
* **Baseline (F01).** `work/A1_fp_transfer/torus_rho.c` computes certified intervals for β~(a,b) (FP's torus transfer
  matrix) by a matrix-free product, power iteration, and Collatz–Wielandt bounds recomputed in directed rounding.
  All 12 FP Table-4 values reproduced to every digit, including Lundow's (6,4); FP's lower bound 0.3794013885 reproduced
  as [0.379401388100 ± 3.3e-13]; upper bound 0.4575469308 reproduced. Independent checker
  `verification/check_transfer.py`: 9 trace identities against a direct 3D perfect-matching counter, 4 intervals
  against exact characteristic polynomials, 12 published values, 3 negative controls; ALL CHECKS PASSED.
* **Pilot (F02).** All tori with ≤ 25 sites plus (2,13), (3,9) and (4,7) were certified (about 30 min of
  2-core compute). Best Theorem 6.6 lower bound over 1562 admissible parameter sets: **λ_3 ≥ 0.3808176864**
  ((p,q,u,s,v) = (2,1,2,2,6)), i.e. 0.0603 below Csikvári's 0.441075. Negative result.
* **Reachability (F03, heuristic).** The bound is capped, even with infinite second-direction cross-sections, by the
  family limit L(p,q) = [h̆(p+2q) − h̆(2q)]/p. Finite-size estimates give L(2,1) ≈ 0.381–0.43, and every other family
  with slab thickness ≤ 6 lower. Under a fitted surface-term ansatz h̆(k) ≈ kλ + c/k, beating 0.441075 needs slab
  thickness p+2q ≥ 7–9, i.e. torus cross-sections of at least ~7×7 sites (≥ 2^49 states before symmetry), far beyond
  the 2^25-state computation that took He 16.5 h. Floating-point extrapolation, not a result.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | No public improvement of 0.441075 since 2016 (He 2026 §1), but an unpublished AI-assisted improvement to 0.442851 is announced in He's footnote 1. |
| Significance if correct | 3 | A certified lower bound > 0.441075 is a bound pushed past the published one (scale 3); > 0.44715 would settle the numerical disagreement He lists (could be 4), but F03 shows that target is out of reach for transfer matrices. |
| Comparative advantage | 2 | FP-type transfer bounds need ≥ 2^49-state matrices (F03); the remaining route (Csikvári gap plus certified monomer-dimer pressure) is the competitor's own Remark 4.4 and already being run by Csikvári with GPT. |
| Verification strength | 5 | Every number is a Perron-root bound of an explicit nonnegative matrix, certified by directed-rounding Collatz–Wielandt and checked against exact charpolys (F01). |
| Compute feasibility | 1 | The FP route needs >= 2^49 states, about 10^7 times He's 2^25-state, 16.5-hour computation (F03); the A2 route is plausible on 4 CPUs but untested. |
| Data accessibility | 5 | Pure mathematics; no data. |
| Time to first falsifiable result | 4 | The pilot produced a decisive negative signal in one run. |
| Path to minimum publishable unit | 1 | The FP route gives 0.381 < 0.441 (not publishable); an A2 improvement would be a small increment likely pre-empted by Csikvári. |
| Prior-art saturation (5 = low risk) | 2 | Two active groups (He; Csikvári + GPT) worked on exactly this constant in July–Aug 2026. |
| Venue fit | 3 | J. Stat. Phys., Electron. J. Combin. would take a certified improvement. |
| Reproducibility | 5 | `torus_rho` reproduces everything in minutes from source; checker in Python. |
| Human-expert dependency (5 = low) | 4 | Rigorous numerics are self-checking; the A2 route needs careful reading of Csikvári's Legendre-transform setup. |

Lead class (brief §5.1): rigorous numerics / certified constant bounds. Track-P gates: comparative advantage 2 < 3
→ fails the gate. EV per run: low; P(correct and novel) for the FP route ≈ 0 (cannot beat 0.441 at feasible sizes);
for an A2 route, P(novel) is reduced by the announced 0.002775 computation.

## 5. Decision
Gates: safety pass; data ethics n/a; IP/employment pass; licences pass (arXiv texts read, not committed).

High-ceiling test: significance would be 4 only for a bound in (0.44715, 0.44988); F03 shows neither rigorous route
gets there with plausible compute. Not added to the high-ceiling shortlist.

**Decision: PARK** (attack A1, Friedland–Peled transfer-matrix lower bound: **KILL**).
Reason: the certified FP bound at all feasible sizes is 0.3808, and the family-limit analysis says slab thickness
≥ 7–9 (≥ 2^49 states) is needed merely to reach 0.441; the discriminating targets (0.44715 / 0.44988) are further out.
The only plausible certified-improvement route (A2: Csikvári's monotone gap g(1) ≥ g(p) with a rigorous lower bound
on the lattice entropy λ_3(p) at an intermediate density p, obtained from certified lower bounds on the monomer-dimer
pressure on a grid of activities) is the method of the current record holder, who has announced an (unverified)
0.002775 improvement via GPT (He 2026, footnote 1). Unpark only if (a) by 2027-04 no Csikvári/He preprint with a
certified lower bound has appeared, in which case A2 becomes a reasonable 2–3-run project for a certified bound
0.4425–0.4435, or (b) a new comparison inequality appears that turns He's diagonal-layer matrices into lower bounds.

Kill criteria (pre-registered 2026-10-03): A1 is dead. A2 is killed if a public certified lower bound ≥ 0.4428 appears,
or if a pilot shows g(p) − certification error ≤ 0.001 for every p where the monomer-dimer pressure can be certified to
1e-4 on 4 CPUs.
