# F01 Openness and competition gate for the Z^3 SAW upper bound (2026-10-03)

Opportunity: PS-L045 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` (was `OPEN_CONFIRMED_AS_OF_20261003`; changed by red team 2026-10-03c) · Track(s): P

## Red-team correction (2026-10-03c)
The openness claim below is REFUTED. MacDonald, Joseph, Hunter, Moseley, Jan, Guttmann, "Self-avoiding walks on the simple cubic lattice", J. Phys. A 33 (2000) 5973-5983, doi:10.1088/0305-4470/33/34/303, abstract (Crossref/OpenAlex): "A new, improved rigorous upper bound for the
connective constant µ<4.7114 is obtained." This is below PT's 4.7387 and below F03's 4.7319. Kim–Pinna (2025)
and MathWorld overlooked it; their 'state of the art' quotations are wrong. Full text not read (paywalled), so the
method and rigour of 4.7114 are taken from the abstract. See `red_team/REDTEAM_2026-10-03c_cubic-k16.md`.

## Claim (original, now refuted)
As of 2026-10-03, the best published rigorous upper bound found for the connective constant of the simple cubic
lattice is mu(Z^3) <= 4.7387 (Pönitz–Tittmann 2000, Table 2, memory k = 14), quoted as 4.73871 by Kim–Pinna
(arXiv:2509.04568, Sept 2025: "Current state-of-the-art for rigorous bounds ... 4.57213 <= mu <= 4.73871 for the cubic
lattice (Hara et al., 1993, Pönitz and Tittmann, 2000)"). MathWorld (fetched 2026-10-03) lists the older 4.7476
(Noonan 1998). No post-2000 improvement was found. Observed, not proved: a literature search can miss things.

## Evidence
`literature/sources.md` S1-S8; `deep_dive.md` §2. S1 and S2 read in full; S3 relevant passages in full text.

## Verification
Single agent; correlated. Blocked: Semantic Scholar citations of S1 (HTTP 429), OpenAlex (budget), Alm's page (503).
Not read: Madras–Slade (1993) book, Guttmann (ed.) "Polygons, Polyominoes and Polycubes" (2009), theses.

## Novelty
Searches: "4.73871", "4.7387" cubic, "4.7319"/"4.73191" (after the result), "finite memory" SAW upper bound,
Couronné Z^3, arXiv API newest 40 "connective constant" abstracts (to 2026-09-23).
Novelty class (§10): literature identification (status of the bound), not a result.

## Caveats and open questions
Competition: Couronné (2022, Z^2) states which of his simplifications carry over to Z^3 but did not do it; Kim–Pinna
(2025) have a PT implementation for other walk models. Either could publish a Z^3 bound at any time.

## Provenance
claude/jolly-faraday-tnc5k0, 2026-10-03, autonomous run. Private.

## Promotion
Not promoted.
