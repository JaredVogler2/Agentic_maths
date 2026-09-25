# P05 prior-art notes from web search (2026-09-24)

> **Update, 2026-09-25.** `research/PRIOR_ART_AUDIT_2026-09-25.md` read the primary sources behind these snippets. It
> covered MPS 2009 (preprint), MPS's IWOCA 2007 paper, Emanuel's 2011 thesis and the MathOverflow page.
> * The snippet facts below are confirmed.
> * MPS 2009 also has an Open Problem (3) on moduli all divisible by k, with an example for k = 3 of length 129.
> * Emanuel's thesis is the Macquarie thesis of item 3.
> * The MathOverflow answer was last edited 2026-08-17, with Q2 still open.
>
> The rest of this file is kept as written on 2026-09-24.

This session's egress proxy allows the WebSearch tool but blocks direct fetches of math.colgate.edu, zenodo.org and
figshare.mq.edu.au. The facts below come from search-engine **result snippets only**. They have not been read in the
primary sources, so re-check every one before citing it.

## Facts from search snippets
1. **Myerson, Poon & Simpson, "Incongruent restricted disjoint covering systems", Discrete Math. 309 (2009) 4428–4434**,
   DOI 10.1016/j.disc.2009.02.002 (https://www.sciencedirect.com/science/article/pii/S0012365X09000399).
   - Abstract (snippet): IRDCS exist of length 11 and of all lengths >= 17.
   - Open questions (snippet): (1) can the smallest modulus of some IRDCS be arbitrarily large? (2) are there IRDCS
     with all moduli odd?
2. **P. R. Emanuel, "Odd Incongruent Restricted Disjoint Covering Systems", Integers 12(6) (2012) 1239–1245**,
   DOI 10.1515/integers-2012-0038 (https://www.degruyterbrill.com/document/doi/10.1515/integers-2012-0038/html).
   - Snippet: the shortest odd IRDCS has length 83 and is unique up to reversal.
   - Snippet: all odd IRDCS found so far have minimum modulus 9.
   - This answers MPS question (2) positively.
3. **Macquarie University thesis "Covering systems"** (https://figshare.mq.edu.au/articles/thesis/Covering_systems/19441907).
   The snippet repeats the IRDCS setting and MPS questions (1) and (2). Author and year were not visible.
4. The MathOverflow page (question 462981) could not be found through search. Its status for Q2 (= P05) still rests on
   the dated local dossiers (`research/P04_SOURCE_DOSSIER.md`, `research/P05_CONGRUENCE_COVER_MIN_MODULUS/README.md`),
   which say "still unresolved as of 2026-09-23".

## Consequences for this repository's P05 work
- None of the snippets mentions a construction giving minimum modulus >= 3 for **every** n >= 17. That is MO Q2 = P05,
  which is what `research/P05_PROOF.md` claims.
- MPS question (1), whether the smallest modulus can be arbitrarily large, is a natural next target. Emanuel's odd IRDCS
  show that minimum modulus 9 is attainable for some n.
- The lane-lifting method may bear on question (1). See `research/P05_EXTENSIONS.md` if present.
- **Still required before any public claim:** read MPS 2009, Emanuel 2012 and the Macquarie thesis in full, and check
  the current MathOverflow page and any papers citing MPS 2009 for a solution of Q2 or of MPS question (1).
