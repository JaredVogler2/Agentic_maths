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

## 1. Mechanism of the known proofs (summary of [T] §4-5 and [A] §2-5)

Reverse move (both sources): from lambda with L parts, a part value c >= L-1 may be "played": remove one copy of c, add 1
to every other part, append c-L+1 parts equal to 1 (new length c). In the difference labelling w = lambda - Delta_{m-1}
(m = |N|) a play at index j is: delete w_j, add 1 to w_1..w_{j-1}, entries below shift up unchanged, new 1-parts are
appended at the bottom. Claim 1 of [T] / Prop 4.2 of [A]: after playing lambda_j, the next playable parts are exactly
those whose old value is >= lambda_j - 2 (in "shifted" coordinates value - depth: next play >= previous play - 2).

* (BW)^k [T §4.4]: the reversed graph G_{k+2} is cut, by the first 1-4 plays, into explicit groups that are
  isomorphic to G_{k+1}, G_k, ..., G_0 with level shifts (rules (a1),(a2),(b),(c1),(c2),(d),(e),(f)); one group
  needs an ad hoc re-routing (rule (e)). Summing the groups and telescoping gives
  D_{k+2} = (3x^2+x) D_{k+1} - x^3 D_k + (x-1)^2(3x+2); at x = 1: |O_k| = 4|O_{k-1}| - |O_{k-2}|, i.e. T_k(2).
* (BWW)^k, (BBW)^k [T §5.3]: three hand-made tree families T^j_k, A^j_k, B^j_k. The index j counts intact original
  blocks (010) at the top, k counts blocks (001) that the dynamics has created at the BOTTOM (a play that consumes a
  top block appends new 1-parts, which later form a new staircase block at the bottom); "+n" denotes n extra playable
  top parts whose play kills everything below. Intertwined recurrences such as A^j_k = 3 + 3A^{j-1}_k,
  T^j_k = 3 + T^{j-1}_{k+1} + 2B^{j-1}_k, B^j_k = 3 + T^{j-1}_{k+1} + 2B^{j-1}_k + 3^{j+k} are summed by hand to 5^k.
* [A] (quasi-infinite forest F_P): roots gamma^(t) are the rotations of P, conceptually infinite periodic words; a
  play inside the first tail block rotates it (gamma^(s) -> gamma^(s+1)) and increments the prefix, a play above the
  tail deletes the entry and increments the prefix (Props 4.2-4.4). Up to level k the finite graph O^op_{P^k}
  coincides with the forest minus its [1...] branches. Rationality of H_P: every branch of G_s reaches a node
  alpha gamma^(t) of a special form (Claim 5.3) whose growth function is A(x) + B(x) g_t(x) with deg A, B <= p-1,
  plus g_t = 1 + x g_{t+1}; this closes a linear system. This controls the LIMIT (levels <= k) only; it says nothing
  about the finite orbit sizes, whose bottom boundary (the region where the dynamics creates new blocks) is exactly
  what the (BWW)^k proof has to handle by hand.
* Harris-Nguyen (arXiv:2308.05321, read 2026-09-26 at https://arxiv.org/abs/2308.05321): gap representation
  mu_i = lambda_i - lambda_{i+1}; "fuses"/"pre-fuses"; again only the limit H_P.

So no existing argument addresses finite orbit sizes beyond |P| <= 3, and the |P| = 3 proof is a hand-built
two-parameter block recurrence.

## 2. Computational structure mining (code in this folder; binaries built in the scratchpad, not committed)

### 2.1 Negative: "new parts are never played" is FALSE (bsmine.c)
Shifted coordinates: a path is a sequence of played values b_1, b_2, ... (value minus depth) with b_1 >= L-1 and
b_d >= b_{d-1} - 2; a play of b_d creates b_d - b_{d-1} + 2 new parts of shifted value 1-d <= 0 (b_0 := L+1).
If no new part were ever played off the cycle, |O_N| would be a pure count of such sequences drawn from the cycle
elements' multisets. `bsmine WORD` counts plays of new parts: (BWW)^2 has 4, (BBWW)^2 has 35, (BWWW)^2 has 37,
(BWBWW)^2 has 96 (and (BW)^k style claim of [T] Fig. 16 does not generalise). EXPERIMENTAL_OBSERVATION (negative).
Also observed: only 1-2 cycle elements carry non-trivial trees, and the per-element tree sizes are NOT geometric in k
(BBWW: elements carry 9/117/1305 and 4/31/193 for k = 1/2/3) although the total is exactly 15*10^(k-1).

