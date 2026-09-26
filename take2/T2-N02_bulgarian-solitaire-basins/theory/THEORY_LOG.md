# T2-N02 theory log: growth law |O_{P^k}| = c_P^{k-1} |O_P| (Pham Conj. 3.1.4 / arXiv Conj. 6.2)

Owner: theorist agent (take2, 2026-09-26). Time-boxed. Written incrementally (latest entries at the end of each section).
Labels follow Prompt2 §12/§13. Nothing here is a finished theorem unless explicitly marked PROOF_DRAFT with all steps.
Conventions as in `../README.md` and `../../SCOUTING/verify_T2-N02.md` §2.1 (eps_1 on the largest part, B = 1, W = 0,
n = C(m,2) + r, O_N includes the cycle).

## 0. Sources read (accessed 2026-09-26)

- [T] N. Pham, *Combinatorics of Bulgarian Solitaire*, senior thesis, UMN,
  https://www-users.cse.umn.edu/~reiner/HonorsTheses/NhungPham_thesis.pdf (PDF fetched 2026-09-26, text by mutool).
  The arXiv paper cites it as "Bachelor thesis, University of Minnesota - Twin Cities, 2022" (ref. [5] there), which
  dates the thesis to 2022.
- [A] N. Pham, *Limiting behavior in growth of Bulgarian solitaire orbits*, arXiv:2208.14496v1 (2022-08-30),
  https://arxiv.org/abs/2208.14496 (PDF fetched 2026-09-26, 14 pages, read in full).

### 0.1 LITERATURE CORRECTION (important for the novelty record of F1)
`../../SCOUTING/verify_T2-N02.md` §1 says arXiv:2208.14496 contains "no orbit-size conjecture, no c_P constants"
(summariser-level check). **This is wrong.** A full read of the arXiv PDF shows, in §6 ("Further discussion and
conjectures on the finite BS systems"), Theorem 6.1 (the thesis's T_k(2), 5^k, 7*5^(k-1)) and

> **Conjecture 6.2.** For any primitive necklace P with |P| >= 3, there is an integer c_P such that for k >= 2,
> |O_{P^k}| = (c_P)^{k-1} |O_P|. Moreover, when P and P' are related by swapping black beads to white beads, then
> c_P = c_{P'}.

So the conjecture, **including the colour-swap clause refuted by F1**, is stated in a public arXiv paper dated
2022-08-30 (not only in the undated thesis). Whether the Integers (2023) version keeps §6 was NOT checked here
(Zenodo record https://zenodo.org/records/8214839). Consequence: F1 refutes a clause of a conjecture published on
arXiv; openness of the growth clause is still only "no source found settling it". (Label: PRIOR_ART_FOUND for the
statement; the refutation itself stays NO_PRIOR_ART_FOUND / NOVELTY_REQUIRES_EXPERT_REVIEW.)
Action for the orchestrator: update `../README.md` and the scouting record (this agent may not edit SCOUTING/).

