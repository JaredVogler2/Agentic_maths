# PS-L056 expert review packet

## 1. Exact claim

> **Theorem A.** Every finite simple biplanar graph on 19 vertices is 9-colourable. Equivalently, if (N_{10}) is the minimum order of a 10-chromatic biplanar graph, then (N_{10}ge20).

**Evidence status:** proposed computer-assisted theorem, pending independent expert review and specialist bibliographic confirmation. It is not peer reviewed and is not claimed to be formally verified end to end.

## 2. Why it appears new

Fresh audit: `literature/ORDER19_NOVELTY_AUDIT_2026-10-05.md`.

The closest current results are:
- the public computer-assisted theorem through order 18 at `EpsilonPhoenix/earth_moon_small_order@47c8a9b928835365ae28e082f37263451a734805`;
- Stefan Szeider's 2026 theorem that every biplanar graph with independence number at most 2 is 9-colourable (arXiv:2609.28102; Zenodo 22913639);
- SAT 2023 small-order/candidate work and several 2026 candidate-family exclusions.

No inspected source states the all-order-19 theorem. Competition is active and the novelty audit must be refreshed immediately before public release.

## 3. Proof skeleton

A hypothetical non-9-colourable order-19 biplanar graph contains a minimal non-9-colourable subgraph. The through-18 theorem forces that critical subgraph to use all 19 vertices, so it is 10-critical, with
[
deltage9,quad ele102,quad K_9
subseteq G.
]

- If (alphale2), Szeider 2026 gives a contradiction.
- If (alphage3), delete an independent triple (I). Criticality implies (G-I) is exactly 9-chromatic. Select a 9-critical core (Q), (t=|Q|).
- (11le tle16).
- Gallai's edge bound plus the independent-triple count gives lower bounds (97,101,103,103,101,97) for (t=11,ldots,16); (ele102) eliminates (t=13,14).
- Four leaves remain:
  - **t=11:** exact finite exclusion, 299 orbit representatives; primary SAT, verified-DRAT metadata, independent CEGAR, complete orbit check.
  - **t=12:** slack count forces a degree-9 induced diamond, impossible in a 10-critical graph.
  - **t=15:** Gallai decomposition plus singleton-colouring/blocking argument; the difficult W2 subcase is closed by explicit matching constructions and an exhaustive finite check.
  - **t=16:** exact finite exclusion over 1,522 alpha=2 and 42 alpha=3 final bases; independent 500,000-core generation and independent attachment/referee reconstructions.

Fresh hostile reconstruction: `red_team/ORDER19_CHAIN_AUDIT_2026-10-05.md`.

## 4. Exact computational dependency

Local dependency manifest:
`verification/manifest.sha256`.

Important evidence:
- leaf 11:
  - `work/A4_leaf11_exact/results_A4.jsonl`;
  - `work/A4_leaf11_exact/drat_results.jsonl`;
  - `verification/cegar_results*.jsonl`;
  - `verification/check_orbits.py`, `verification/check_setup.py`.
- t=12/t=15:
  - `manuscript/T12_T15_PROOF_v2.md`;
  - `red_team/T12_T15_AUDIT_2026-10-03.md`;
  - `red_team/T12_T15_audit_scripts/`;
  - `verification/g4_check.py`.
- leaf 16:
  - `results/P03/leaf16/`;
  - `src/p03/leaf16/`;
  - `research/P03_LEAF16_REFEREE_2026-10-02.md`.

External dependencies:
- through-18 package at exact commit `47c8a9b928835365ae28e082f37263451a734805`;
- Szeider arXiv:2609.28102 and Zenodo 22913639 v1, archive MD5 `1f3d3ffbe47c007970571323a3daaee6`.

## 5. Reproduction

From a clean checkout:

```bash
bash publication_scout/opportunities/PS-L056_earth-moon-n19/verification/verify_publication.sh
```

CI workflow:
`.github/workflows/ps-l056-publication.yml`.

The workflow installs pinned Python dependencies, installs Lean through elan, checks the local frozen evidence, reruns the lightweight proof audits, clones the external through-18 package at its exact commit, verifies its manifest and runs its required project checker, and fails if the publication-scout index is stale.

## 6. Successful CI

**Pending final green run.** This line must be replaced by the exact Actions run ID and conclusion before terminal state.

Current first packaging run initiated from PR #198.

## 7. Frozen commit/tag

**Pending final green commit.** After CI is green, record the exact commit here. Suggested tag:

`ps-l056-expert-review-v1`

No tag or public release should be created until the owner decides the handoff sequence.

## 8. Files to read, in order

1. `manuscript/MANUSCRIPT.md` — compact complete theorem narrative.
2. `red_team/ORDER19_CHAIN_AUDIT_2026-10-05.md` — fresh independent reconstruction and attack.
3. `manuscript/T12_T15_PROOF_v2.md` — detailed hand proof for the structural leaves.
4. `findings/F02_leaf11-no-counterexample/FINDING.md` — leaf-11 finite result and verification routes.
5. `findings/F01_leaf16-no-counterexample/FINDING.md` — leaf-16 finite result.
6. `research/P03_LEAF16_REFEREE_2026-10-02.md` — hostile leaf-16 audit.
7. `verification/SPEC.md` and `verification/chain_check.py`.
8. `literature/ORDER19_NOVELTY_AUDIT_2026-10-05.md`.
9. External through-18 proof `earth_moon_small_order_proof.md` at the pinned public commit.
10. Szeider 2026 paper and Zenodo supplement description.

## 9. Known limitations

1. The verification is correlated: the internal proof, most code and adversarial audits were AI-assisted.
2. The external through-18 repository's Lean theorem is **conditional** on explicit graph-reduction and finite-case inputs. Its human proof and finite checks are therefore part of the trust base.
3. Szeider 2026 is a current preprint; the computational portion is Lean-checked modulo three classical planar facts, but it remains an external theorem.
4. Leaf-11 DRAT proof objects were transient; the repository freezes verification metadata and CNF hashes. Full replay requires regeneration.
5. Leaf-16's costly intermediate attach-R transformation was sampled by the independent referee rather than completely rerun, although the core universe and all final bases have independent checks.
6. Active 2026 competition makes bibliographic freshness unusually important.

## 10. Questions for the expert — please try to falsify the result

1. Is the definition of biplanarity/thickness-two used here exactly the standard one intended in the Earth–Moon literature?
2. Does the through-18 external proof really discharge the interfaces that its Lean assembly theorem leaves as assumptions?
3. Is the reduction from an arbitrary order-19 counterexample to a 10-critical graph on all 19 vertices valid with no hidden induced-subgraph assumption?
4. Is the independent-triple edge count exhaustive, especially the (W)-edge double-count correction?
5. Are the Gallai decomposition and extremal theorems invoked under the correct version of criticality in the (t=15) branch?
6. Can you find a flaw in the W2 matching argument of `T12_T15_PROOF_v2.md` §2.6?
7. Do the t=11 and t=16 encodings check exactly the mathematical property claimed, and is the stated enumeration coverage sufficient?
8. Does any known result already imply Theorem A, or is there a recent competing order-19 result not found by the audit?
9. Is this level of computer-assisted evidence acceptable for a graph-theory journal if the raw long-run search is reproduced from the frozen source rather than all DRAT objects being archived?
10. Which venue and manuscript length are appropriate?

## 11. Suggested independent reviewers

These are suggestions based only on direct relevance in the literature; no contact has been made.

- **Stefan Szeider** — author of the 2026 alpha-at-most-two theorem; ideal for checking the interface between that theorem and the new alpha-at-least-three branch.
- **Manfred Scheucher** — coauthor of the SAT 2023 planar-graph generation work; relevant to the computational graph-generation methodology.
- **Markus Kirchweger** — coauthor of the SAT 2023 work; relevant to SAT encodings and Earth–Moon computational context.
- **Thom Sulanke** — foundational Earth–Moon construction and direct subject-matter expertise.
- **David Gethner** — Earth–Moon problem literature and the 19-vertex independence-number-two question cited by recent work.

A first review should preferably go to someone who did not contribute to any dependency used in the proof; a second review can come from a dependency author.

## 12. Draft outreach — NOT SENT

> I have a private computer-assisted manuscript proposing that every biplanar graph on 19 vertices is 9-colourable, which would give (N_{10}ge20). The argument uses the recent through-order-18 computation and Szeider's alpha-at-most-two theorem, then closes the alpha-at-least-three order-19 branch by critical-graph reductions plus two finite SAT/enumeration leaves. Before any public release, I am looking for an independent graph-theory review whose job is specifically to try to falsify the proof and check whether the result is already known. I can share a compact manuscript, a hostile-audit memo, and a one-command reproducibility package. I would particularly value scrutiny of the t=15 Gallai/blocking argument and the trust boundary of the computer-assisted leaves.

Owner authorization is required before sending this or sharing the private package.
