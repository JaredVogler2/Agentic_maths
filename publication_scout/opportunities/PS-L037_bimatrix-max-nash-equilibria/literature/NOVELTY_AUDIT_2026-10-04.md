# PS-L037 F03 novelty audit (brief §12 steps 2-9, 11, 12), 2026-10-04

Run: claude/jolly-faraday-ydip6g (statement-fidelity / novelty stage). Claim audited: "the maximum number of Nash
equilibria of a nondegenerate 4 × 6 bimatrix game is 29" (upper bound new; lower bound = S1 Thm 8 / (16)).
Web access: yes (arXiv API via curl, WebSearch, WebFetch, Zenodo API, Semantic Scholar API, OEIS JSON). Google
Scholar, MathSciNet/zbMATH full search, and publisher full texts were not used (not reachable / paywalled).

## Sources and searches

Inspection levels: full_text, abstract, metadata, snippet. All accessed 2026-10-04.

| # | step | source / query | where | inspection | result |
|---|---|---|---|---|---|
| 1 | 2 (strongest) | S1 Ickstadt-Theobald-von Stengel, Equilibrium Numbers in Non-Square Bimatrix Games, arXiv:2609.24878v1 (2026-09-21), not peer reviewed | arXiv | full_text (sha256 cbee474f...6a6b) | settles 2×n, 3×n, 4×5; 4×6 only via general 4×n bound, Thm 8/(16) construction (30 eq.), Thm 10 (optimal within dual-cyclic pairs), p.20 conjecture, Conj. 16; no 4×6 maximum stated; no use of 10-vertex 4-polytope list (see expert_review/STATEMENT_FIDELITY.md) |
| 2 | 2 | S2 same authors, A Stable-Set Bound ..., arXiv:2411.12385v3, MOR 2025 doi:10.1287/moor.2024.0809, peer reviewed | arXiv | full_text (sha256 9e7d66d4...01d4) | Thm 3; 5×5 = 31; no non-square results |
| 3 | 2 (earliest) | Keiding 1997, GEB 21:148-160, "On the maximal number of Nash equilibria in an n×n bimatrix game" | ideas.repec / WebSearch | snippet + abstract-level summary | n×n only (4×4 = 15) |
| 4 | 2 | McLennan & Park 1999, GEB 26:111-130, "Generic 4×4 two person games have at most 15 Nash equilibria" | repec / Bristol repository | snippet | 4×4 only |
| 5 | 2 | Quint & Shubik 1997, IJGT 26:353-359 (4×n bound per S1 p.19; "bounds ... when min(m,n) ≤ 4" per snippet) | WebSearch | snippet; Cowles DP 1095 fetched = a different Q-S paper (coordination game, scanned PDF, not text-searchable) | general bound (n^2+5n+2)/2 = 34 at n = 6; no exact 4×6 value |
| 6 | 2 | von Stengel 1999, DCG 21:557-568 | cited in S1/S2 | metadata (as cited) | square games, 6×6 ≥ 75 |
| 7 | 3 (citing works) | Semantic Scholar API citations of arXiv:2609.24878 and arXiv:2411.12385 | api.semanticscholar.org | metadata | S1: 0 citing papers; S2: 1 citing paper (= S1) |
| 8 | 6 (preprints) | arXiv API: all:"equilibrium numbers" | arXiv | metadata | only S1 relevant (20 hits) |
| 9 | 6 | arXiv API: all:"stable-set bound" | arXiv | metadata | only S2 |
| 10 | 5/6 | arXiv API: abs:"number of Nash equilibria" AND abs:bimatrix | arXiv | metadata | 0 hits |
| 11 | 5/6 | arXiv API: abs:"maximal number" AND equilibria AND bimatrix; abs:"maximum number" AND "Nash equilibria" AND polytope | arXiv | metadata | only S1 |
| 12 | 6 | arXiv API: abs:bimatrix AND abs:equilibria, newest 8 (to 2026-10-04) | arXiv | metadata (titles) | nothing on equilibrium numbers after S1 (2609.23879 PPADS index; 2608.18067 rank-1; 2608.00453; 2607.10552; 2607.07517; 2511.19307; 2507.05171) |
| 13 | 5 | arXiv API: abs:"best-response polytope"; abs:"dual cyclic" AND equilibria; abs:"Quint-Shubik"; abs:"non-square" AND bimatrix; abs:"Nash equilibria" AND "cyclic polytopes" | arXiv | metadata | S1, 2102.04580, 1109.6182 only; others 0 |
| 14 | 6 | arXiv API: abs:"simple 4-polytopes"; abs:"simplicial 4-polytopes" AND "10 vertices" | arXiv | metadata | 6 / 0 hits, none on games |
| 15 | 7 (authors) | arXiv API au:Ickstadt, au:von_Stengel, au:Theobald_T, au:Firsching (newest) | arXiv | metadata | no post-S1 paper by these authors on equilibrium numbers; Firsching's 2026 papers are on AI formal proof / Formal Conjectures benchmark (titles only) |
| 16 | 7 | B. von Stengel homepage http://www.maths.lse.ac.uk/Personal/stengel/ (last change 13 Feb 2026) | web | full page | no mention of equilibrium numbers results; publications page URL guessed returned 404 (not found) |
| 17 | 7 | T. Theobald homepage math.uni-frankfurt.de/~theobald/ | WebFetch | full page (summarized by fetch model) | no mention of 4×5/4×6 or new data |
| 18 | 6/7 | Theobald's data page math.uni-frankfurt.de/~theobald/nash-5x5/ | WebFetch | full page (summarized) | data for neighborly 5-polytopes with 10 facets and simple 4-polytopes with 8 and 9 facets only; no 10-facet 4-polytope data |
| 19 | 6 | Zenodo API: "Stable-set bounds for 5x5-games" doi:10.5281/zenodo.17162396 (2025-09-19) and searches q=Ickstadt, title:"stable-set" | zenodo.org | metadata + file list | files data-8-4.txt, data-9-4.txt, data-10-5-neighborly.txt; no 10-facet 4-polytope file; no other record |
| 20 | 6 (data) | Firsching polytope page firsching.ch/polytopes | WebFetch | full page (summarized) | counts 37 / 1142 / 162004 for d = 4, n = 8, 9, 10; no mention of games |
| 21 | 6 (theses) | WebSearch "Constantin Ickstadt Dissertation Goethe-Universität ..."; Frankfurt repository publikationen.ub.uni-frankfurt.de search "Ickstadt" | web | snippet; repository result page (first 10 of 35 hits) | no dissertation by Ickstadt found (only articles, e.g. Semidefinite games 2024); Balthasar 2009 LSE PhD (cited in S1) not read |
| 22 | 4 | WebSearch "maximum number of Nash equilibria nondegenerate 4 x 6 bimatrix game" (extended) | web | snippet | S1, S2, surveys; no 4×6 value |
| 23 | 4/9 | WebSearch "29 Nash equilibria" OR "29 equilibria" bimatrix game 4 6 | web | snippet | nothing relevant |
| 24 | 4 | WebSearch "Equilibrium Numbers in Non-Square Bimatrix Games" | web | snippet | S2, older papers; no follow-up to S1 |
| 25 | 4 | WebSearch Quint-Shubik 4 × n bound | web | snippet | no exact 4×6 value |
| 26 | 12 (OEIS) | OEIS JSON search: "Nash equilibria", "bimatrix", '"Nash equilibria" maximal'; value strings 15,17,29 / 15,29,47 / 16,30,48 / 3,7,15,31,75 | oeis.org | metadata | no sequence on bimatrix equilibrium numbers |
| 27 | 11 | google-deepmind/formal-conjectures (possible listing of Conj. 16) | GitHub code search | blocked (session GitHub scope; HTTP 403) | not checked: owner task |
| 28 | 8 (negative) | S1 p.20 / p.29 ("near-impossible to prove", "by far too numerous to collect any computational evidence"); S2 p.14 feasibility caveat | S1, S2 PDFs | full_text | these concern all d×n / dual-neighborly families, not the finite 4×6 case; no negative result on 4×6 |
| 29 | 9 (own terms) | discovery terms: "stable-set bound" + "10 facets" / "simplicial 4-polytopes with 10 vertices" + Nash / "162,004" + equilibria | arXiv API + rows 9, 14, 22 | metadata/snippet | no hit connecting the 162,004 list with equilibria |

Earlier-run searches (red_team/RED_TEAM_2026-10-04.md §D; literature/sources.md S7-S8) agree.

## Step 11: "assume it is already known"
Most likely places: (i) S1 itself — read in full twice (discovery, this run): absent; (ii) the authors' data pages
and Zenodo — no 10-facet 4-polytope data; (iii) a dissertation of C. Ickstadt (Frankfurt) — not found in the
repository search or web; if it exists (or appears), it is the single most likely place; (iv) Firsching's data
documentation — counts only; (v) AI-contribution venues (Formal Conjectures repo) — not checked (blocked).
Not read in full: Balthasar 2009 PhD (LSE, geometry of bimatrix equilibria; predates the stable-set bound, so it
cannot contain this proof, but could contain a 4×6 statement — low prior), Quint-Shubik 1997 full text, Keiding 1997
full text, McLennan-Park 1999 full text (all paywalled; all predate S1 and S1's related-work section states the
state of the art as 4×4 / 5×5 / its own new results).

## Step 12: comparison under equivalences
- Transposition: a 6×4 statement would be the same result; searched both orientations ("4 × 6", "6 × 4", "4 by 6").
- The value 29 Nash = 30 equilibria (counting convention) — both searched.
- The extremal game: its polytope types are C4(10)^Δ and C6(10)^Δ with swap labelling — the published S1 construction
  (Thm 8, (16)); so the lower-bound object is known, only maximality is new.
- F04 objects (types i190611, i202437 in Firsching's numbering) not found in any source (not searched by invariants
  beyond this).

## Conclusion
No source dated before 2026-10-04 states the maximum number of Nash equilibria of nondegenerate 4 × 6 games, an
upper bound below 33 for them, or the stable-set bound over the 162,004 simple 4-polytopes with 10 facets. S1
(13 days old, only v1) is the strongest current work and leaves 4 × n for n ≥ 6 unresolved outside dual-cyclic pairs.
Kill criterion K1 not triggered; K3 not triggered as of 2026-10-04.

**Novelty class (§10): new result** (the upper bound and hence the exact value M(4,6) = 29; lower bound published in
S1). Status: **apparently new; specialist bibliographic confirmation required.** Methodologically it is S1's Thm 9
method applied one size up, so a referee may judge it incremental.

Open owner tasks (≤ 10 min each): (1) check the Formal Conjectures repository / any problem list for Conj. 16;
(2) ask a librarian / MathSciNet for an Ickstadt dissertation (Frankfurt 2025-2026) and scan it for "4 × 6";
(3) re-run the arXiv API queries (rows 8-15) on the day of any public action, because priority risk is high.
