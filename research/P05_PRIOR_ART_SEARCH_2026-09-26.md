# P05 prior-art search, 2026-09-26 (fresh, for the expert-review freeze)

Scope: the headline theorem (every n ≥ 17 has an IRDCS with all moduli ≥ 3) and the N3/M3 closure constructions.
Method: a web-enabled agent searched by mathematical substance, not only by the term "IRDCS", including the equivalent
formulation "partition of [1, n] into maximal arithmetic progressions with distinct common differences" (a class meets
[1, n] at least twice exactly when its trace is a maximal AP of length ≥ 2 with difference m). This file records what
was read in full, what was seen only as an abstract or snippet, and what could not be accessed. It supplements
`research/PRIOR_ART_AUDIT_2026-09-25.md` [PA3]; it does not replace it.

**Result: no source found proves the headline theorem or any all-n statement about the minimum modulus. MathOverflow
Q2 is still open. The pre-freeze red-team (§7) found one source this search missed: Lyman–Morris–Toomey (2012), whose
unproved Conjecture 1 implies the headline for n ≥ 25. Label: apparently new; specialist bibliographic confirmation
required.**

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
    theorem is unlikely to be in it, since co-author Myerson posed Q2 as open in 2025; whether it poses Q2 is
    unverified. The agent could not open it, but Discrete Mathematics articles of that age are in Elsevier's open
    archive, so a human reviewer should be able to read it.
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
  **`Aperturesurvivor/irdcs-three-hits`** (Q1; its project page reports a preliminary exhaustive exclusion for
  n ≤ 107). Separately, **Manannikov's Zenodo deposit** 10.5281/zenodo.22946024 (concept DOI 10.5281/zenodo.22946023;
  2026-09-25) certifies the exclusion at n = 108 for Q1. None of these concerns Q2.
* **[LMT12] (added by the pre-freeze red-team, §7).** L. Lyman, T. Morris, B. Toomey, *Incongruent Restricted Disjoint
  Covering Systems*, report of the 2012 Cornell SMI REU (advisor M. Kozek), 17 September 2012, 23 pp.,
  https://www.laura-lyman.com/uploads/3/9/7/4/39745896/correctirdcspaper.pdf (SHA-256 of the PDF fetched 2026-09-27:
  `91d13196e6fb8ed5c25f861900f44b21cce468be20bf113482a1c51f010f5682`). Read in full. It cites [MPS07], [MPS09],
  [WCNT06] and [Ema11].
  * It restates Emanuel's §2.4.0.2 question as an "Open Question" and proves that no 9-6-3 IRDCS exists at length 18
    (Theorem 3). Theorem 4: any IRDCS of length ≥ 18 using 3, 6 and 9 is a 9-6-3 construction or its reversal.
  * Computation: "9-6-3 constructions of all lengths from 19-23 and 25-490"; none at 18 or 24 (Table 1).
  * **"Conjecture 1. There exist 9-6-3 constructions ∀ n ∈ N such that n ≥ 25."** Unproved.
  * A "sufficient condition" for *infinitely many* 9-6-3 lengths. Triple (MPS's three-lane step) an IRDCS containing
    modulus 2 and an IRDCS containing modulus 3 of the same length whose modulus sets are disjoint. This is stated as
    speculation, and no infinite family is produced.
  * **Relevance.** A 9-6-3 IRDCS contains modulus 3, so for n ≥ 6 it cannot contain modulus 2: S(2, a) ∩ S(3, b) is a
    class mod 6, which meets [1, n]. **So LMT Conjecture 1 implies the headline theorem for every n ≥ 25**, and their
    computations give IRDCS with minimum modulus 3 at 19–23 and 25–490.
  * This is a conjecture plus finite computation, **not a proof**, so it is not a collision.
  * The N3/M3 recursion is exactly the mechanism LMT sketch, made to work at every length. The modulus-2 class (1, 2)
    of every recursive N3 cover lifts to (2, 6), the modulus-3 class of M3(⌈n/3⌉) lifts to modulus 9, and the families
    keep the two modulus sets disjoint. It proves their conjecture in the weaker form N ≤ 327 (paper Remark 9.7).
  * Proving N = 25 exactly would need certificates for 25 ≤ n ≤ 326 that contain the moduli 3, 6 and 9. The red-team
    found such covers with Z3 for every 19 ≤ n ≤ 340 except n = 24, in scratch work that is **not** committed or
    reviewed. This is left as an optional strengthening, not a claim.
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
* OpenAlex: cited_by_count = 2 for [MPS09] (work W2000875227). The red-team resolved both. They are the concept and
  version DOIs of Manannikov's 2026-09-25 Zenodo deposit on Q1 (10.5281/zenodo.22946023 / 22946024), which is
  irrelevant to Q2. OpenAlex does not index [Ema12] as a citer.
* Google Scholar (reached by the red-team agent on 2026-09-27; not reachable in the first pass): "Cited by 5" for
  [MPS09]. They are [MPS07], [Ema11], [Ema12] (two copies) and **[LMT12]**. [LMT12] is also the only further citer of
  [Ema11] and [MPS07] listed there.
* Crossref: 0. arXiv full-text searches for "restricted disjoint covering" / "incongruent restricted": no results.

## 5. Not accessed by the agents

These were not accessed (login walls, captchas or HTTP 429 at the time):
* MathSciNet (only free MR Lookup data);
* the published ScienceDirect/ACM versions of [MPS09], which are open archive and so readable by a human;
* the CORE API, the Zenodo API, scholar.archive.org, the Wayback Machine and the StackExchange API.

Google Scholar and the OpenAlex citing list were reached in the red-team pass (§4).

## 6. Collision assessment

No collision found. The nearest results, none of which implies the headline:

* [MPS09] Theorem 2.1 (every n ≥ 17, but via doubling with modulus 2);
* the [MPS09] good-IRDCS family (least modulus 3 only at lengths 27·3^k);
* the [MPS07, MPS09, Ema11] one-step mod-3 lift (single lengths 129 and 99);
* **[LMT12] Conjecture 1** (9-6-3 IRDCS for every n ≥ 25; unproved), which implies the headline for n ≥ 25, and their
  computations for 19–23 and 25–490;
* odd IRDCS at lengths 83–101 and scattered minimum-modulus examples ([Ema11, Ema12]).

What must be credited as prior art:
* the doubling step, so closing N3 under doubling is MPS doubling;
* the three-lane mod-3 step (MPS Open Problem (3) and §3);
* lane lifting;
* lanes of unequal lengths n and n + 1 ([Ema11] §2.4.0.3);
* LMT's proposal to triple a modulus-2 cover and a modulus-3 cover with disjoint moduli ([LMT12]);
* LMT's Conjecture 1.

Not found anywhere: the use of N3 versus M3 to force disjoint modulus sets by 3-adic valuation at every step, and the
resulting all-n *theorems*. These are P for every n ≥ 17, M3 for every n ≥ 109, N3 for every a ≥ 41, and the 9, 6, 3
run for every n ≥ 327 (a weak form of LMT Conjecture 1).

Recommended wording (adopted in the paper and packet): *To our knowledge this answers affirmatively the second question
in G. Myerson's MathOverflow answer 499017 (posted 2025-08-11; unresolved as of 2026-09-26). It also proves, for
n ≥ 25, a consequence of Conjecture 1 of Lyman, Morris and Toomey (2012). We found no prior proof in the MPS 2009
accepted manuscript, the IWOCA 2007 paper, WCNT 2006 problem 006:13, Emanuel's 2011 thesis or 2012 paper, LMT 2012,
OEIS, arXiv, zbMATH, Semantic Scholar or Google Scholar's citing lists. The published MPS text and MathSciNet were not
read.* Nothing stronger should be claimed.

## Epistemic boundary

This search was done by an AI agent; absence of evidence is not evidence of absence. Specialist bibliographic review
(MathSciNet, zbMATH reviews, the published MPS text, theses and folklore) remains a human gate.

## 7. Addendum: red-team B (2026-09-27)

A six-lens adversarial red-team (red-team B, `research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md`) re-ran the bibliography. It found
[LMT12] through Google Scholar's citing list of [MPS09]. The session lead then downloaded and read it independently and
confirmed every quotation above. The red-team also identified the two OpenAlex citers (§4). No proof of the headline or
of any all-n minimum-modulus statement was found. The label stays: apparently new; specialist bibliographic
confirmation required.

## 8. Addendum: red-team A (2026-09-26/27)

A fresh independent search (red-team A, `research/P05_PREFREEZE_REDTEAM_2026-09-26.md`, lens 6) found no collision.
MathOverflow answer 499017 still has four revisions (2025-08-11, 2026-08-09, 2026-08-16, 2026-08-17), none about Q2.
Contemporaneous work on the sibling questions, to cite as context (neither concerns Q2):
* Manannikov, "Certified Computational Exclusion of Three-Hit IRDCS at Length 108", Zenodo, 2026-09-25,
  https://doi.org/10.5281/zenodo.22946024 (Q1; preprint text now read, not only the summary).
* Wilson, "An IRDCS with every modulus divisible by 4", Zenodo, 2026-07-21,
  https://doi.org/10.5281/zenodo.21865132 (Q3).
(Red-team A left one OpenAlex citing work of MPS 2009 unidentified; red-team B resolved both OpenAlex citers as the
two DOIs of the Manannikov deposit, §4.)
