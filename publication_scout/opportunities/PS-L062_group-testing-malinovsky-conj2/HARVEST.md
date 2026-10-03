# PS-L062 harvest (C0), 2026-10-03

What this opportunity has produced, one contribution per row, with its evidence level and whether it can carry a
paper by itself. Sources: `findings/F01`-`F06`, `red_team/*`, `literature/*`, `deep_dive.md`. Nothing here is
reviewed by a human. Every replication so far was done by agents of one model family (Claude), so their agreement is
correlated evidence, not independent confirmation.

Evidence levels used below:
* **proved** means a complete argument a human can check by hand. Nothing in this folder is at that level yet.
* **computationally certified** means an exact rational computation that is checked by a definition-level verifier
  and reproduced by at least two separately written implementations.
* **computer-assisted proof (draft)** means a rigorous exact computation (polynomial identities plus exact interval
  arithmetic) that covers a continuum of parameters. For F05 the strict part is now proved by two independent exact methods (interval subdivision; Bernstein expansion, 2026-10-03).
* **observed** means finite sampling only.

## Contributions

| # | contribution | evidence (files) | level | minimum publishable unit on its own? | novelty class |
|---|---|---|---|---|---|
| H1 | **Explicit N = 7 counterexample to Malinovsky (2020) Conjecture 2, literal fixed-order reading.** The setting is p = (3/10 x4, 3/8 x3). OPT_nested = 33126821/5120000, while the best GPTA over all 5040 orders is 33135893/5120000, a gap of 567/320000. The certificate is a legal 127-test Sobel-Groll decision tree (F01). | `verification/cert_N7_A.json`, `verification/verify_cert_N7_A.out`; replications `red_team/REPLICATION_2026-10-03_*.md`, `red_team/blind_node_2026-10-03/`, the C code `gscan.c` | computationally certified. 4 OPT implementations (Python bitmask, Python multiset, C __int128, Node BigInt) and 3 GPTA evaluators agree. The blind Node replication worked from the written statement only. | **Yes, but only when packaged with H3** (the statement-fidelity discussion). A bare counterexample under a disputed reading would invite a one-line rebuttal. | Correction of a published claim (disproof of a published conjecture), under the literal reading only |
| H2 | **Two-valued family theorem (F05).** For N = 7, p = (a x4, b x3) and 1-1/sqrt2 <= a < b <= (3-sqrt5)/2: GPTA* - OPT_nested >= GPTA* - E_tree = a^2 b (1-a)(b-a) > 0. Equality GPTA* = E_tree + a^2 b(1-a)(b-a) holds as a polynomial identity for the two best value-orders LHLHLLH and HLLHLLH. | `red_team/redteam_minN_2026-10-03/region_proof.py` + `out/region_proof.out`; `verification/f05_sympy_2026-10-03/`; C10 drafting re-check (pure-Python polynomial arithmetic, scratchpad, not stored) reproduced E_tree and both identities | **computer-assisted proof (draft).** The identity for the two best orders is confirmed by 3 implementations. The strict bound for the other 33 orders rests on one rigorous interval implementation, plus a float grid check by a second. | No. It strengthens H1 from a point to an open 2-parameter region. | Correction of a published claim (extension of H1 to a family) |
| H3 | **Statement-fidelity analysis with three readings of GPTA.** (i) Literal fixed initial order: violated (H1, H2). (ii) An order-preserving (Kurtz-Sidi ONP) comparator: not violated at the H1 point, since GPTA* < ONP* = 16621/2560, and 0/552 in a float screen. (iii) Adaptive pairing (Result-2 rule, history-dependent partner): supported (H5). | `red_team/STATEMENT_FIDELITY_2026-10-03.md`, `literature/fidelity_check_2026-10-03/`, `work/gpta_readings.out`, `red_team/redteam_minN_2026-10-03/out/variants.out` | ONP value at the H1 point: exact, one implementation. The reading analysis itself is textual and agent-made, and needs expert confirmation. | No, but it is required for H1 to be publishable. | Clarification of a published conjecture's scope |
| H4 | **Minimality evidence: no violation at N <= 6** (F02, F06). Covers 175,029,009 exact instances on stated grids and random samples. At N = 7 a violation occurs iff p_(4) < p_(5) (357,539 instances, no exception). In the two-valued case a violation occurs iff h >= 3 and j > h, for N = 7..11 on grids. | `verification/exact_grid_*`, `red_team/redteam_minN_2026-10-03/out/*` | observed (finite computational evidence only; not a proof for all p) | No | Stronger computational evidence about a known claim (finite range) |
| H5 | **Reformulated conjecture: the nested optimum equals the best adaptive pairwise procedure** (F03, extended in F06). Checked on every instance computed, N <= 11, including more than 400k instances in the red-team scan. | `work/nested_dp.py` (`pairwise_adaptive`), `work/adaptive_vs_opt_large.out`, red-team V12 | observed. The adaptive class has only one primary implementation plus the red-team V12. | No. It could become one if proved for some N or in general. | New conjecture with computational evidence (agent-posed) |
| H6 | **Larger-N exact gaps** for two-valued vectors at (3/10, 3/8), N = 8..11, e.g. N = 8, j = 5: 2079/800000 (F06). | `red_team/redteam_minN_2026-10-03/out/largeN.out`, `largeN_crosscheck.out` | computationally certified only for N = 8, j = 5 and N = 9, j = 5 at (3/10, 3/8): C and Python agree exactly (`largeN_crosscheck.out`, 4 instances, 2 of them at these points). The other gaps, including N = 10 and 11, rest on one C implementation. | No | Correction (shows that the failure persists for N > 7) |
| H7 | **Baseline reproduction and a small inconsistency in the source** (F04). All 12 GPTA values of Table 1, the Huffman bound 296698/78125 and Yao-Hwang homogeneous optimality are reproduced exactly. Comment 1(e) of arXiv v3 prints 3.8454 where Table 1 gives 3.8449 for the same orders; 3.8454 matches the order-preserving column. | `work/repro_example1.out`, `work/huffman_bound.out`, `verification/negative_controls.out` | computationally certified (two OPT implementations) | No (erratum-level remark) | Reproduction; minor correction |
| H8 | **Disclosure item.** arXiv:1805.01345v1 (2018) stated that Conjecture 2 was "empirically verified for N <= 10". The sentence was removed in v2/v3. H1/H6 contradict it under the literal reading. Why the original check disagreed (a different comparator, or the v1 Table 1 errors) is inference only. | `red_team/STATEMENT_FIDELITY_2026-10-03.md`, `literature/SOURCES.md` S9/S10 | textual (full-text read of v1, v2 by an agent) | No | Context for the correction |

## Recommended minimum publishable unit

**H1 + H2 + H3 as one short correction note** (draft: `manuscript/note.md`), with H4-H8 as clearly labelled
remarks. The note is titled and worded as a proposed new result pending independent expert review and bibliographic
confirmation. Candidate venues (from `deep_dive.md` §4, not checked against current venue scope pages): Statistics &
Probability Letters, Sequential Analysis, Methodology and Computing in Applied Probability, or a comment to IEEE
Trans. Inf. Theory / Appl. Stoch. Models Bus. Ind.

## Gates before any submission (none can be passed by an agent)

1. The owner reads the published IEEE TIT 72 (2026) 1142-1148 body and the ASMBI 36 (2020) body, which agents could
   not open, to confirm the wording of Conjecture 2, the GPTA definition, and that the conjecture is still stated as
   open.
2. MathSciNet / zbMATH / Google Scholar cited-by check, including the up to 2 unidentified OpenAlex citers of ASMBI.
3. A group-testing expert confirms that the fixed-order reading of GPTA is the intended one (kill/reframe criterion in
   `STATUS.md`). If the authors meant the adaptive reading, the paper becomes H5 (a reformulation) and H1 becomes a
   clarifying example.
4. A human checks the certificate tree and the F05 argument by hand or with independent non-Claude tooling. A second
   rigorous positivity certificate for the 33 non-minimal orders is also needed.
5. Owner decisions on authorship, the AI-use disclosure and any contact with the conjecture's authors. No contact has
   been made or authorised.
