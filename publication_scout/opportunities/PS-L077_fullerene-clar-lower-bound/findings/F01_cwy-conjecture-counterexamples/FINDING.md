# F01 Eight fullerenes with v ≤ 80 violate C(G) ≥ (v−20)/10 (Carr–Wang–Ye Conjecture 2.6, part (a))

Opportunity: PS-L077 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P, O

## Claim
Computationally certified (exact, exhaustive). Take fullerene graphs (3-regular plane graphs whose faces are 12
pentagons and v/2 − 10 hexagons) and the Clar number C(G) = max |H| over sets H of pairwise vertex-disjoint hexagonal
faces for which G − V(H) has a perfect matching. Then exactly the following fullerenes with 20 ≤ v ≤ 110 satisfy
C(G) < (v−20)/10. Labels n:p are ranks of the canonical general face spiral (Fowler–Manolopoulos convention, as in
Fowler et al. 2026); "idx" is the 0-based position in buckygen 1.1 `-d` output.

| label | idx | C(G) | (v−20)/10 | canonical spiral (pentagon positions) | Aut order | pentagon adjacencies |
|---|---|---|---|---|---|---|
| 44:38 (D3d) | 79 | 2 | 2.4 | 1 2 3 5 7 9 17 19 21 22 23 24 | 12 | 12 |
| 62:1824 | 1217 | 4 | 4.2 | 1 2 4 8 13 18 20 25 30 31 32 33 | 2 | 6 |
| 68:6331 | 288 | 4 | 4.8 | 1 2 11 13 16 18 19 21 24 26 35 36 | 24 | 6 |
| 72:10482 | 9297 | 5 | 5.2 | 1 2 9 11 13 15 26 29 31 33 35 37 | 1 | 3 |
| 74:13295 | 10430 | 5 | 5.4 | 1 2 9 11 13 15 26 29 31 33 36 39 | 2 | 2 |
| 74:13492 | 12414 | 5 | 5.4 | 1 2 9 11 13 24 27 28 30 32 34 36 | 3 | 3 |
| 78:22010 | 20959 | 5 | 5.8 | 1 2 9 11 13 25 26 28 30 32 34 41 | 2 | 2 |
| 80:31924 (Ih, IPR) | 31551 | 4 | 6 | 1 8 10 12 14 16 28 30 32 34 36 42 | 120 | 0 |

So Conjecture 2.6 as quoted by Graver–Hartung (MATCH 87 (2022) p. 641: "Let G be a fullerene graph with v vertices.
Then C(G) ≥ (v−20)/10 …") is false. The smallest counterexample is 44:38; the most striking is icosahedral C80
(80:31924, isolated-pentagon), with a deficit of 2. The six counterexamples with v ≢ 0 (mod 10) satisfy
C = ⌊(v−20)/10⌋, so a floor reading would survive them; C80 Ih violates every rounding. In the swept range there is no
counterexample for 82 ≤ v ≤ 110 (F03).

## Evidence
* Search: `work/A2_cengine/clarbound.c` (sweep outputs `work/A2_cengine/out/v<v>.txt|.sum`); `work/A1_cpsat/clar_cpsat.py`
  (all isomers v ≤ 70).
* Lists: `work/results/violators.json`, `work/results/case_labels.json`, `verification/describe_violators.out`.

## Verification
1. Three independent exact solvers agree on every one of the 8 graphs: the C DFS + blossom engine; CP-SAT
   (`verification/describe_violators.out`, column C_cpsat); and the definition-level verifier
   `verification/verify_clar_value.py`. The verifier uses networkx faces and Edmonds matching. It finds a witness of
   size C, checks it edge by edge, then enumerates every resonant set of hexagons recursively (valid because resonance
   is closed under subsets) and finds none of size C + 1. Output `verification/verify_violators.out`: "CHECKED 8
   claims, 8 verified".
2. For 44:38, a separate exhaustive check lists all 76 triples of pairwise disjoint hexagons, each with 0 perfect
   matchings of the remainder (perfect matchings counted by an exact recursion). The graph has no non-facial 6-cycles.
   Its Kekulé count K = 765 matches Witek–Kang 2020 and Fowler et al. 2026, which shows it is the same isomer.
3. Published-value controls (`verification/controls.out`, 36 checks): isomer counts v ≤ 70, C(C60 Ih) = 8,
   C(C70 D5h) = 9, and rejection of wrong claimed values (C ± 1) and of 4 mutated witnesses.
4. Agreement with published tables: our minima per v equal Fowler et al. 2026 Table 1 for every n ≤ 84; our histograms
   equal Witek–Podeszwa 2024 Table 1 for every n = 52..70.

Caveat: all checks were written and run by one agent in one session; they share the buckygen generator. This is
correlated evidence; a blind replication is required (replication brief in the run summary).

## Novelty
Searched 2026-10-03 (see `literature/NOTES.md`, `deep_dive.md` §2). The Clar values themselves are **already
published**. Fowler, Myrvold, Vandenberg, Hartung, Graver, "Clar and Fries structures for fullerenes", Art Discrete
Appl. Math. 9 (2026) #P1.02 (online 6 Aug 2025), Table 1, gives minimum Clar numbers 2, 4, 4, 5, 5, 5, 4 for
n = 44, 62, 68, 72, 74, 78, 80, and Fig. 1 shows 44:38 with C = 2. Witek–Podeszwa 2024 Table 1 shows one isomer with
Cl = 4 at n = 62 and at n = 68. Neither paper mentions the Carr–Wang–Ye conjecture; Fowler et al. do not cite it.
Graver–Hartung (2022, received Sept 2021) call the conjecture open. So does Slobodin's 2025 PhD thesis (U. Victoria,
co-supervised by W. Myrvold, a co-author of Fowler et al.): "conjectured that C0(G) ≥ (n − 20)/10 for all fullerenes".
No source found states that the conjecture is false.
Novelty class (§10): **literature identification** (the counterexamples are implicit in published tables; the
consequence for the conjecture appears unrecorded), together with **stronger or certified verification of a known
claim** (independent certified recomputation of the published minima, with explicit isomer identities and
certificates).

## Caveats and open questions
* The original wording in Carr–Wang–Ye (Discrete Optim. 13 (2014) 49–54) was not read (paywalled). If the original
  restricts v, or Graver–Hartung misquoted it, the claim must be re-scoped (kill criterion K1). Owner action: obtain
  the PDF.
* Does the bound hold for every v ≥ 82? F03 confirms it up to the swept range; a proof is open.
* Why these graphs: 44:38 has two polar clusters of pentagons (D3d); C80 Ih is the chamfered dodecahedron (Goldberg
  (2,0)), UNVERIFIED_FROM_MEMORY identification by symmetry order 120 and IPR.

## Provenance
Found by the PS-L077 discovery agent (branch claude/jolly-faraday-jywcwv, 2026-10-03), directed by the lead record
(scout TCPE-07). Reproduce: `python3 verification/verify_clar_value.py verification/claims_violators.json` (about
3 CPU-minutes; needs `work/buckygen/buckygen-1.1/buckygen` compiled with `make`). Disclosure: private.

## Promotion
Not promoted. Together with F02 and F03, this is the core of one short note: "The Carr–Wang–Ye lower bound for fullerene
Clar numbers fails for v ≤ 80 and holds for 82 ≤ v ≤ N".
