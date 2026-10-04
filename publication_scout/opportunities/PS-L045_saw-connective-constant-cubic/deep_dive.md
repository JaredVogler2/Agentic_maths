# PS-L045 deep dive: rigorous upper bound on the SAW connective constant of Z^3

Session claude/jolly-faraday-tnc5k0, 2026-10-03. Sources: `literature/sources.md` (S1-S8).

## 1. Frozen statement
Lead record (raw_leads.json, PS-L045): "Improve the rigorous upper bound mu(Z^3) <= 4.73871 (Pönitz–Tittmann 2000)
for the SAW connective constant on the simple cubic lattice (numerical estimate about 4.684) ... and publish the bound
with an exactly checkable Perron-root certificate."

Definitions. c_n = number of n-step self-avoiding walks on Z^3 from the origin; mu = lim c_n^{1/n} (exists by
submultiplicativity). A rigorous upper bound is any lambda with a proof that mu <= lambda. Solution = a lambda strictly
below the best published rigorous bound, with a certificate checkable in exact arithmetic.

Ambiguity noted: S1 (the cited source) prints the Z^3 bound as **4.7387** (Table 2, k = 14); the 5-digit value 4.73871
appears in S3 (Kim–Pinna 2025) and the lead. Whether 4.7387 is a rounded-up or rounded-to-nearest value of the k = 14
memory constant mu(3,14) is not stated in S1 beyond "The values shown are true upper bounds." An exact recomputation of
mu(3,14) settles this (pilot, section 3).

## 2. Prior-art audit (§12), written before any compute (2026-10-03)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | S1 references (Fisher–Sykes 1959, Wall–White 1976, Alm 1993, Noonan 1998) — citations only (UNVERIFIED_FROM_SOURCE_S1) | memory-k / no-short-loop walks are the classical upper-bound device |
| strongest current work | yes | S1 full text; S2 full text; S3 relevant passages (full-text grep) | Z^3: 4.7387 (S1, k=14) still cited as state of the art in Sept 2025 (S3). Z^2: 2.662342426 (S2) |
| papers citing the strongest work | partial | Semantic Scholar citations of S2: one citer (S3). S1 citers: Semantic Scholar 429, OpenAlex budget exhausted -> BLOCKED; replaced by arXiv API abstract search (S8) and 4 web searches | no citer improves Z^3 |
| exact equations / distinctive numbers searched | yes | "4.73871", "4.7387" cubic, "4.756" (web search) | only S1, S3, MathWorld-type pages; nothing lower |
| equivalent formulations / older terminology | yes | "walks with finite memory", "Goulden-Jackson cluster", "Alm matrix method", "automaton" | Alm 1993 4.756 (snippet), Noonan 1998 4.7476 (via S1) |
| recent preprints (last 24 months) | yes | arXiv API, newest 40 abstracts with "connective constant" (to 2026-09-23); S3, S4 | S4 weighted only; S3 other models (SOW/surfaces); "Self-avoiding walks on cubic graphs and local transformations" (arXiv 2601.12571, title only) concerns cubic (3-regular) graphs, not Z^3 |
| theses / dissertations | no | not searched (time) | gap |
| code and data repositories | yes | github qhe28/weighted_connective_constant (README via fetch) | Alm-type weighted code; no unweighted Z^3 record |
| author pages / errata | partial | Alm page (503, blocked); Couronné arXiv listing v2 only | — |
| negative results that could rule out the idea | yes | S2 last section | S2 states only two of its simplifications transfer to Z^3 (planarity-based ones do not) -> smaller gains expected in Z^3 |
| source that poses the question verbatim | n/a | no source poses "improve the Z^3 upper bound" as an open problem; S3 lists 4.73871 as state of the art | significance is a record in a classical table, not a posed problem |
| competition (date checked 2026-10-03) | yes | S2 (Couronné, 2022, Z^2 only, nothing since), S3 (Kim–Pinna 2025, PT method adapted to other walk models — they have the tooling), S4 (He 2025, weighted) | medium: Kim–Pinna and Couronné could do Z^3; no public Z^3 attempt found |
| "assume it is already solved" | partial | S1, S2 read in full, S3 relevant parts; Madras–Slade book and Guttmann's "Polygons, Polyominoes and Polycubes" not read | gap: book tables not checked |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (with the gaps above: theses, books, S1-citer list blocked).

## 3. Feasibility pilot
Two work blocks, about 0.3 CPU-hours in total (all compute after §2 was written).
- `work/A1_pt_automaton/build.cpp`: PT memory-k automaton with hyperoctahedral quotient, power iteration, exact
  integer Collatz–Wielandt certificates (`repair.cpp`, `lowcert.cpp`). Reproduced all 16 entries of PT Table 2
  (F02; `reproduction/REPRODUCTION.md`).
- Extension: d = 3, k = 16: 12,994,574 states, 117 s, 1.2 GB. Certified 4.7319084992 <= mu(3,16) <= 4.7319086194,
  hence mu(Z^3) <= 79388253/2^24 = 4.7319086194 < 4.7387 (F03). Exact checker `verification/check_cert.py`
  (all rows, negative controls rejected).
- Side result: PT's 9-digit 2D value 2.679192495 lies below the certified lower bound 2.6791925998 for mu(2,22) (F04).
- k = 18 in Z^3 is out of reach of this implementation on this machine (F05).

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | No Z^3 improvement since 2000 found (F01); S3 (Sept 2025) still quotes 4.73871. |
| Significance | 2 | A certified record in a classical table (Madras–Slade/Finch/MathWorld-type), third-decimal gain; no one poses it as an open problem. |
| Agent comparative advantage | 4 | Pure engineering + compute + exact certificates; done in two work blocks (F03). |
| Verification strength | 4 | Integer CW certificate checked in seconds-minutes; automaton correctness by argument plus OEIS count agreement; algorithm-level independent check only for small k. |
| Compute feasibility | 4 | k = 16 in 2 min; k = 18 needs a memory-lean rewrite or a bigger machine (F05). |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 5 | Hours (done). |
| Path to minimum publishable unit | 3 | A short note (k = 16, possibly 18, with certificates and the F04 correction) fits EJC/J. Phys. A-type venues; incremental. |
| Prior-art saturation risk | 3 | Classical topic, few recent papers; theses/books not yet read. |
| Venue fit | 3 | Electron. J. Combin., J. Phys. A, Experimental Math. accept certified constant bounds. |
| Reproducibility | 5 | One command, deterministic, minutes. |
| Human-expert dependency | 4 | Reviewable by a combinatorialist without heavy domain work. |

Competition (checked 2026-10-03): medium (Couronné 2022 Z^2; Kim–Pinna 2025 PT tooling; He 2025 weighted). Lead class
(§5.1): certified numeric record via exact certificate. Gates: comparative advantage 4 >= 3, verification 4 >= 3: pass.
EV per run: P(correct and novel) about 0.7 (argument simple; residual risk = missed literature) x value modest x
P(terminal) about 0.5 / about 4 remaining runs: moderate; better than average for the portfolio because it is cheap.

## 5. Decision
Gates: safety pass (pure maths); data ethics n/a; IP/employment: none; licences: own code, OEIS b-files (CC BY-SA
excerpt, 20 lines kept for checking).
High-ceiling test: significance 2, so not a high-ceiling candidate.

**GO** (§9.6 signal: a certified bound below the published 4.7387). Next: red team + algorithm-level independent
re-derivation of the k = 16 bound; read Madras–Slade / Guttmann (2009) tables and theses for a missed Z^3 bound;
attempt k = 18 with a memory-lean store and/or Couronné's small-bridge simplification.
Kill criteria: K1 a published or posted Z^3 bound <= 4.7319 found -> KILL (PRIOR_ART_COLLISION, record as
rediscovery); K2 the red team finds a flaw in the superset argument or the certificate -> FALSIFIED; K3 if after 2
more runs neither k = 18 nor a simplification improves on 4.73191 and the owner sees no venue for a k = 16 note -> PARK.

## 6. Red-team addendum (2026-10-03c)
The §2 audit missed MacDonald, Joseph, Hunter, Moseley, Jan, Guttmann, "Self-avoiding walks on the simple cubic lattice", J. Phys. A 33 (2000) 5973-5983, doi:10.1088/0305-4470/33/34/303 (abstract: rigorous mu < 4.7114). The GO decision in §5 rested on F03 beating the
published state of the art; it does not. Decision revised: PARK (`PRIOR_ART_COLLISION`, pre-registered K1).
