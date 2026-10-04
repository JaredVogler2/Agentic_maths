# PS-L048 dependency audit packet

## Reviewer task
Audit the single load-bearing hand-proof dependency behind F04/F06: Bui's Lemma 'full' and its use in the 17-type dominating recurrence.

## Questions
1. Is the lemma stated with exactly the hypotheses used by the certificate?
2. Does its case split exhaust all local polyomino configurations?
3. Is each local injection/counting map genuinely injective or domination-preserving?
4. Are boundary/overlap cases covered?
5. Does substituting exact initial counts preserve every hypothesis of the asymptotic recurrence argument?
6. Does the recurrence spectral/majorant argument imply the claimed growth-constant upper bound?
7. Is there any later Bui revision or independent paper already using exact initial terms in this system?

## Evidence already available
RT01 independently re-derived the N=18 recurrence argument, reproduced 306 type counts through n=18 with a differently rooted enumerator, re-certified 4.4980, and checked finite instances of the lemma through n=20. This reduces implementation risk but does not replace a proof audit.

## Required verdict
PASS / PASS_WITH_FIXES / FAIL, with the first invalid implication identified if FAIL. Only PASS/PASS_WITH_FIXES plus independent n=19,20 counts should move this result toward an unconditional publication claim.
