# F01 Exhaustive enumeration of the 33-bus DNR with an AC load flow is prior art (Morton & Mareels 2000)

Opportunity: PS-L079 · Date found: 2026-10-03 · Label: `PARTIAL_PRIOR_ART` · Track(s): P, O

## Claim
The deep-dive question "has anyone found the 33-bus optimum by enumerating all spanning trees with an exact AC load
flow?" is answered in print: Khodabakhsh et al. (arXiv:1711.03517, read in full) state that the global optimum
{7,9,14,32,37}, 139.552 kW, "was found in [15] (by enumerating all 50751 spanning trees)", [15] = Morton & Mareels,
IEEE Trans. Power Delivery 2000 (bibliographic details UNVERIFIED_FROM_MEMORY; not read). Several later
exhaustive-search studies on the 33-bus (Thapar thesis, BEEI 6206; snippet level) report 202.7 -> 139.6 kW. What was
NOT found: a certificate valid for all AC solutions (rigorous enclosure + lower bound), or a systematic audit.
Literature identification (reading), not a computed result.

**Addendum (finalizer, 2026-10-03, after red team):** a second, recent and full-text-verified brute-force
confirmation exists: F. Bohigas-Daranas, E. Prieto-Araujo, O. Gomis-Bellmunt, "Distribution Network Reconfiguration: A
Reproducible Benchmark of Heuristic, Metaheuristic and Mathematical Methods", arXiv:2511.22957v2 (16 Sep 2026; local
`red_team/lit/2511.22957.txt`, read in full by the red team). It re-implements Morton's brute force and seven other
methods in one open-source Python framework (claimed repository github.com/Ferranbd/DNRlib, not cloneable without
credentials on 2026-10-03) on 16/33/69/118-bus systems; its Table 6 reports 139.55 kW for the 33-bus, "validated by
using the brute force algorithm", with float Newton-Raphson only and no rigorous certificate. Its Table 8 describes
Taylor's MIQP as globally optimal only within the simplified-DistFlow model. This further reduces the value of F01/F02:
the 33-bus optimum is confirmed by brute force at least twice in print (2000, 2026).

## Evidence
`literature/arxiv1711.03517.txt` (Table 1 and Section 7 text), `red_team/lit/2511.22957.txt` (Tables 6 and 8),
`literature/sources.md` S1, S2, S7, S11.

## Verification
Two agent readers (deep dive: S1; red team: S1 re-checked plus S11); quotes re-extracted with pypdf from the arXiv
PDFs on 2026-10-03. Correlated (all agents).

## Novelty
Searches listed in `work/SEARCH_LEDGER.md`. Novelty class (§10): literature identification.

## Caveats and open questions
Morton & Mareels's paper itself was not read (IEEE paywall); whether they used an exact load flow or an incremental
approximation is unverified. Jabr-Singh-Pal 2012 and Taylor-Hover 2012 (MISOCP, global w.r.t. SOC relaxation, exact
on trees if the relaxation is tight) were not read: they may already provide certificates for 33/69/119/136-bus.

## Provenance
PS-L079 deep-dive agent, run claude/jolly-faraday-03q2px, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
