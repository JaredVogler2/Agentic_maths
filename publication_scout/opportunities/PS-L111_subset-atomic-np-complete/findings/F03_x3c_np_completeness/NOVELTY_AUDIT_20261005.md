# Novelty audit — 2026-10-05

## Target
Candidate theorem: unrestricted SUBSET-ATOMIC is strongly NP-complete via a direct Monotone-1-in-3-SAT reduction.

## Primary source
Doty–Zhu, *Computational complexity of atomic chemical reaction networks*, Natural Computing 17 (2018), 677–691, DOI 10.1007/s11047-018-9687-9.

The source proves:
- SUBSET-ATOMIC in NP;
- SUBSET-FIXED-ATOMIC strongly NP-complete via Monotone-1-in-3-SAT;
- unrestricted SUBSET-ATOMIC NP-completeness left as a conjecture (conference/arXiv Conjecture 5.9; journal search rendering Conjecture 7.2).

## Searches performed
Current web and academic-index searches on 2026-10-05:
- exact "Subset-Atomic" + NP-complete;
- "subset atomicity" + chemical reaction networks + complexity;
- exact conjecture-number searches;
- exact journal DOI 10.1007/s11047-018-9687-9 with subset/citation terms;
- semantic academic search asking for later papers resolving the unrestricted conjecture.

Results consistently returned the Doty–Zhu paper, generic CRN-complexity papers, or papers merely citing atomic CRNs. No later paper found in this bounded audit states or proves unrestricted SUBSET-ATOMIC NP-completeness.

## Interpretation
**NO COLLISION FOUND in bounded audit.** This is not an exhaustive bibliographic certificate. The journal item appears lightly cited, which lowers but does not eliminate collision risk. Before public submission, a specialist should inspect Google Scholar/Semantic Scholar/OpenAlex forward citations and CRN/Petri-net literature manually.

## Distinction from source construction
Doty–Zhu's fixed-atom reduction fails for unrestricted recognition because alternate atom sets can witness their constructed CRN. F03 instead introduces one equality/isomerization twin pair per Boolean variable. That equality makes each twin impossible as an atom under *any* atom set, leaving only the distinguished species A. This forcing mechanism is the novelty-bearing step.
