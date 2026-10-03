# Prior-art audit by substance: Theorem M (PS-L055), 2026-10-03

Scope: whether any earlier work answers "can the smallest modulus of an IRDCS be arbitrarily large?" (MPS 2009
problem (1), second part; IWOCA 2007 problem (3); WCNT 006:13(iii)). It also checks whether any earlier work contains
the ingredients of Theorem M: an explicit unbounded family, moduli forming an interval, 2- and 3-point classes, and
ratio n/m₁ < 4. Protocol: §12 steps 1–9 and 11 of the program brief. This audit builds on
`research/P05_PRIOR_ART_SEARCH_2026-09-26.md` (P05 headline), `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md` and
`literature/2026-10-02-codex-audit.md`, and does not repeat them. Today's new work: re-reading the primary sources in
full (or at targeted depth), a citation-index re-query, Zenodo, arXiv and web searches in the discovery's own
terminology, and the MathOverflow thread through the API.

**Verdict: NO PRIOR ANSWER FOUND** (as of 2026-10-03, within the access limits listed in §4). Novelty class if it
survives expert review: *new result*. This is not a novelty claim. The citation traversal is complete only for
OpenAlex, Semantic Scholar and Crossref. Google Scholar and MathSciNet were blocked today; Google Scholar was reached
on 2026-09-27 by a red-team agent, which found 5 citers, all accounted for below.

## 1. Sources (inspection level, access date 2026-10-03 unless stated)

| id | Source | Inspection | Relevance / finding |
|---|---|---|---|
| MPS09m | Myerson, Poon, Simpson, *Incongruent restricted disjoint covering systems*, author manuscript (Curtin/figshare 31494919) of Discrete Math. 309 (2009) 4428–4434, doi:10.1016/j.disc.2009.02.002; peer-reviewed (published version) | full text | poses the question (p. 4 and §5 (1)); best example has least modulus 10 (length 47). No construction for unbounded m₁. |
| MPS09p | same, published version (ScienceDirect) | **not accessed** (HTTP 403, both HTML and /pdf) | contains Conjecture 5.1 (per Emanuel). Owner action O1. |
| MPS07 | Myerson, Poon, Simpson, *Computing IRDCS*, IWOCA 2007 pp. 137–142 (proceedings PDF from mimuw.edu.pl) | full text of the paper | problem (3) is the question; algorithms only. |
| WCNT06 | Western Number Theory Problems 2006, 006:13 (Myerson, Simpson) | full text of the problem and remarks | (iii) is the question; the remarks give a ×3 tripling family, which by the 2026-09-26 audit has least modulus 3 at lengths 27·3^k, so it is not an answer. Later WCNT sets 2007–2024: scanned 2026-09-26 (no IRDCS follow-up). |
| Ema11 | P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie 2011, doi:10.25949/19441907 | full text downloaded; abstract, Ch. 1, §2.x list, Ch. 5 (opening, Conj. 5.1, Lemma 5.1, §5.2 manual method, §5.2.1) read; rest searched | **closest prior work.** Finite examples only: least lengths for M ≤ 15, Conj. 5.1 for M < 20, hand constructions with M = 40 and M = 50 (lengths 189–194 and 241–248). §5.2.1 says the manual block method "requires some luck" and asks whether it can be improved "to guarantee finding an IRDCS with given minimum modulus". That is an explicit statement that no general construction was known in 2011. Lemma 5.1: n ≥ 2M + 6. |
| Ema12 | Emanuel, *Odd IRDCS*, Integers 12A (2012) A8, doi:10.1515/integers-2012-0038 | full text (2026-09-26 audit); today metadata (Crossref) | odd moduli, lengths 83–101, m₁ = 9. Answers the *odd* half of MPS (1), not the large-modulus half. |
| LMT12 | Lyman, Morris, Toomey, *IRDCS*, Cornell SMI REU report 2012 (author PDF, sha256 `91d13196…5682`, matches the 2026-09-27 hash) | full text 2026-09-27; today re-fetched and searched | 9-6-3 constructions (least modulus 3), Conjecture 1. Mentions the minimum modulus problem only for covering systems of ℤ. Not an answer. |
| MO499017 | Myerson, MathOverflow answer 499017 (question 462981), rev. 2025-08-11 → 2026-08-17 | full text via StackExchange API, with comments and all six answers to 462981 | does **not** contain the question or an answer (see STATEMENT_FIDELITY §3). |
| Z1 | Manannikov, *Certified computational exclusion of three-hit IRDCS at length 108*, Zenodo 10.5281/zenodo.22946024 (2026-09-25) | record description and METHOD_AND_PRIOR_ART_NOTE.md | three-hit question; its "p ≥ 18" is a case split on the least modulus inside a single length, not a large-m₁ family. Not relevant to (1). It is one of the two OpenAlex citers of MPS09. |
| Z2 | J. Wilson (with OpenAI Codex), *An IRDCS with every modulus divisible by 4*, Zenodo 10.5281/zenodo.21865132 (2026-07-21) | record description | single length 344, least modulus 4. AI-assisted competitor activity on the same problem family; not an answer to (1). |
| H15 | R. Hough, *Solution of the minimum modulus problem for covering systems*, Annals 181 (2015), arXiv 1307.0874 | abstract/snippet (search result today) | covering systems of ℤ with distinct moduli: the least modulus is **bounded**. Different object; the opposite answer holds there, which makes the interval answer a contrast rather than an analogue. |
| FFKPY07 | Filaseta, Ford, Konyagin, Pomerance, Yu, *Sieving by large integers and covering systems of congruences*, JAMS 2007, arXiv math/0507374 | snippet | covering ℤ with moduli in (N, KN]; the uncovered density is positive. Different object. |
| DJ25 | Dalton, Jones, arXiv 2506.11359 | snippet/title | distinct coverings of ℤ with moduli in [n, 10n] do not exist. Different object. |
| ADGP26 | Alon, Dębski, Grytczuk, Przybyło, *Packing arithmetic progressions*, arXiv 2603.02786 (2026-03-03) | abstract (today) plus the 2026-09-26 audit's relevant-text read | disjoint packing of shifted progressions {d, 2d, …} in a short interval; mentions perfect rhythmic tilings. The progressions need not be full residue-class traces (no maximality condition). Nearest *method-adjacent* modern work; not an answer. |
| Hash26 | Y. Hashimoto, arXiv 2603.26043 | snippet | disjoint coverings of ℤ with one repeated modulus. Different object. |
| Lang | Langford / Skolem sequences (MPS09m p. 2 draws the parallel; Simpson's earlier work on Langford sequences with defect) | UNVERIFIED_FROM_MEMORY for the defect results | pair partitions of an interval with distinct gaps form a related Skolem/Langford family. They have no full-class condition (a ≤ m, a + 2m > n), which is what makes IRDCS hard. Not an answer. A write-up should cite the Langford parallel only after reading the source (owner/agent task). |

## 2. Searches run today (all 2026-10-03)

* **Citation indexes.**
  * OpenAlex: MPS09 = W2000875227, cited_by_count = 2 (the two Zenodo DOIs of Z1, resolved 2026-09-27). The citing
    list could not be re-pulled today (free daily budget exhausted).
  * Semantic Scholar: MPS09 has 1 citer, Ema12; Ema12 has 0 citers. Keyword search: HTTP 429.
  * Crossref bibliographic query "incongruent restricted disjoint covering systems": only MPS09 and Ema12 among the
    relevant hits.
  * Google Scholar: redirected (302/sorry) today. On 2026-09-27 it listed 5 citers (MPS07, Ema11, Ema12 ×2, LMT12),
    all read.
* **arXiv** (search UI). No results for "restricted disjoint covering". "IRDCS" returns only infrared-dark-cloud
  astronomy papers (25 checked by title). Nothing relevant for: covering system + interval + distinct moduli +
  disjoint; "rhythmic tilings" (one unrelated Vuza-canon paper); Langford + covering system; exact cover + residue
  classes + interval. Log: scratch only; the queries are listed here.
* **Zenodo** "restricted disjoint covering", "IRDCS", "least modulus IRDCS", "minimum modulus cover interval",
  "Myerson cover congruence". IRDCS hits: Ema12 mirror, Z1, Z2. Nothing on large minimum modulus.
* **Web** (two engines/modes). Queries: "incongruent restricted disjoint covering" + smallest modulus arbitrarily
  large; IRDCS minimum modulus construction 2026; MPS + "arbitrarily large" + interval; the MO definition wording;
  github irdcs minimum modulus Codex; partition of {1..n} into maximal APs with distinct differences and large
  minimum difference; Langford/Skolem + covering system; Erdős covering on a finite interval with an exact cover;
  "restricted disjoint covering" OR IRDCS 2026 preprint unbounded family. The only IRDCS large-modulus content found
  is Ema11's "minimum modulus 50" abstract sentence.
* **GitHub search** is unavailable from this session (API scoped to configured repos). The 2026-09-26 audit found
  `Aperturesurvivor/irdcs-divisible-by-4` and `Aperturesurvivor/irdcs-three-hits`, which concern other questions.
  Owner action O3.

## 3. Claim-by-claim novelty matrix

| Claim (component of F01/F02) | Closest prior | Status |
|---|---|---|
| C1. MPS (1) second part has a positive answer (m₁ unbounded) | Ema11 Ch. 5 (finite examples to M = 50; §5.2.1 says no guaranteed method) | no prior answer found |
| C2. Explicit family: IRDCS of [1, 45t], moduli exactly [12t − h, 31t + h], classes of size 2 or 3 (Theorem M) | Ema11 manual block method (blocks of consecutive moduli, some 3-hit classes; ad hoc, "requires some luck") | no prior general family found; the block idea has an ad hoc precursor in Ema11 that a write-up must credit |
| C3. Gadgets: Z/W pair blocks with π(j) = 2j + 1 mod t; queens triple block ρ(j) = 2j mod t; run absorber | Langford/Skolem-type pairings; the modular "queens" permutation is classical (UNVERIFIED_FROM_MEMORY) | techniques folklore-adjacent; their combination for full-class covers was not found |
| C4. Ratio n/m₁ < 90/23 ≈ 3.913 and, with Theorem LB, the rate window [1/3.913, 1/3.871] | Ema11 Lemma 5.1 (n ≥ 2M + 6); Ema11/MPS Conj. 5.1 (4M − 3) | no prior found; it shows that 4M − 3 is not the least length for large admissible M. It does not prove or refute Conj. 5.1 as stated |
| C5. F02: lengths 61t and 65t | none | no prior found; not a separate publication unit |
| Not claimed: Conj. 5.1 (length 4M − 3 for all large M); "every M is a minimum modulus" | Ema11 | open, and not addressed by Theorem M |

## 4. Gaps (what this audit could not do)

* O1: published DM version of MPS09 (§5 wording and number; any remark or construction absent from the manuscript).
  Blocked (403). Human: open doi:10.1016/j.disc.2009.02.002 (Elsevier open archive), about 5 minutes.
* O2: Google Scholar "Cited by" for MPS09, Ema12 and Ema11, and MathSciNet/zbMATH citations of MR2519179. Blocked
  today; the last successful pass was 2026-09-27. About 10 minutes.
* O3: GitHub-wide search for "IRDCS" / "restricted disjoint covering" repositories created after 2026-09-26
  (AI-assisted competitors are active: Z1, Z2, MO updates). About 5 minutes.
* No specialist contact (not allowed). Agreement among agent audits (2026-09-23, 09-26, 09-27, 10-02 and today) is
  **correlated evidence**: all ran similar search stacks.

## 5. Competition note (§5, §9.6)

There has been AI-assisted public activity on the sister questions within the last 3 months: Z2 (Codex, July 2026),
the MO updates of 9 and 16 August 2026, and Z1 (September 2026). Nobody has been seen working on the large-modulus
question. The priority risk is moderate because these groups are active on the same problem list. This is an FYI for
the owner (an early preprint or expert contact after review is the owner's decision, §3.4).
