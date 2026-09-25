# P05 Web-Enabled Prior-Art Audit — 2026-09-23

> **Update, 2026-09-25.** The primary-source audit `research/PRIOR_ART_AUDIT_2026-09-25.md` supersedes this file on one
> point. Myerson–Poon–Simpson 2009 (Open Problem (3)), and their IWOCA 2007 paper (Open Problem (5)), already construct
> an IRDCS of length 129 with every modulus divisible by 3, and ask the question for general k; this audit did not
> report it. Emanuel's thesis, of which this audit saw only metadata, gives one of length 99. So the divisible-by-3
> statement is `PARTIAL_PRIOR_ART`. The conclusion for the P05 Main Theorem stands: no prior statement was found. The
> rest of this file is kept as written on 2026-09-23.

## Scope

This audit was performed after the repository produced `research/P05_PROOF.md`. It asks a narrow question:

> Is the draft theorem — an IRDCS with minimum modulus at least 3 for every n >= 17 — already present in the principal IRDCS literature or readily discoverable later literature?

This is a prior-art audit, not an expert peer review of the proof.

## Bottom line

**No prior result matching the draft theorem was found in the sources checked.**

The evidence now supports the label:

**INDEPENDENTLY_VERIFIED_CANDIDATE / APPARENTLY NOVEL AS OF 2026-09-23, PENDING EXPERT REVIEW**

Do **not** yet use `SOLVED` or an unconditional `NOVEL` label. The proof still needs expert mathematical review and a broader bibliographic/citation search before publication.

## 1. Original 2009 paper

Gerry Myerson, Jacky Poon and Jamie Simpson, *Incongruent restricted disjoint covering systems*, Discrete Mathematics 309 (2009), 4428–4434, DOI 10.1016/j.disc.2009.02.002.

The paper defines an IRDCS exactly as used here: distinct moduli, exact cover of [1,n], and each congruence class contains at least two interval members.

The accessible full-text copy discusses the natural least-modulus question. Its best example at the time was a length-47 IRDCS in the direction of making the least modulus large. Nothing located in the paper states the much stronger uniform theorem "minimum modulus >=3 for every n>=17."

Bibliographic source:
https://www.sciencedirect.com/science/article/pii/S0012365X09000399

Accessible indexed copy:
https://files01.core.ac.uk/download/195642612.pdf

## 2. Emanuel doctoral thesis (2011)

Paul Robert Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011. Repository copy posted 2022.

The thesis metadata/abstract says:
- IRDCS exist at length 11 and every length >=17;
- Chapter 5 studies IRDCS with large minimum modulus;
- it includes an example with minimum modulus 50;
- Chapter 6 proves existence of odd IRDCS;
- the shortest odd example has length 83.

Crucially, the thesis describes "Can the smallest modulus of some IRDCS be arbitrarily large?" as a central question. This is a different quantifier from P05. A single minimum-50 example or arbitrarily-large-minimum-modulus constructions would not by itself imply that **every length n>=17** admits minimum modulus >=3.

The table of contents also explicitly includes chapters on "IRDCS with minimum hits 3 and higher", "IRDCS with large minimal modulus", and "IRDCS with only odd moduli", making the thesis especially important prior art. No statement matching P05 was found in its indexed metadata/search results.

Primary repository:
https://doi.org/10.25949/19441907
https://figshare.mq.edu.au/articles/thesis/Covering_systems/19441907

## 3. Emanuel 2012 odd-moduli paper — full text checked

Paul Robert Emanuel, *Odd Incongruent Restricted Disjoint Covering Systems*, Integers 12A (2012), A8 / later 12(6), 1239–1245.

Full text was accessible and checked.

Key facts:
- it repeats the standard IRDCS definition;
- it proves odd IRDCS exist for lengths 83 through 101;
- exhaustive search found the shortest odd IRDCS at n=83;
- the shortest example has minimum modulus 9;
- for n>=95 the author used Knuth's Dancing Links / Algorithm X to find examples;
- its stated open questions concern odd IRDCS, minimum modulus 9 within that odd family, behavior at larger lengths, and heft.

It does **not** state the P05 theorem for all n>=17.

Full text:
https://math.colgate.edu/~integers/a8self/a8self.pdf

DOI:
https://doi.org/10.1515/integers-2012-0038

## 4. Current database/search sweep

Queries were run for combinations of:
- "incongruent restricted disjoint covering systems"
- IRDCS
- minimum modulus / least modulus
- every n / n>=17
- odd moduli
- Myerson / Poon / Simpson / Emanuel

The search surfaced the 2009 paper, Emanuel thesis, 2012 odd-moduli paper, OEIS A123298, bibliographic mirrors, older covering-system literature, and the recent divisible-by-4 construction. No later paper or public result matching "for every n>=17, an IRDCS exists with minimum modulus >=3" was found.

OEIS A123298 still describes the ordinary IRDCS counting sequence and references the Myerson–Poon–Simpson work; it does not supply P05's uniform minimum-modulus theorem:
https://oeis.org/A123298

## 5. Related 2026 construction

The 2026 public repository solving the neighboring "all moduli divisible by 4" question constructs an IRDCS on [1,344] by a lane-lifting method:
N = 4p+r+1 and p == a (mod d) lifts to N == 4a+r+1 (mod 4d).

This is structurally related to the lane lemma in `P05_PROOF.md`. It is important methodological prior art. However, it proves one existence construction at n=344 under the much stronger divisibility-by-4 property; it does not state or prove the P05 all-n theorem.

Source:
https://github.com/Aperturesurvivor/irdcs-divisible-by-4

## 6. Novelty analysis of the repository draft

The potentially novel content is **not the generic lane-lifting observation by itself**. Scaling/relabeling congruence systems into residue lanes is natural and appears in neighboring work.

The candidate contribution is the combined inductive architecture:

1. define N3 covers whose moduli avoid divisibility by 3;
2. close N3 under the 2-lane recursion using a single modulus-2 lane plus a scaled N3 lane;
3. define M3 covers whose moduli are all divisible by 3;
4. close M3 under a 3-lane recursion consisting of:
   - one modulus-3 lane,
   - one 3-scaled N3 lane (3-adic valuation exactly 1),
   - one 3-scaled M3 lane (3-adic valuation >=2);
5. use 3-adic valuation to guarantee cross-lane modulus distinctness;
6. bridge the recursions with finite verified bases:
   - N3: 41..81,
   - M3: 109..326,
   - direct P: 17..108.

That combination appears materially stronger than the located prior literature because it yields a uniform construction at **every n>=17** while excluding moduli 1 and 2 in the final family.

## 7. Important distinction from known results

Known ordinary existence:
- IRDCS exist for n=11 and every n>=17.

Known large-minimum examples:
- the Emanuel thesis includes at least one IRDCS with minimum modulus 50.

Known odd family:
- odd IRDCS exist at least for n=83..101 in Emanuel (2012), with the shortest odd example at n=83.

Candidate P05 theorem:
- **for every n>=17**, an IRDCS exists with minimum modulus >=3;
- repository draft further claims an M3 cover (all moduli divisible by 3) for every n>=109.

The final M3 statement is itself potentially a stronger/new theorem and should receive its own novelty search before publication.

## 8. What remains before a public claim

1. Expert proof review of `research/P05_PROOF.md`, especially lane normalization, induction thresholds, and 3-adic disjointness.
2. Reproduce all 351 finite certificates from a clean clone.
3. Third independent verifier (Rust or other independent implementation) if not already complete.
4. Check citation graphs for the 2009 paper, Emanuel thesis, and 2012 paper in MathSciNet/zbMATH/Google Scholar or equivalent.
5. Search specifically for later results on IRDCS minimum modulus and constructions with all moduli divisible by a fixed integer.
6. Contacting one of the subject experts/authors would be appropriate before a publication-level priority claim.
7. Run a separate novelty search for the stronger "M3 for every n>=109" corollary.

## Recommended current wording

> We have a computationally certified proof draft establishing that every n>=17 admits an IRDCS with minimum modulus at least 3. A web-enabled prior-art audit on 2026-09-23 found no matching theorem in the original 2009 IRDCS paper, Emanuel's 2011 thesis metadata, the full 2012 odd-IRDCS paper, OEIS, or the later sources returned by targeted searches. The construction therefore appears novel, but novelty and correctness remain subject to expert review and a broader bibliographic/citation search.

## Classification

- Mathematical status: `PROOF_DRAFT`
- Finite bases: `VERIFIED_FINITE_RESULT` if the repository verification reports remain reproducible
- Prior-art status: `NO_MATCH_FOUND_IN_TARGETED_WEB_AUDIT_2026-09-23`
- Novelty status: `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`
- Publication status: `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`
