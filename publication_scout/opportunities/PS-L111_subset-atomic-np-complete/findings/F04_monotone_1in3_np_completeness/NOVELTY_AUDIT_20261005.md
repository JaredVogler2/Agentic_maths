# Discovery-specific novelty re-audit — F04

**Accessed:** 2026-10-04/05
**Claim searched:** unrestricted SUBSET-ATOMIC NP-hard/NP-complete; twin/isomerization gadget forcing atom choice; singleton/subset atom-set collapse.

## Primary source
- David Doty, Shaopeng Zhu (2018), *Computational complexity of atomic chemical reaction networks*, Natural Computing 17:677–691, DOI 10.1007/s11047-018-9687-9. Full journal PDF inspected. It proves SUBSET-ATOMIC in NP, SUBSET-FIXED-ATOMIC strongly NP-complete, and states Conjecture 26 that unrestricted SUBSET-ATOMIC is NP-complete. It explicitly says the unrestricted lower bound remains open.

## Later citing/adjacent sources inspected
- Stefan Müller, Christoph Flamm, Peter F. Stadler (2022), *What makes a reaction network “chemical”?*, Journal of Cheminformatics 14:63, DOI 10.1186/s13321-022-00621-8. Open full text inspected around its use of Doty–Zhu. It cites the primitive-atomic/conservative equivalence and develops chemical realizability; no resolution of SUBSET-ATOMIC complexity was located.
- Berkeley EECS dissertation/technical report (2023), *Simplicial Reaction Networks and Dynamics on ...* (EECS-2023-265). Full PDF inspected at the section comparing primitive/subset/reachably atomic definitions. It cites Doty–Zhu for the definitions and discusses persistence/convergence, not a complexity resolution.

## Search families
Searched exact and variant phrases:
- "SUBSET-ATOMIC" NP-complete / NP-hard;
- "subset atomic" chemical reaction network complexity;
- "Conjecture 26" subset atomic;
- DOI/title plus 2019–2026;
- discovery terminology: isomerization/twin species + subset atomic; singleton atom set + subset atomic.

Search results repeatedly returned the 2017/2018 Doty–Zhu versions, later papers citing their atomicity framework, and no paper claiming the unrestricted NP-hardness result.

## Author-page check
David Doty's current publication page was checked through 2026-era listings; no follow-up paper resolving this atomicity-complexity conjecture was identified. Search results for Shaopeng Zhu likewise did not reveal a follow-up on this problem.

## Verdict
**APPARENTLY NOVEL, NOT YET EXHAUSTIVELY CERTIFIED.** No collision found in a targeted current audit. The remaining gate is a specialist citation-graph / Google-Scholar-or-equivalent forward-citation review and expert review. Do not state "first proof" publicly until that gate is complete.

## 2026-10-05 hardening addendum
A second discovery-specific pass broadened the search beyond exact phrase matching:
- exact journal DOI and title searches for citing/resolving work;
- exact SUBSET-ATOMIC + NP-hard/NP-complete and Conjecture 26 searches;
- semantic academic-index questions asking specifically for post-2018 resolution of unrestricted subset atomicity;
- inspection of David Doty's current publication list through 2026;
- targeted review of later literature that cites the atomic-CRN framework.

This pass again surfaced the 2018 source, generic/adjacent CRN complexity papers, and later uses of the atomicity framework, but no publication claiming the unrestricted lower bound.

**Internal ladder interpretation:** this satisfies the program's level-8 novelty-re-audited-for-this-discovery gate. It does not certify priority. Before public wording such as "first proof", a human specialist should still inspect citation graphs and adjacent Petri-net/chemical-realizability terminology.
