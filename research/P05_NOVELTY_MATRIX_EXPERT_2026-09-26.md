# P05 novelty matrix — expert-review version (2026-09-26)

| Component | Status before this work | Claimed delta | Confidence |
|---|---|---|---|
| IRDCS definition | Myerson–Poon–Simpson (2009) | none | established |
| existence at n=11 and all n>=17 | Myerson–Poon–Simpson (2009) | none | established |
| doubling construction using modulus 2 | Myerson–Poon–Simpson | none | established |
| residue-lane lifting | used in prior IRDCS constructions | none | established |
| isolated large minimum modulus examples | Emanuel thesis and earlier work | none | established |
| odd-modulus IRDCS | Emanuel (2012) | none | established |
| some all-moduli-divisible-by-3 examples | prior IRDCS literature | none | established |
| N3 family: no modulus divisible by 3, propagated for every length >=41 | no matching all-length statement located in searches/primary-source audit | auxiliary closure theorem | apparently new; expert check required |
| M3 family propagated for every n>=109 using 3-adic separation | isolated divisible-by-3 examples known; no matching all-length theorem located | auxiliary closure theorem | apparently new; expert check required |
| every n>=17 has IRDCS with minimum modulus >=3 | open-question target; no prior statement located | headline theorem | apparently new; expert check required |
| exact characterization of all-divisible-by-3 lengths | stronger optional computation | not needed for headline | keep secondary until separately reviewed |

## Claim discipline
“Apparently new” means only that the repository's primary-source and web searches did not locate the statement. It does not establish priority. Specialist review of MathSciNet/zbMATH, theses, proceedings, and folklore is still required.

## Closest-source delta
Myerson–Poon–Simpson establish the underlying IRDCS framework and general existence but their standard propagation uses modulus 2, so it does not itself answer the minimum-modulus>=3 question. Emanuel studies large minimum modulus and odd systems, but those are existence/examples or different restrictions rather than an all-n>=17 construction. The proposed proof's specific delta is the coupled N3/M3 closure scheme plus finite bases that removes modulus 2 from the final family at every required length.
