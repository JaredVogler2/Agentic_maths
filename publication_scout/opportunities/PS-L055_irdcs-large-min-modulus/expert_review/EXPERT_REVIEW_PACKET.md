# PS-L055 expert review packet: IRDCS of an interval with arbitrarily large minimum modulus

Date: 2026-10-03. Status: **proposed new result pending independent expert review and bibliographic confirmation.**
It has not been peer reviewed, published or human-checked, and no priority is claimed. All text, proofs and programs
were produced by AI agents (Anthropic Claude models; an OpenAI Codex agent produced the F02 extension and one audit)
under the direction of Jared Vogler. The snapshot is **not yet frozen by a tag** (§7).

**Agent review status.** The manuscript passed a hostile agent referee pass (`red_team/REFEREE_MANUSCRIPT_2026-10-03.md`:
SURVIVES, no fatal or major error, 6 minor items) and a fidelity audit (`red_team/MANUSCRIPT_FIDELITY_2026-10-03.md`:
statement faithful; citation and reproducibility items). All their presentation and citation items are applied. Both
are the same model family as the authors: correlated evidence, not independent verification.

**What we ask of you: please try to falsify the theorem** (§10). Reading time for the core argument: about
20–30 minutes (manuscript §2–§6).

## 1. The exact claim

*Definition* [Myerson–Poon–Simpson 2009]. An IRDCS (incongruent restricted disjoint covering system) of [1, n] is a
finite set of classes a_i (mod m_i) with pairwise distinct moduli m_i ≥ 2, such that every x ∈ [1, n] lies in exactly
one class and every class contains at least two integers of [1, n].

> **Theorem M.** Let t ≥ 5 with gcd(t, 6) = 1 and h = (t − 1)/2. There is an IRDCS of [1, 45t] in which every class
> has 2 or 3 points and the moduli are exactly the integers in [12t − h, 31t + h]. Its minimum modulus is
> (23t + 1)/2.

> **Corollary.** The smallest modulus of an IRDCS can be arbitrarily large.

This answers the second sentence of Problem (1) in §5 of Myerson, Poon and Simpson, *Incongruent restricted disjoint
covering systems* (Discrete Math. 309 (2009) 4428–4434), verbatim in the copy read: "(1) Do there exist IRDCS with all
moduli odd? Can the smallest modulus of an IRDCS be arbitrarily large?" It is also Problem (3) of their IWOCA 2007
paper and Western Number Theory problem 006:13(iii) (2006).

**Not claimed:** the odd-moduli half of (1) (answered by Emanuel, Integers 2012); Conjecture 5.1 of Emanuel's thesis
(length exactly 4M − 3 with minimum modulus M for all large M); "every M is a minimum modulus"; any length other than
45t. Theorem M reaches M = (23t + 1)/2 at length 45t < 4M − 3.

## 2. Why it appears new, and the strongest related prior art

Records: `literature/PRIOR_ART_AUDIT_2026-10-03.md` (novelty matrix) and `literature/STATEMENT_FIDELITY_2026-10-03.md`.

* **MPS 2009** (Curtin repository copy, full text; PDF metadata dates it to May 2007, so possibly a preprint): poses
  the question; best example has least modulus 10 at length 47. **The published DM text was not read** (HTTP 403).
* **Emanuel, PhD thesis, Macquarie 2011** (full text; Ch. 5 read). **Closest prior work.** It gives finite examples,
  including hand constructions with minimum modulus 40 and 50 by a manual block method. §5.2.1 says the method
  "requires some luck" and asks whether it can be improved "to guarantee finding an IRDCS with given minimum modulus".
  Our block method has this ad hoc precursor.
* **Emanuel, Integers 12 (2012), A8** (volume/pages recorded inconsistently in the repository; to be confirmed from
  doi:10.1515/integers-2012-0038): odd-moduli half only.
* **L. Lyman, T. Morris, B. Toomey, *Incongruent Restricted Disjoint Covering Systems*, Cornell SMI REU report, 17 Sep 2012** (unrefereed; full text): least modulus 3 constructions; no answer.
* **Myerson, MathOverflow answer 499017** (full text, all revisions): asks four other questions, not this one.
* **Hough, Ann. of Math. 2015** (abstract only): for covering systems of ℤ the least modulus is bounded. That is a
  different object with the opposite answer.

Searches (OpenAlex, Semantic Scholar, Crossref, arXiv, Zenodo, web, MathOverflow API) found no prior answer.
Google Scholar, MathSciNet and zbMATH were not reachable on 2026-10-03. Status: *proposed new result pending
independent expert review and bibliographic confirmation.* The construction is elementary; if it is folklore, please tell us.

## 3. Proof skeleton (complete; no computer needed)

Full proof: `manuscript/theorem_m.md` §2–§6. Notation: K = 45, n = Kt, N = n + 1, P(b, o) = bt + 1 + o,
block b = [bt + 1, (b + 1)t], I(c) = [ct − h, ct + h].

0. **Fact 0.** A progression a, …, a + (k − 1)d in [1, n] is a whole trace iff a ≤ d and a + kd ≥ N.
1. **Lemma 1 (Z pair block).** If Y ≥ 2X + 1 and 2Y − X ≥ K + 1, the pairs {P(X, j), P(Y, (2j + 1) mod t)} are full
   traces partitioning blocks X ∪ Y with moduli exactly I(Y − X).
2. **Lemma 2 (W pair block).** If 2Y − X ≥ K and Y ≥ 2X + 2, the mirror image of a Z block does the same.
3. **Lemma 3 (queens triple block).** If 2D ≥ S + 1, S + 2D ≥ K + 1, S ≥ D and S + D ≤ K − 2, the triples centred at
   P(S, 2j mod t) with modulus Dt − h + j are full traces with moduli exactly I(D). Their first points are block
   S − D and their middle points block S; their third points are smeared over blocks S + D − 1, S + D, S + D + 1 in a
   pattern (lo, mid, hi) with explicit closed forms (uses 3 ∤ t).
4. **Lemma 4 (runs).** Triples with consecutive windows s..e cover everything in blocks s − 1..e + 1 except 2t points.
5. **Lemma 5 (absorber).** Two low blocks X, X + 1 are paired to those 2t points through a four-interval reversal σ;
   the moduli are exactly I(s − 1 − X) ∪ I(e − X). Needs s − 1 ≥ 2X + 4, 2(s − 1) − X − 2 ≥ K, e + 1 ≤ K − 1.
6. **Plan (finite, hand-checkable; manuscript Table 1 and Lemma 6).** 12 Z blocks, one W block, five triples with
   windows 34..38, absorber at X = 14. Every block 0..44 is used once and the 20 coarse differences are exactly
   12..31. Hence the moduli are distinct and form [12t − h, 31t + h].

A worked instance (t = 5, n = 225, 100 classes) is in manuscript Appendix A.

## 4. Exact computational dependency

**The theorem has none.** The proof is written and parametric in t. The corroborating gate depends on exactly the 18
files listed with SHA-256 in `verification/manifest.sha256`: the research document, `verification/SPEC.md`, the
checkers, the original generator `results/P05/mps1_construction/explicit_k45.py`, and 9 certificates
(t = 5, 7, 11, 13, 17, 19, 25, 49, 97). Specification and checker pseudocode: `verification/SPEC.md`.

## 5. How to reproduce

Commit `7b9dd28` is reachable only through `refs/pull/143/head` until the tag (§7) is pushed, so a plain clone
followed by `git checkout 7b9dd28` fails. PR #143 was squash-merged as `main` commit
`1c217edcb99f5bb9b491df969ce3406df212e62d`, whose tree is identical (empty `git diff`, checked 2026-10-03).

```sh
git clone https://github.com/JaredVogler2/Agentic_maths && cd Agentic_maths
git checkout 1c217edcb99f5bb9b491df969ce3406df212e62d   # identical tree to 7b9dd28
# or: git fetch origin pull/143/head && git checkout 7b9dd28d9ddde2b7df1f7b49eb39a3c1fd10bd73
bash publication_scout/opportunities/PS-L055_irdcs-large-min-modulus/verification/verify_publication.sh
# ~4 min on 2 cores; Python >= 3.8 (CI: 3.11.16), gcc, sha256sum; standard library only
# ends with PS_L055_PUBLICATION_VERIFY_PASS
```

The nine named stages are: dependencies; manifest; definition-level check of every admissible t ≤ 4000; committed
certificates; cross-implementations (C checker, original generator, reconstruction to t ≤ 2000); negative controls
(617 mutations rejected, 14 positive controls accepted, 10 rejection clauses); threshold, boundary and hidden-assumption audit (51 plan inequalities; lemma-level audit;
off-by-one perturbations); stress tests at t up to 100003; evidence JSON and verdict. The most valuable independent
check is a 20-line program of your own applied to manuscript Appendix A, or to Table 1 for any t.

## 6. Exact successful CI run

Workflow `.github/workflows/ps-l055-publication.yml`, clean `ubuntu-24.04` runner, for commit
`7b9dd28d9ddde2b7df1f7b49eb39a3c1fd10bd73`:
* run **37133112965** (pull_request, success). The evidence artifact is 11277558646,
  `ps-l055-verification-df92615edc36e4c9ed506eeb3c8cf22dd34697cf`; the name carries the PR merge-ref SHA on which
  GitHub runs pull_request workflows. It expires 2027-01-01.
* run **37133102441** (push on `7b9dd28` itself, success).
* run **37134217129** (push on `main` commit `1c217edc`, identical tree, success).

All three were confirmed with `gh run view` on 2026-10-03.

## 7. Frozen commit / tag

* **Verified artifact commit:** `7b9dd28d9ddde2b7df1f7b49eb39a3c1fd10bd73`.
* **Equivalent main commit:** `1c217edcb99f5bb9b491df969ce3406df212e62d` (squash merge of PR #143; tree identical to
  7b9dd28; push run 37134217129 green).
* **Recommended tag target (on `main`):** `e25e81b5a2b98b25e8f85592c1f046ec8d048e8e` (merge of PR #145). The
  publication gate passed on it in Actions run **37134847128** (push, success, 2026-10-03). The 18 manifest files are
  identical at 7b9dd28, 1c217edc and e25e81b5. Commits after e25e81b5 that add this packet, the manuscript and the
  handoff files are **metadata only** and change none of the manifest files. Check with
  `git diff --stat e25e81b5 <later commit> -- $(awk '{print $2}' publication_scout/opportunities/PS-L055_irdcs-large-min-modulus/verification/manifest.sha256)`.
* **Tag: handed to the owner (C12).** The session tried to push the tag on 2026-10-03 and the git proxy refused it
  ("remote end hung up", the same refusal as for P05 tags). The owner runs:

  ```sh
  git fetch origin && git tag -a ps-l055-expert-review-v1 e25e81b5a2b98b25e8f85592c1f046ec8d048e8e \
    -m "PS-L055 expert-review snapshot v1: publication gate green (Actions runs 37134847128, 37134217129, 37133102441)" && git push origin ps-l055-expert-review-v1
  ```

## 8. Files to read, in order

1. This packet.
2. `manuscript/theorem_m.md` §2–§6 (definitions, Lemmas 1–5, plan, proof) and Appendix A.
3. `literature/STATEMENT_FIDELITY_2026-10-03.md` (verbatim question, definition match, what is not claimed).
4. `literature/PRIOR_ART_AUDIT_2026-10-03.md` (sources, inspection levels, novelty matrix, gaps).
5. `verification/SPEC.md` (what the computations check).
6. Optional: `research/P05_MPS1_CONSTRUCTION_2026-10-02.md` (canonical proof text, frozen), `red_team/RECONSTRUCTION_2026-10-03.md`,
   `research/P05_MPS1_REDTEAM_2026-10-02.md`, `findings/F02_additional-length-families/FINDING.md`.

## 9. Known limitations

* **No human has read the proof.** The two agent red-teams and the reconstruction found no error, but they were done
  by the same model family as the discovery. That is correlated evidence; a shared misreading would not be caught.
* The checkers are AI-written algorithmic cross-checks, not independent human verification.
* Only lengths 45t; the hypothesis t ≥ 5 is not used by any lemma (t = 1 also works, checked by computer). It is kept
  only to match the frozen research document and hashed manifest.
* The definition's fidelity is checked only against the MPS 2009 author copy (possibly a preprint).
* "Covering systems go back to Erdős" in manuscript §1 is UNVERIFIED_FROM_MEMORY (no source read).
* The published DM text of MPS 2009 was not read; Google Scholar and MathSciNet/zbMATH not consulted on 2026-10-03.
* No Lean formalisation of Lemmas 1–5.
* The canonical research file leaves the absorber condition e + 1 ≤ K − 1 implicit; the manuscript states it.

## 10. Request: please try to falsify the claim

A useful review names the first invalid inference, a definition mismatch, a gap in the plan, or a prior-art
collision. If you find none, please say which parts you checked.

1. **Definition.** Is the definition in §1 exactly the IRDCS notion intended by Myerson, Poon and Simpson (distinct
   moduli ≥ 2, exact coverage on [1, n] only, at least two points per class), and does "can the smallest modulus be
   arbitrarily large" mean what we answer (for each B, some length n has an IRDCS with minimum modulus > B)? Does the
   published version word or number Problem (1) differently?
2. **Construction steps.** Is each of Fact 0 and Lemmas 1–5 valid as stated? In particular: the thirds closed forms
   (lo, hi) for t ≡ 1 and 5 (mod 6), and the claim that the four-interval reversal gives D-values exactly [−h, h] on
   both B and T′. (Lemma 6(1) now lists only (6, 26) as a tight Z case; (19, 40) has slack 1.)
3. **Exhaustiveness.** Does the plan (Table 1) use every block exactly once, and do the pieces together cover
   [1, 45t] exactly once? Is the "no other windows near the run" assumption of Lemma 4 satisfied?
4. **Ranges and boundaries.** Are the parameter ranges exhaustive (every t ≥ 5 with gcd(t, 6) = 1, both residues
   mod 6), and do the three tight plan inequalities hold with the correct non-strict signs?
5. **Prior art.** Does any known result already imply this one? Please check MathSciNet/zbMATH citations of MPS 2009
   (MR2519179) and of Emanuel 2011/2012, and say whether the block method in Emanuel's thesis Ch. 5 already contains
   a general construction.
6. **Computer-assisted part.** The proof does not use the computations. Is presenting them as corroboration (with a
   hand-checkable t = 5 instance) acceptable, or would you want something else, such as a Lean formalisation of
   Lemmas 1–5?
7. **Venue.** Which venue fits (see `VENUE_FIT.md`)? Should the paper include the Lean-verified lower bound
   (Theorem LB, n/M ≳ 3.871) and the 61t/65t families, or keep them separate?
8. **Folklore.** Are the pair permutation j ↦ 2j + 1 mod t, the queens permutation j ↦ 2j mod t, or the reversal
   absorber standard in the covering-system or Skolem/Langford literature, and if so, what should be cited?

## 11. Suggested experts (from the recorded literature; contact only with owner authorization)

| Person | Why (recorded evidence) |
|---|---|
| **Gerry Myerson** | Co-author of MPS 2009 and IWOCA 2007, which pose the question; editor of the WCNT problem list (006:13); author of MO answer 499017 on the same objects; supervised Emanuel's 2011 thesis at Macquarie (stated in MO 499017, update of 16 Aug 2026). The natural first reader. |
| **Jamie Simpson** | Co-author of MPS 2009/2007 and co-proposer of WCNT 006:13; MPS 2009 compares IRDCS with Langford sequences, which relates to Q8. |
| **Jacky Poon** | Co-author of MPS 2009/2007 (the computational IRDCS paper). |
| **Paul R. Emanuel** | Thesis Ch. 5 is the closest prior work (manual block method, minimum modulus 40 and 50, Conjecture 5.1); Integers 2012 answered the other half of Problem (1). Best placed to judge Q5. |
| **L. Lyman, T. Morris, B. Toomey** (2012 Cornell SMI REU report) | Most recent constructive IRDCS work in the recorded literature; useful as additional readers, not as the primary referee. |

Current affiliations and contact addresses are **not verified**; the owner should find them on institutional pages.

## 12. Draft outreach email (DRAFT, NOT SENT; needs the owner's explicit authorization)

> Subject: A possible answer to the "arbitrarily large smallest modulus" question for IRDCS (request for scrutiny)
>
> Dear Professor Myerson,
>
> In your paper with J. Poon and J. Simpson, *Incongruent restricted disjoint covering systems* (Discrete Math. 309
> (2009)), Problem (1) asks, among other things, whether the smallest modulus of an IRDCS can be arbitrarily large.
> We believe we have an explicit construction answering this affirmatively: for every t ≥ 5 with gcd(t, 6) = 1 there
> is an IRDCS of [1, 45t], with classes of two or three points, whose moduli are exactly the integers from
> (23t + 1)/2 to 31t + (t − 1)/2.
>
> I must say plainly how this was produced. The construction, proof and verification code were produced by AI agents
> working under my direction, and no human mathematician has checked them yet. The proof is elementary (five short
> gadget lemmas and a finite plan on 45 blocks), and we include a fully listed instance at length 225 that can be
> checked by hand or with a few lines of code. We have not been able to read the published version of your paper or
> to search MathSciNet, so we may have missed prior work. Paul Emanuel's thesis is the closest we found.
>
> Would you be willing to look at a short note (about [N] pages) and tell us whether it is correct, and whether it is
> already known? We would be grateful for any attempt to find an error.
>
> With thanks,
> [Owner name, affiliation]
> [Attachment: manuscript PDF; link to the frozen snapshot, if the owner decides to share it]

Sending this is a disclosure, and it is the owner's decision (program §3.4). Do not send without authorization.
