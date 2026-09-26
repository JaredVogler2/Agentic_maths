# P05 novelty matrix — expert-review version (2026-09-26)

Sources: `research/PRIOR_ART_AUDIT_2026-09-25.md` [PA3] (primary sources read in full) and the fresh search
`research/P05_PRIOR_ART_SEARCH_2026-09-26.md` [PA4] (by mathematical substance, including the equivalent
"partition of [1, n] into maximal APs with distinct differences" formulation). Both are AI-agent searches.

| Component | Status before this work | Claimed delta | Confidence |
|---|---|---|---|
| IRDCS definition | Myerson–Poon–Simpson [MPS07, MPS09]; the same definition as MathOverflow answer 499017 | none | established |
| existence at n = 11 and all n ≥ 17 | [MPS09] Theorem 2.1 (computer for 17..32, then doubling); asked as WCNT 2006 problem 006:13(ii) | none | established |
| doubling {x ≡ 1 (mod 2)} ∪ 2·C (uses modulus 2) | [MPS09] §2 | none (Theorem A's step is exactly this, applied inside N3) | established |
| residue-lane lifting | [MPS07, MPS09], [Ema11]; mod 4 in the 2026 divisible-by-4 answer | none | established |
| three-lane mod-3 step: S(3,0) plus two 3-lifted covers with disjoint modulus sets | [MPS09] Open Problem (3) (length 129), [Ema11] §2.4.0.1 (length 99), [MPS09] §3 good-IRDCS tripling | none for the step itself | established |
| minimum modulus 3 at a sparse infinite set of lengths | [MPS09] §3 good-IRDCS family, lengths 27·3^k (k ≥ 1) | none | established |
| large minimum modulus at particular lengths; 4M − 3 conjecture | [MPS09], [Ema11] Ch. 5 (M < 20 established; examples to M = 50) | none | established |
| odd-modulus IRDCS | [Ema12] (lengths 83–101) | none | established |
| some all-moduli-divisible-by-3 IRDCS | n = 129 [MPS09], n = 99 [Ema11] | none | established |
| N3 family (no modulus divisible by 3) for every length a ≥ 41 | no all-length statement found [PA3, PA4] | auxiliary closure theorem (Theorem A) | apparently new; expert check required |
| M3 family for every n ≥ 109 via 3-adic separation of the three lanes, iterated with unequal lane lengths | only single lengths known; no all-length statement found | auxiliary closure theorem (Theorem B) | apparently new; expert check required |
| **every n ≥ 17 has an IRDCS with minimum modulus ≥ 3** | MathOverflow Q2 (answer 499017, posted 2025-08-11, unchanged through its last revision of 2026-08-17; still unanswered on 2026-09-26); no prior statement found | **headline theorem** | **apparently new; specialist bibliographic confirmation required** |
| every n ≥ 327 has an IRDCS with moduli 9, 6, 3 at consecutive positions | open question [Ema11] §2.4.0.2 | answered with N ≤ 327 (paper Remark 9.7) | apparently new; expert check required |
| all-divisible-by-3 for 98 ≤ n ≤ 107 and every n ≥ 109 (Theorem C) | existence at 99 and 129 known | all-n form | `PARTIAL_PRIOR_ART`; secondary, not a headline dependency |
| exact characterisation of all-divisible-by-3 lengths (n ≥ 98, n ≠ 108) | none found | optional; non-existence side rests on solvers | keep secondary; candidate only |

## Claim discipline

"Apparently new" means only that the repository's primary-source reading and web searches did not locate the statement.
It does not establish priority. Recommended sentence (used in the paper and the expert packet):

> To our knowledge this answers affirmatively the second question in G. Myerson's MathOverflow answer 499017 (posted
> 2025-08-11; unresolved as of 2026-09-26). We found no prior proof in the MPS 2009 accepted manuscript, the IWOCA 2007
> paper, WCNT 2006 problem 006:13, Emanuel's 2011 thesis or 2012 paper, OEIS, arXiv, zbMATH or Semantic Scholar.

## Known gaps (human gate)

* MathSciNet was not accessible; zbMATH and Semantic Scholar list one citing work of [MPS09] ([Ema12]).
* OpenAlex reports two citing works of [MPS09]; **one could not be identified**.
* The **published** journal version of [MPS09] was not read (only the accepted manuscript and the IWOCA paper); it
  evidently differs slightly from the manuscript (see [PA4] §2). It cannot contain a proof of the headline, since its
  co-author posed Q2 as open in 2025.
* Folklore, theses and proceedings not indexed online; specialist review of MathSciNet/zbMATH reviews is required.

## Closest-source delta

Myerson–Poon–Simpson establish the IRDCS framework and all-n existence, but their propagation uses modulus 2, so it does
not answer Q2. Their good-IRDCS tripling reaches least modulus 3 only at lengths 27·3^k, and their mod-3 lift gives
all-divisible-by-3 covers only at single lengths. Emanuel studies large least modulus and odd systems at particular
lengths. The proposed delta is the coupled N3/M3 closure — 3-adic valuation guarantees disjoint modulus sets on the
lanes at every step, so the one-step mod-3 construction iterates — together with finite bases (351 certificates), which
removes modulus 2 from every length n ≥ 17. The construction is elementary; an expert may regard it as routine or know
it as folklore, which is precisely what the human bibliographic gate must settle.
