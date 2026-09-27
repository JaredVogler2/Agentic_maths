# P05 prior-art search, 2026-09-26 (fresh, for the expert-review freeze)

Scope: the headline theorem (every n ≥ 17 has an IRDCS with all moduli ≥ 3) and the N3/M3 closure constructions.
Method: a web-enabled agent searched by mathematical substance, not only by the term "IRDCS", including the equivalent
formulation "partition of [1, n] into maximal arithmetic progressions with distinct common differences" (a class meets
[1, n] at least twice exactly when its trace is a maximal AP of length ≥ 2 with difference m). This file records what
was read in full, what was seen only as an abstract or snippet, and what could not be accessed. It supplements
`research/PRIOR_ART_AUDIT_2026-09-25.md` [PA3]; it does not replace it.

**Result: no source found proves the headline theorem or any all-n statement about the minimum modulus. MathOverflow
Q2 is still open. Label: apparently new; specialist bibliographic confirmation required.**

## 1. MathOverflow Q2: wording and status (read in full, 2026-09-26)

* Source: G. Myerson's answer 499017 to question 462981 ("Open problems which might benefit from computational
  experiments"), https://mathoverflow.net/a/499017. The question page and `/posts/499017/revisions` were downloaded
  directly (WebFetch is blocked for mathoverflow.net).
* History: revision 1 posted by Gerry Myerson on 2025-08-11 05:36 UTC (community wiki). Revision 2 on 2026-08-09 23:41
  by Josiah Wilson, approved by Myerson (the Q3 update). Revisions 3–4 on 2026-08-16 and 2026-08-17 (Q4/heft). The only
  comment is Myerson's of 2026-08-09 23:43: "The update 9 August 2026 is not my work. I checked it and approved it."
* Definition (verbatim): "I'll define an cover of length $n$ to be a finite collection of congruences
  $x\equiv a_i\bmod{m_i}$, $1\le i\le r$, with $m_1<m_2<\dotsb<m_r$, such that every integer from $1$ to $n$,
  inclusive, satisfies exactly one of the congruences, and each of the congruences is satisfied by at least two of the
  integers, $1,2,\dotsc,n$."
* **Q2 (verbatim): "Second question: Is it true that, for every $n\ge17$, there is a cover of length $n$ with
  $m_1\ge3$?"** The text is identical in all four revisions. No update, comment or other answer addresses it; none of
  the other five answers to 462981 concerns covers, and no linked question does.
* Definition match: distinct moduli, an exact partition of [1, n], at least two hits per class — the same as
  `research/P05_FINITE_LEMMA_SPEC.md`. The MO text does not state m_i ≥ 2 explicitly (modulus 1 would give the trivial
  one-class cover); MPS and the Western Number Theory problem write 1 < m_1 < … < m_t, and Emanuel's thesis says
  "the modulus 1 is disallowed". For Q2 this is irrelevant, since m_1 ≥ 3 is required.
* Site searches of MathOverflow and Math StackExchange ("Myerson Poon Simpson", "IRDCS", "restricted disjoint
  covering", "heft cover", "compact notation", covering-system posts of user 3684) found no other IRDCS post.

## 2. Myerson–Poon–Simpson

* **[MPS09]** Discrete Math. 309 (2009) 4428–4434, doi:10.1016/j.disc.2009.02.002, MR2519179, Zbl 1209.11032.
  Read in full: the author manuscript in Curtin's repository,
  https://curate.curtin.edu.au/articles/Incongruent_restricted_disjoint_covering_systems/31494919 (11 pp.; same
  content as the preprint read by [PA3]). **The published journal version could not be read** (ScienceDirect and ACM
  DL returned captcha/403).
  * Definition: "a set of congruence classes such that each integer in the interval [1,n] belongs to exactly one class,
    and each class contains at least two members of the interval … incongruent if the moduli are distinct."
  * Doubling: "A′ = {S(2mᵢ, 2aᵢ)} ∪ {S(2,1)} is an IRDCS on [1, 2n+1]", contractible to 2n and 2n − 1.
    Theorem 2.1: "There exist IRDCS of all lengths greater than 16" (lengths 17..32 by computer, then doubling; every
    doubled system contains modulus 2). Counts: 2 at length 11, none at 12–16.
  * Also: no palindromic IRDCS; t ≤ (n − 1)/2 with equality iff n = 11; heft bounds; a length-47 IRDCS with least
    modulus 10.
  * §3 "good IRDCS": a tripling on three lanes mod 3 (S(3,0), a 3-lift of a good IRDCS minus one class, moduli 3·2^i
    and two fix-up classes). From a good IRDCS on [1, 27] it gives a sparse infinite family at lengths 27·3^k, which
    for k ≥ 1 have least modulus 3 (inference from the moduli).
  * Open Problem (3): two length-43 IRDCS with disjoint modulus sets combined as
    {S(3mᵢ, 3aᵢ+1)} ∪ {S(3nᵢ, 3bᵢ+2)} ∪ {S(3,0)} give an IRDCS on [1, 129] with every modulus divisible by 3; the general
    divisibility question follows. No all-n minimum-modulus question or result appears in the manuscript.
  * **Caveat:** the published version evidently differs from the manuscript (Emanuel's thesis attributes to it a
    "Conjecture 5.1" on length 4M − 3 with minimum modulus M, which is not in the manuscript). A proof of the headline
    theorem cannot be in it, since co-author Myerson posed Q2 as open in 2025; whether it poses Q2 is unverified.
* **[MPS07]** IWOCA 2007, pp. 137–142, https://www.mimuw.edu.pl/~rytter/MYPAPERS/IWOCA2007.pdf (MR2798885). Read in
  full: algorithms and the same open problems.
* **[WCNT06] (new source)** Western Number Theory Problems, December 2006, problem 006:13 (Myerson and Simpson),
  https://westcoastnumbertheory.org/wp-content/uploads/2017/09/wcnt-problems-2006.pdf. Read: it asks "(ii) Is there
  an IRDCS for [1,n] for all n ≥ 17?" (answered yes by doubling in [MPS09]) and "(iii)" whether m_1 can be arbitrarily
  large. All WCNT problem sets 2006–2024 on that site were scanned; 006:13 is the only IRDCS problem.

## 3. Emanuel and other sources

* **[Ema11]** P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011,
  https://figshare.mq.edu.au/articles/thesis/Covering_systems/19441907. Read: Chapters 1, 2, 4, the Chapter 5 text,
  the Chapter 6 theorem and open questions, Appendix A; full-text search of the rest.
  * Minimum-modulus results only at particular lengths: the least length with minimum modulus M is 11, 17, 18, 22, …
    for M = 3, 4, 5, 6, … (tabulated up to M = 15); the 4M − 3 conjecture is established for M < 20; hand
    constructions up to M = 40 and M = 50 (lengths 189–194 and 241–248). No all-n statement with m_1 ≥ 3.
  * §2.4.0.1 (p. 30): the mod-3 lift; the smallest disjoint-moduli equal-length pair has length 33, giving an
    all-divisible-by-3 IRDCS of length 99.
  * **§2.4.0.2 (p. 32): open question** "whether there exists some N such [that] for all n ≥ N there exists a length n
    IRDCS using this 963 construction" (moduli 9, 6, 3 at consecutive positions). The fixed-rule construction answers
    it with N ≤ 327 (paper Remark 9.7: the moduli 9, 6, 3 sit at positions x, x + 1, x + 2 with x ∈ {1, 7, 13}).
  * §2.4.0.3: even non-doubling IRDCS decompose into two lanes. Lemma 7.4: for n = 11 and every n ≥ 17 there is an
    IRDCS not using the modulus n − 1 (via doubling).
* **[Ema12]** Emanuel, *Odd incongruent restricted disjoint covering systems*, Integers 12A (2012) A8 (MR3011559),
  https://math.colgate.edu/~integers/a8self/a8self.pdf. Read (text extraction garbled but decodable): odd IRDCS for
  lengths 83–101, all found with m_1 = 9. Nothing for all n.
* **OEIS A123298** (counts to n = 40). No OEIS sequence for IRDCS by minimum modulus exists.
* **GitHub `Aperturesurvivor/irdcs-divisible-by-4`** (Q3; four-lane lift mod 4 at the single length 344) and
  **`Aperturesurvivor/irdcs-three-hits`** (Q1; no three-hit IRDCS up to its stated bound, with a Zenodo record
  10.5281/zenodo.22946024, of which only the summary was read). Neither concerns Q2.
* Neighbouring work, abstracts or relevant text only; none implies the headline:
  * Alon, Dębski, Grytczuk, Przybyło, arXiv 2603.02786 (packing APs with distinct differences; mentions Johnson's
    "perfect rhythmic tilings", OEIS A261516/A261517 — partitions of [nk] into k APs of n terms with distinct gaps, not
    required to be maximal, so a different problem);
  * Hou, Liu, Zhao, arXiv 2609.07487;
  * Dalton, Jones, arXiv 2506.11359 (moduli restricted to [n, 10n]; covers of ℤ);
  * Chen, Wang, Zhang, "Partitions of Z_n into arithmetic progressions", EJC 2009 (title only).
* Equivalent AP formulation: web, arXiv, zbMATH and MathOverflow searches found no partition result for [1, n] into
  maximal APs with distinct differences ≥ 3.

## 4. Citation indexes

* Semantic Scholar: [MPS09] cited by 1 ([Ema12]); [Ema12] cited by 0.
* zbMATH Open: [MPS09] (Zbl 1209.11032) cited by 1 ([Ema12]).
* OpenAlex: cited_by_count = 2 for [MPS09], but the citing list could not be retrieved (rate limit). **One citing work
  is unidentified — a residual gap.**
* Crossref: 0. arXiv full-text searches for "restricted disjoint covering" / "incongruent restricted": no results.

## 5. Not accessible

MathSciNet (login wall; only free MR Lookup data), the published ScienceDirect/ACM versions of [MPS09], Google Scholar,
the OpenAlex citing list, CORE API, Zenodo API, scholar.archive.org and the Wayback Machine (HTTP 429), the
StackExchange API.

## 6. Collision assessment

No collision found. The nearest results, none of which implies the headline:

* [MPS09] Theorem 2.1 (every n ≥ 17, but via doubling with modulus 2);
* the [MPS09] good-IRDCS family (least modulus 3 only at lengths 27·3^k);
* the [MPS07, MPS09, Ema11] one-step mod-3 lift (single lengths 129 and 99);
* odd IRDCS at lengths 83–101 and scattered minimum-modulus examples ([Ema11, Ema12]).

What must be credited as prior art: the doubling step (so closing N3 under doubling is MPS doubling), the three-lane
mod-3 step (MPS Open Problem (3) and §3), and lane lifting. Not found anywhere: the use of N3 versus M3 to force
disjoint modulus sets by 3-adic valuation at every step, the unequal lane lengths, and the resulting all-n statements
(P for every n ≥ 17; M3 for every n ≥ 109; N3 for every a ≥ 41; the 9, 6, 3 run for every n ≥ 327).

Recommended wording (adopted in the paper and packet): *To our knowledge this answers affirmatively the second question
in G. Myerson's MathOverflow answer 499017 (posted 2025-08-11; unresolved as of 2026-09-26). We found no prior proof in
the MPS 2009 accepted manuscript, the IWOCA 2007 paper, WCNT 2006 problem 006:13, Emanuel's 2011 thesis or 2012 paper,
OEIS, arXiv, zbMATH or Semantic Scholar. The published MPS version and MathSciNet were not accessible, and one citing
work of MPS listed by OpenAlex could not be identified.* Nothing stronger should be claimed.

## Epistemic boundary

This search was done by an AI agent; absence of evidence is not evidence of absence. Specialist bibliographic review
(MathSciNet, zbMATH reviews, the published MPS text, theses and folklore) remains a human gate.

## Addendum (pre-freeze red-team, 2026-09-26/27)

A fresh independent search (`research/P05_PREFREEZE_REDTEAM_2026-09-26.md`, lens 6) found no collision.
MathOverflow answer 499017 still has four revisions (2025-08-11, 2026-08-09, 2026-08-16, 2026-08-17), none about Q2.
Contemporaneous work on the sibling questions, to cite as context (neither concerns Q2):
* Manannikov, "Certified Computational Exclusion of Three-Hit IRDCS at Length 108", Zenodo, 2026-09-25,
  https://doi.org/10.5281/zenodo.22946024 (Q1; preprint text now read, not only the summary).
* Wilson, "An IRDCS with every modulus divisible by 4", Zenodo, 2026-07-21,
  https://doi.org/10.5281/zenodo.21865132 (Q3).
One OpenAlex citing work of MPS 2009 remains unidentified (API limit); Semantic Scholar and Crossref list only
Emanuel 2012.
