# F06 Openness and competition gate for certified lattice-allocation CSP (as of 2026-10-03)

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P

## Claim
In the 54 works citing Gusev et al. 2023 (Semantic Scholar, titles/venues; abstracts for the closest 4), no work was
found that (a) certifies global optima for compositions beyond the five Nature archetypes, (b) uses an open-source
exact solver, or (c) bounds the discrete-to-continuous energy gap. The original group remains active (Gusev co-authors
GNT-CSP, arXiv:2604.23921, Apr 2026: heuristic GNN sampler, P1, compares with ipcsp+Gurobi; Adamson CCIS 2025 chapter;
Dyer/Collins MACS NeurIPS 2025); the Koshoji line (arXiv:2404.14181, 2503.20273, 2606.07927) is rule-based GDP without
energy certificates; CRYSIM (Comm. Phys. 2025) encodes space groups/Wyckoff positions for Ising machines without
certificates. The lead's premise "symmetry-reduced encodings left as future work" is stale: the Nature work already
uses space-group orbit reduction (ipcsp `group` setting; F05).

## Evidence
`literature/sources.md`, `literature/s2_citing.txt`.

## Verification
Search-based; OpenAlex blocked (rate limit), Springer chapter paywalled; Nature paper and theses not re-read this run.

## Novelty
Novelty class (§10): literature identification (openness check only).

## Caveats and open questions
Red-team correction (2026-10-03, `red_team/RED_TEAM_2026-10-03.md` §4): the citing-works sweep misses the older exact
lattice-ordering literature, which does not cite Gusev et al.: Huang et al. PRB 94, 134424 (2016, MAX-SAT, open code),
Larsen, Jacobsen, Schiøtz PRL 120, 256101 (2018, arXiv:1712.07427, exact MIP orderings), pymatgen EwaldMinimizer
(open branch-and-bound), plus recent heuristics GOAC (npj Comput Mater 2025) and Saquai et al. arXiv:2605.24557
(May 2026). None certifies new compositions in the Gusev setting, so the narrow claim (a)-(c) stands, but (b) "open-source
exact solver" has little novelty value: exact open methods for close relatives exist since 2016, and plain enumeration
already certifies the hardest symmetric rows (F07). See `literature/sources.md` S14-S18.
Openness is of an incremental direction, not of a posed open problem; no source poses the question verbatim beyond
the Nature paper's future-work sentence (quoted from the scout record, not re-read).

## Provenance
Run claude/jolly-faraday-rc4neg, 2026-10-03. Private.

## Promotion
Not promoted.
