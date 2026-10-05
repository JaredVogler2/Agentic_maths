# PS-L056 expert review packet

**Package status:** complete except for the final clean GitHub Actions publication-gate run.  
**Scientific freeze commit:** `0cd567d7436bb31eacf0520ce93a6c3acb6ae28d`.  
**External contact:** none sent.

This is a **proposed computer-assisted result pending independent expert review and specialist bibliographic confirmation**. It is not peer reviewed, not published, not an end-to-end formal theorem, and no priority claim is made.

## 1. Exact claim

> **Theorem A.** Every finite simple biplanar graph on 19 vertices is 9-colourable.

Equivalently, if (N_{10}) denotes the minimum order of a 10-chromatic biplanar graph, then

[
N_{10}ge 20.
]

The claim does **not** resolve the Earth–Moon problem and does not establish (chi_2=9).

## 2. Why it appears new

Fresh audit: `literature/ORDER19_NOVELTY_AUDIT_2026-10-05.md`.

The strongest adjacent current results found are:

- the computer-assisted theorem through order 18 at
  `EpsilonPhoenix/earth_moon_small_order@47c8a9b928835365ae28e082f37263451a734805`;
- Stefan Szeider's 2026 theorem that every biplanar graph with independence number at most two is 9-colourable
  (arXiv:2609.28102; Zenodo 22913639);
- Kirchweger–Scheucher–Szeider, *SAT-Based Generation of Planar Graphs* (SAT 2023);
- other 2026 exclusions of restricted candidate families.

No inspected source states the all-order-19 theorem. Competition is active, so novelty must be refreshed immediately before any public preprint or submission.

**Novelty class:** apparently new; specialist bibliographic confirmation required.

## 3. Proof skeleton

Assume an order-19 biplanar graph is not 9-colourable.

1. Choose a minimal non-9-colourable subgraph (G). The through-18 theorem forces (G) to use all 19 vertices. Hence (G) is 10-critical.
2. Thus
   [
   delta(G)ge9,qquad e(G)le102,
   ]
   and (G) is (K_9)-free.
3. If (alpha(G)le2), Szeider 2026 gives a contradiction.
4. Otherwise choose an independent triple (I). Then (G-I) is exactly 9-chromatic; choose a 9-critical subgraph (Qsubseteq G-I), and let (t=|V(Q)|).
5. We have (11le tle16). The independent-triple/Gallai count gives lower bounds
   [
   97, 101, 103, 103, 101, 97
   ]
   for (t=11,ldots,16). Since (e(G)le102), only
   [
   tin{11,12,15,16}
   ]
   remain.
6. Exclude the four leaves:
   - **(t=11):** exact finite exclusion over 299 orbit representatives; primary SAT, 299 verified-DRAT records, independent CEGAR, separate orbit coverage.
   - **(t=12):** one-unit edge slack forces an induced degree-9 diamond, impossible in a 10-critical graph.
   - **(t=15):** Gallai decomposition plus singleton-colouring/blocking; the final W2 subcase is closed by explicit perfect matchings and exhaustive checks.
   - **(t=16):** exact finite exclusion over 1,522 (alpha=2) and 42 (alpha=3) terminal bases; independent 500,000-core generation and independent final-base/attachment checks.

Fresh hostile reconstruction: `red_team/ORDER19_CHAIN_AUDIT_2026-10-05.md`.

## 4. Exact computational dependency

Frozen local dependency manifest:
`verification/manifest.sha256`.

### Leaf 11

- `work/A4_leaf11_exact/results_A4.jsonl`
- `work/A4_leaf11_exact/drat_results.jsonl`
- `verification/cegar_results*.jsonl`
- `verification/check_orbits.py`
- `verification/check_setup.py`

### Structural leaves (t=12,15)

- `manuscript/T12_T15_PROOF_v2.md`
- `red_team/T12_T15_AUDIT_2026-10-03.md`
- `red_team/T12_T15_audit_scripts/`
- `verification/g4_check.py`

### Leaf 16

- `results/P03/leaf16/`
- `src/p03/leaf16/`
- `research/P03_LEAF16_REFEREE_2026-10-02.md`

### External dependencies

- through-18 package at exact commit
  `EpsilonPhoenix/earth_moon_small_order@47c8a9b928835365ae28e082f37263451a734805`;
- Szeider, arXiv:2609.28102 and Zenodo 22913639 v1, archive MD5
  `1f3d3ffbe47c007970571323a3daaee6`.

## 5. Reproduction

From a clean checkout:

```bash
bash publication_scout/opportunities/PS-L056_earth-moon-n19/verification/verify_publication.sh
```

Dedicated workflow:
`.github/workflows/ps-l056-publication.yml`.

The publication gate:

1. checks the frozen dependency manifest;
2. recomputes the order-19 branch arithmetic;
3. checks complete leaf-11 agreement among SAT, DRAT metadata and CEGAR records;
4. checks all keyed leaf-16 terminal bases and the independent 500,000-core count;
5. exercises five deliberate negative controls;
6. reruns the lightweight (t=12/15) referee checks;
7. clones the through-18 repository at its exact commit and runs its required verification, including Lean;
8. fails if the publication-scout index is stale.

## 6. CI status

**Not yet green because GitHub Actions is currently failing before job startup.**

On PR #198 the following runs failed with **zero recorded steps** and no retrievable job log blob:

- publication index: run **37251385205**;
- PS-L056 publication gate: run **37251385303**;
- researcher-discovery tests: run **37251385200**.

All three were retried; the replacement jobs again recorded zero steps and no job log. Contemporary unrelated PRs in the same repository show the same pre-step failure across several existing workflows. This is classified as a repository/GitHub Actions infrastructure failure, not as a passed or failed mathematical check.

**Terminal state is withheld until an actual clean run executes the steps and succeeds.**

## 7. Frozen commit and release state

Scientific freeze commit:

`0cd567d7436bb31eacf0520ce93a6c3acb6ae28d`

Suggested private-review tag after a green gate:

`ps-l056-expert-review-v1`

No tag, public preprint, external repository, or external message has been released in this run.

## 8. Files to read, in order

1. `manuscript/MANUSCRIPT.md`
2. `red_team/ORDER19_CHAIN_AUDIT_2026-10-05.md`
3. `manuscript/T12_T15_PROOF_v2.md`
4. `findings/F02_leaf11-no-counterexample/FINDING.md`
5. `findings/F01_leaf16-no-counterexample/FINDING.md`
6. `research/P03_LEAF16_REFEREE_2026-10-02.md`
7. `verification/SPEC.md` and `verification/chain_check.py`
8. `literature/ORDER19_NOVELTY_AUDIT_2026-10-05.md`
9. external through-18 proof at the pinned commit
10. Szeider 2026 paper and its Zenodo supplement description

## 9. Known limitations and trust boundary

1. Internal proof development, code and hostile reviews are AI-assisted and correlated.
2. The external through-18 repository's Lean theorem is **conditional** on explicit graph-reduction and finite-case interfaces. Its human proof and finite checkers remain part of the trust base.
3. Szeider 2026 is a current external preprint. Its computational supplement is strong, but it remains an external theorem.
4. Leaf-11 DRAT proof objects were transient; the repository freezes verification metadata and CNF digests. Full proof-object replay requires regeneration.
5. The costly intermediate leaf-16 attach-(R) transformation received sampled second-implementation replication rather than a complete second rerun, although the full core universe and every final terminal base have independent checks.
6. A green clean-checkout publication gate is still required.
7. Active 2026 competition makes bibliographic freshness unusually important.

## 10. Questions for the expert — please try to falsify the result

1. Is the definition of biplanarity/thickness two exactly the standard one intended here?
2. Does the external through-18 proof really discharge the interfaces that its Lean assembly theorem leaves explicit?
3. Is the reduction from an arbitrary order-19 counterexample to a 10-critical graph on all 19 vertices valid?
4. Is the independent-triple edge count exhaustive, including the (W)-edge double-count correction?
5. Are Gallai's decomposition/extremal theorems and the Kostochka–Yancey bound invoked under the correct criticality convention in (t=15)?
6. Can you find a flaw in the W2 matching argument of `T12_T15_PROOF_v2.md` §2.6?
7. Do the (t=11) and (t=16) encodings certify exactly the mathematical properties claimed?
8. Is the enumeration coverage in both computational leaves complete?
9. Does any known result already imply Theorem A, or is there a recent competing order-19 result not found by the audit?
10. Is this level of computer-assisted evidence acceptable for publication, and which venue is the best fit?

## 11. Reviewer discovery

The current dossiers are:

- `RESEARCHER_CANDIDATES.json` — 10 evidence-backed candidates;
- `SELECTED_REVIEWERS.json` — five-person first wave;
- `OUTREACH_STATE.json` — explicitly non-sendable pending green CI/private review URL.

First wave:

1. **Ellen Gethner** — direct thickness-two/Earth–Moon expertise; current CU Denver public contact.
2. **Timothy Sun** — current topological graph theorist with explicit Earth–Moon/biembedding work.
3. **Alexandr Kostochka** — critical-graph specialist, including a bound used by the proof.
4. **Bojan Mohar** — independent topological graph theory / planar graphs / graph colouring.
5. **Markus Kirchweger** — SAT/formal graph-generation specialist and SAT 2023 Earth–Moon coauthor.

**Stefan Szeider** is held for a second dependency-interface review because his 2026 (alphale2) theorem is an input to Theorem A.

The relevant thickness-two coauthor is **Ellen Gethner**. An earlier draft incorrectly said “David Gethner”; that error has been corrected.

No one has been contacted.

## 12. Draft outreach — NOT SENT

> Subject: Private review request — order-19 Earth–Moon / biplanar colouring result
>
> Dear Professor [Name],
>
> I am seeking a critical independent review of a private, AI-assisted computer-assisted graph-theory manuscript. The proposed claim is that every biplanar graph on 19 vertices is 9-colourable, equivalently (N_{10}ge20).
>
> The argument combines the recent through-order-18 computation and the 2026 (alphale2) theorem with a new (alphage3) order-19 reduction. Two remaining leaves are structural proofs and two are finite exact SAT/enumeration exclusions.
>
> I am not asking you to endorse the result. I would specifically like you to try to falsify it and to identify any prior art I have missed. A claim-specific private review package contains a compact manuscript, a hostile-audit memo, exact verification specifications and a one-command reproduction gate.
>
> The work was developed with extensive AI assistance. My preferred role is discovery, computational investigation and research direction rather than serving as the sole lead/corresponding author; any authorship or collaboration would be based on actual scholarly contribution and normal venue standards.
>
> If you are willing to look, I would especially value scrutiny of [personalized target].
>
> Best,
> Jared Vogler

This draft remains unsent. External sharing waits for the terminal gate and the package/share policy.
