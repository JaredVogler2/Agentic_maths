# PS-L075 novelty re-audit (ladder level 8) for F01/F04: cases 78 and 123

Run claude/jolly-faraday-8pbn9a, role: novelty auditor. Date: 2026-10-03; every access below is 2026-10-03.
This was run by one AI agent. It is the same model family as the agents that made and red-teamed the discovery, so the evidence is correlated. No human has reviewed it.
Downloads are in the session scratchpad and are not committed. The sha256 prefixes are given in §4.

**Discovery audited.** In cases 78 and 123 (FHS21 numbering, `cases.csv` commit 9c0e7249), binary packings by discs 1 and s are strictly denser than every triangulated packing by {1, r, s}:
* the packings come from Fernique's b2 flows (r9<->r2 for case 78, r2<->1 for case 123);
* competitor densities: 0.91158783 (case 78) and 0.91135785 (case 123);
* triangulated bounds: 0.91020792 and 0.90945486.

So these two cases are counterexamples to Connelly's conjecture (S1, Conjecture 3). Both cases are open in Pchelina's thesis, §5.1.

## Verdict: `BLOCKED` (one primary source not readable at full-text level); no prior-art collision found

**What the readable evidence shows.** Every source that could be read at full-text level is consistent with novelty:
* none lists 78 or 123 as a counterexample;
* none builds a counterexample from b2;
* the authors' latest material (Feb 2026) still says "45 counter examples".

**Why the verdict is still BLOCKED.** The step that was named explicitly, reading the Computational Geometry 115 (2023) 102032 journal version, could only be done at metadata, abstract-snippet and secondary-citation level:
* ScienceDirect returned 403 (Cloudflare);
* the Elsevier API needs a key;
* SSRN preprint 4372746 returned 403;
* there is no HAL deposit;
* arXiv:2211.02905 has only v1.

**Residual risk is low.** The journal version came out in June 2023. It is superseded in time by two sources by its own authors, both read at full-text level:
* the thesis (defended 26 Oct 2023). Its footnote 6 says the Ch. 3 results are the ones whose "journal version appeared in Computational Geometry" [FP23a]. It lists 45 counterexamples without 78 or 123, and lists 78 and 123 as open;
* the 2026 survey S4. It cites [FP23] = CG 115 for "at least 45 counterexamples".

For a collision, the journal version would have had to call 78 or 123 counterexamples that its own authors later reclassified as open. We consider that very unlikely, but it has not been verified.

The verdict becomes `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` once owner task O1 confirms the journal list. O2 is optional.

## 1. Claim-by-claim novelty matrix

| # | claim component | closest prior source (inspection level) | what that source says | collision? |
|---|---|---|---|---|
| C1 | case 78 is a counterexample to Connelly's conjecture | thesis Thm 3.2 + §5.1.1 (full text, HAL tel-04550154, re-read today) | Thm 3.2 list of 45 does not contain 78; §5.1.1 lists 78 among the 18 open "2 coronas" cases | no |
| C1' | same, in earlier versions | arXiv:2211.02905v1 (full text, only version); SoCG 2023 (full text, previous run) | 40-case list (19, 20, 25, ..., 164) does not contain 78; v1 lists 22 multi-corona cases as open | no |
| C1'' | same, journal version | CG 115 (2023) 102032: **metadata + abstract via search snippet only** | snippet of the abstract: "16 ... 15 ... 40 pairs non-triangulated strictly denser" (same numbers as v1); S7 (Fernique 2025, full text) cites [FP23]=CG115 for "40 such cases ... 75 open" | not excluded at full-text level (O1); every indirect signal says no |
| C2 | case 123 is a counterexample | same sources as C1 | not in the 45 list (thesis) or in the 40 list (v1); thesis §5.1 lists 123 among the open cases (line "113, 121, 122, 123, 124, ...") | no (journal: as C1'') |
| C3 | the competitor is a b2-flow binary packing (discs 1 and s, r9<->r2 / r2<->1 flows of Fer22) | thesis App. 3.B (full text) | counterexamples "derived from" b1, b3-b9, A, B, and **none from b2**; S4/talks show b1-b9 only as pictures | no |
| C3' | b2 flows as such | Fernique 2022 Exp. Math. (S5, full text, previous run) | the flows are published (prior art for the tool, credited in F01/F04); not applied to ternary cases | tool is prior art, application is not |
| C4 | rigorous upper bound on all triangulated packings for 78/123 (two-corona lemma + bundle counting; B78 = 0.910207922, B123 = δ_T) | thesis §5.1.1 (full text) | 78 is listed as a case where the authors' potential method fails because of a second corona; no bound is given | no |
| C5 | exact algebraic densities (degrees 16/88) and certificates | no source | the numbers 0.91158/0.91136/0.91021 and the radii 0.7295935/0.545069/0.7330462/0.5454801 give no web hit outside the known binary-packing papers (b2 density 0.9116 only) | no |
| C6 | diagnosis that the authors' b2 deformation formula is wrong (0.5999 instead of 0.9116) | D1 repository (full code, previous run); `git ls-remote` today: HEAD still 9c0e7249 | no newer commit, no fork, no issue; GitHub code search finds `almost_compact_density_r_smaller` only in that repository | no |

## 2. Steps of §12 (2-12) for this discovery

| step | done? | searched or read (inspection level) | result |
|---|---|---|---|
| (a) journal version CG 115 102032 | **partial** | arXiv API: 2211.02905 has v1 only (v2-v4 return 404). HAL API: only hal-04285483 (SoCG, metadata, no file). ScienceDirect article/abs/pdfft: 403. Elsevier API: needs key. SSRN 4372746 (Elsevier preprint deposit): 403. Unpaywall (placeholder e-mail): "bronze", url = doi only, no PDF. OpenAlex: no repository full text. Web-search snippet of the abstract (snippet level) | full text **not read**: owner task O1 |
| (a') indirect checks of the journal content | yes | thesis (full text, HAL copy, ModDate 2023-12-07), footnote 6 and Thm 3.2 / App. 3.B / §5.1; S4 bibliography [FP23] = CG 115; S7 sentence citing [FP23] | the journal results are a subset of the thesis results; the thesis excludes 78/123 |
| (b) S4 survey re-read | yes, §3.3 at full text (PDF of 10 Feb 2026) | "The bad news is that the conjecture is false: there are at least 45 counterexamples." Worked example: case 73 (from b7). Fig. 32: cases 1-15, 19. No table of counterexamples, no mention of 78, 123 or b2 | no collision |
| (c) forward citations | yes, with one gap | OpenCitations v2 (CG 115 DOI): 3 citers, listed below. Semantic Scholar: citers of arXiv 2211.02905, 2107.14079, 1810.02231 and 1808.10677 (FHS21 EN/FR), 2104.12458, 2305.12919, 1912.02297, 2505.14110. Semantic Scholar does not index the CG DOI and lists 0 citers for SoCG. OpenAlex quota exhausted (HTTP 429, retry-after about 3.8 h) before the citer lists ran; earlier run: SoCG has 1 OpenAlex citation. Crossref is-referenced-by-count for CG 115 = 4 | the 4th Crossref citer is not identified; the obvious candidates (S4, thesis) are already read. Optional owner/agent task O2 |
| (d) discovery terminology | yes | web search (standard and extended): "Connelly conjecture ternary triangulated disc packing counterexample new cases 2025 2026", "b2 flow binary packing denser than ternary", "saturated triangulated packing counterexample ...", the exact densities 0.91158/0.911587/0.91136/0.911357, and the radii of 78/123 | only S1, S2, S5, S7, S8, the thesis, the binary-packing papers (b2 density 0.9116) and Pchelina's slides; no hit for the new numbers |
| (e) repositories | yes | `git ls-remote` tooticki/ternary_triangulated_disc_packings: HEAD 9c0e7249 (unchanged). GitHub MCP: user tooticki has 10 repos, newest 2SpherePackingsTetrahedra (2024-07, 3D); no Fernique account found; code search "0.5451510" + packing gives maxcalincu/diskpack (2026-01; enumerates radii for 4-size compact packings, no density or Connelly content, README read). GitLab search "packings": nothing relevant | no updated cases list, no b2 fix |
| (f) arXiv 2024-2026 listings | yes | arXiv API, by date: "disc/disk packing" + triangulated; "disc packings" + density; Connelly + packing + conjecture; flip and flow; au:Pchelina; au:Fernique_T; "three sizes" + disc/disk; "compact packings"; "binary disc packing"; "unequal disks" + density | 2025-2026 hits are all off-topic (random close packing, granular solids, Leech lattice, complete positivity thesis); au:Pchelina gives only 2505.14110 (3D) |
| author pages and recent talks | yes | Fernique publications page (only new item: arXiv:2606.28415 "Telstar Balls Gone Wild", footballs, abstract read). Pchelina homepage, publications and talks pages. Slides read in full text and grepped: SIESTE 16 Oct 2024 (2 copies), popular talk 27 Nov 2024, ENS Lyon course cr10 (Dec 2025, 173 pp.), JCB 2026 (2 Feb 2026, 100 pp.) | every one says "45 counter examples"; the cr10 course derives r2 ≈ 0.5451510421 only as a binary triangulated radius (homework), with no ternary counterexample content |

## 3. Forward citations of the CG 2023 journal version (OpenCitations, 2026-10-03)

| citing work | inspection | relevance |
|---|---|---|
| R. Connelly, Z. Zhang, "Rigidity of Circle Packings with Flexible Radii", Discrete Comput. Geom. (19 Sep 2025), doi:10.1007/s00454-025-00776-9; arXiv:2206.07165v5 (31 Aug 2025) | full text of arXiv v5, grepped and context read | cites [21] = CG 115 only for the q ≈ 0.651 ratio record of a 3-size triangulated packing. It does not discuss density counterexamples. Connelly, who posed the conjecture, publishes nothing on new ternary counterexamples here |
| T. Fernique, "Packing unequal disks in the Euclidean plane", Comput. Geom. 124 (2025) 102134 (arXiv:2305.12919v2) | full text, relevant section | "one of the 40 such cases listed in [FP23] ... 75 open cases". The worked example is case 110 (r ≈ 0.779, s ≈ 0.497) from b1 (r1 ≈ 0.6375), already counted among the 45 |
| "A configuration space evolutionary algorithm with local minimizer for weighted circles packing problem", Expert Syst. Appl. (2023), doi:10.1016/j.eswa.2023.121768 | title (metadata) | packing in a container (heuristics), not relevant |

## 4. Sources newly read in this audit (all accessed 2026-10-03)

| id | source | inspection | sha256 prefix |
|---|---|---|---|
| S3h | Pchelina thesis, HAL tel-04550154 (same text as S3) | full text of Ch. 1 footnote 6, Thm 3.2, §3.6, App. 3.B headings, §5.1 | faf9158863ecedf8 |
| S4 | Pchelina 2026, PIMR 4, 18-55 (re-read) | full text §3.3, bibliography | 2dedea0ccc9c48a4 |
| S2v1 | arXiv:2211.02905v1 (re-read; versions v2-v4 do not exist) | full text, counterexample section | 7c3cfcf389a961d1 |
| S7 | arXiv:2305.12919v2 (re-read) | full text of the density section | 0cc466d497195b96 |
| S11 | Connelly-Zhang, arXiv:2206.07165v5 / DCG 2025 | full text, grepped | 58b5ddb70f7f6ee3 |
| T1 | Pchelina, SIESTE slides (16 Oct 2024) | full text (pdftotext) | 3ff9f4ab5a1f95da |
| T2 | Pchelina, JCB 2026 slides (2 Feb 2026), jcb.labri.fr | full text (pdftotext) | d6e559e5bd3028f6 |
| T3 | Pchelina, course cr10 "Packings on the plane" (Dec 2025) | full text, grepped | d144df5a7e9dd242 |
| T4 | Pchelina, popular talk (27 Nov 2024) | full text, grepped | - |
| S2J | CG 115 (2023) 102032 | metadata (Crossref, OpenAlex, Unpaywall) + abstract at search-snippet level | not obtained |
| S12 | arXiv:2606.28415 (Fernique 2026) | abstract | - |

## 5. Owner tasks (each ≤ 10 min)

* **O1 (needed to lift BLOCKED, about 5 min).**
  1. Open https://doi.org/10.1016/j.comgeo.2023.102032 with institutional access, or ask the authors for the accepted manuscript.
  2. Search the PDF for "78", "123", "b2" and "counter".
  3. Write in `HUMAN_INPUT.md`:
     * how many counterexamples it lists;
     * whether 78 or 123 is among them;
     * whether any counterexample is derived from b2.

  If 78 and 123 are absent, the verdict becomes `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`. If either is present, it is `PRIOR_ART_COLLISION` (F01 falls under kill criterion 2).
* **O2 (optional, about 5 min; a later agent run can also do it once the OpenAlex quota resets).** Identify the 4th Crossref citer of CG 115: Google Scholar or ScienceDirect "Cited by". Check that it is S4, the thesis, or another work already read.

## 6. Caveats

* Search engines and APIs may lag. A preprint posted in the last few days, or a paper behind a paywall that does not cite these four works, would be missed.
* The authors may know about b2 privately. The thesis says "there might be other deformations ... even more counterexamples (notably, among the cases discussed in Sections 5.1.2)". The thesis invites this extension; it does not anticipate the result.
* This audit is the work of one agent from the same model family as the discovery agents, so it is correlated evidence.
