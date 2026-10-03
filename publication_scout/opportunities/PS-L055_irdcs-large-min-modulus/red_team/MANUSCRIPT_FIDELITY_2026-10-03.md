# Manuscript fidelity and citation-integrity check (PS-L055), 2026-10-03

Scope: `manuscript/theorem_m.md` and `expert_review/EXPERT_REVIEW_PACKET.md` (both untracked working-tree files at
the time of this check; branch `claude/jolly-faraday-49ssgh`, HEAD `3c5479d9`). Three checks: (a) statement fidelity
against MPS open problem (1); (b) every reference and every factual claim about prior work, CI runs, commits and
counts against the repository; (c) the AI-use disclosure and the hedged-wording rules.

**Verdict: ISSUES.** The theorem is stated faithfully and answers exactly the second sentence of MPS problem (1).
No fabricated citation was found, and the CI runs are real and green. There are two factual errors (a stale count
and a wrong "tight" inequality), one reproducibility problem (the cited commit is not on any branch), and several
smaller citation and consistency defects. All of them can be fixed without touching the mathematics. They are listed
in §4.

**Correlation statement.** This checker belongs to the same model family as the discovery agent, the reconstruction
and the earlier red-teams. My independent rebuild of the construction (§2.3) is correlated evidence and is not a
human check. I re-read the recorded quotations from the folder's files (STATEMENT_FIDELITY and the MPS
quote-fidelity replication). I did **not** re-download the source PDFs. Compute: under 1 CPU-minute.

---

## 1. (a) Statement fidelity

### 1.1 The question, quoted from the recorded sources

All quotations below were read today from `literature/STATEMENT_FIDELITY_2026-10-03.md` (S1–S4, full-text level,
hashed copies) and `red_team/REPLICATION_2026-10-03_mps-quote-fidelity.md`. The second file reproduces S1
independently, through two extraction routes and with an md5 match.

* MPS 2009, Curtin repository copy (figshare file 62384035), p. 10, §5: "(1) Do there exist IRDCS with all moduli
  odd? Can the smallest modulus of an IRDCS be arbitrarily large?"
* Same copy, p. 4, §2: "A natural question to ask concerning IRDCS is whether they exist with the least modulus
  arbitrarily large. ..."
* Same copy, p. 1 (definition): "a set of congruence classes such that each integer in the interval [1, n] belongs
  to exactly one class, and each class contains at least two members of the interval ... incongruent if the moduli
  are distinct."
* IWOCA 2007, problem (3); WCNT 006:13(iii) "Are there IRDCS with arbitrarily large values of m1?", where WCNT
  requires 1 < m1 < ... < mt; Emanuel 2011, Ch. 5, quoting the published version.

### 1.2 The manuscript's statement compared with the question

| Point | Source | Manuscript | Result |
|---|---|---|---|
| Which part of (1) | (1) is compound: odd moduli, then large smallest modulus | §1 and the source note cite "the second part of Problem (1) of [MPS09] (Problem (3) of [MPS07]; WCNT 006:13(iii))". The odd half is attributed to [Ema12] and not claimed. | exact |
| Quantifier | "can ... be arbitrarily large", with n free | §2: "for every B there is some n and some IRDCS of [1, n] whose minimum modulus exceeds B" | exact |
| Corollary 1 | the same | Corollary 1 is the verbatim question, answered yes. Its proof takes t = 6r + 1, which is admissible, and gives (23t + 1)/2 → ∞. | exact |
| Distinct moduli | "incongruent if the moduli are distinct"; WCNT 1 < m1 | (D1): pairwise distinct moduli, all ≥ 2 | exact |
| Exactly-once cover of [1, n] | "belongs to exactly one class" | (D2) | exact |
| ≥ 2 members per class | "at least two members of the interval" | (D3) | exact |
| Classes are residue classes (whole traces) | "congruence classes" | Fact 0 makes each listed progression the whole trace S(a, m) | exact |
| No hidden extra hypothesis | none in the question | t ≥ 5 and gcd(t, 6) = 1 restrict the family only. The question asks for none of that. | fine |
| Stronger statements not claimed | Conj. 5.1 (published MPS, via Ema11); "every M" | Both are disclaimed in §1 "What is not claimed", §9 item 2 and packet §1 | correct |
| Published version | Elsevier text not read (HTTP 403) | Disclosed in the §1 source note, §8, §9 item 5 and packet §2 and §9 (owner action O1) | disclosed |

Conclusion for (a): **faithful.** The main theorem plus Corollary 1 answer exactly the second sentence of MPS (1)
as worded in all four recorded primary formulations. The quantifiers and definitions match. The remaining risk is
O1: the wording or numbering in the published version is still unchecked.

### 1.3 Notation defect affecting a quoted source

§2 defines **S(a, m)** with the residue first. §8 (and the red-team file it relies on) writes "adding **S(31, 15)**"
in MPS's own **S(m, a)** order, meaning modulus 31 and residue 15: the uncovered points are 15 and 46 = 15 + 31.
Read in the manuscript's own convention, S(31, 15) is "31 mod 15", which is wrong. See issue I5.

---

## 2. (b) Facts, counts and citations checked against the repository

### 2.1 CI runs, commits and the artifact

| Claim (manuscript §10, packet §5–§7) | Check | Result |
|---|---|---|
| Run 37133112965: pull_request, success, commit 7b9dd28 | `gh run view`: event pull_request, conclusion success, headSha 7b9dd28d…, workflow "PS-L055 publication verification" | confirmed |
| Run 37133102441: push on 7b9dd28, success | `gh run view`: event push, success, headSha 7b9dd28d…, branch claude/jolly-faraday-49ssgh | confirmed |
| Artifact 11277558646 is named `ps-l055-verification-df92615…` and expires 2027-01-01 | GitHub API artifacts list: same id and name, expires 2027-01-01T15:24:11Z. The artifact's evidence.json has git_head df92615… (the PR merge ref) and python 3.11.16. | confirmed |
| CI pins Python 3.11.16 on ubuntu-24.04 | `.github/workflows/ps-l055-publication.yml`: `runs-on: ubuntu-24.04`, `python-version: '3.11.16'` | confirmed |
| "From a clean checkout of commit 7b9dd28 …" and `git checkout 7b9dd28…` (packet §5) | **7b9dd28 is not reachable from any branch.** `git branch -a --contains` finds nothing, and `git ls-remote` shows it only as `refs/pull/143/head`. PR #143 was squash-merged as `1c217edc` on main, whose tree is byte-identical to 7b9dd28's (`git diff 7b9dd28 origin/main` is empty). The same workflow also ran green on main `1c217edc` (push run 37134217129, listed by `gh run list`). | **issue I3** |
| "Between 7b9dd28 and the current main head, the only PS-L055 changes are status files … and this manuscript and packet" (§10); "Later commits change only …" (packet §7) | origin/main (1c217edc) has **no** changes relative to 7b9dd28. The status-file changes (LOG, README, STATUS, opportunity.json) are in `3c5479d9` on the unmerged branch. The manuscript, packet, the other expert_review files and HARVEST.md are still untracked. None of the 18 manifest files differs between 7b9dd28 and HEAD (checked). | wording inaccurate (I3) |
| Manifest has exactly 18 files: the research doc, SPEC, the checkers, the generator and 9 certificates (t = 5, 7, 11, 13, 17, 19, 25, 49, 97) | `manifest.sha256` has 18 lines: 1 research doc, SPEC.md, 6 checker files, explicit_k45.py and 9 certificates. The certificate t values in the CI definition_certs.json are as stated. | confirmed |

### 2.2 Gate counts (manuscript §7 table; packet §5)

Compared against the CI artifact of run 37133112965 (downloaded to scratch) and the local
`verification/evidence/*.json`, whose evidence.json reports git_head 7b9dd28.

| Claim | CI evidence | Result |
|---|---|---|
| Stage 2: 1332 objects, 119,939,940 points, every admissible t from 5 to 4000 | 1332 objects, 0 failed, 119939940 points | confirmed |
| Stage 7: t = 10007, 20011, 50003, 100001, 100003 | same 5 values | confirmed |
| Stages 1 and 3: 9 certificates | 9 checked, 0 failed | confirmed |
| Stage 4: C checker 102 objects, generator 102 certificates, reconstruction every admissible t ≤ 2000 | 102 / 102 / 666 objects, t_max 2000 | confirmed |
| **Stage 5: "575 mutations rejected, 14 positive controls accepted"** (manuscript §7; packet §5; also HANDOFF_CHECKLIST) | **617 mutated rejected**, 14 positive accepted, 10 clauses (C0, C1, C2, C3, C5, C6, D1–D4). The local evidence at 7b9dd28 also gives 617. The figure 575 comes from `verification/verify_publication_local_2026-10-03.log`, a run on an earlier snapshot (`c9533d15` plus new files) that exercised only 5 clauses. | **stale count, issue I1** |
| Stage 6: 51 plan inequalities, 3 tight; Lemmas 1–3 at 8 values of t; Lemma 5 for 100 values of t; inadmissible t rejected; perturbations rejected | 51 inequalities. Tight: Z(6,26) 2Y−X ≥ K+1; W(9,27) 2Y−X ≥ K; T(22,12) S+2D ≥ K+1. B_lemmas t values: 5, 7, 11, 13, 17, 19, 23, 25. Lemma 5 checked for 100 values of t. Twelve inadmissible t rejected. Perturbations at t = 5, 7, 11, 13 rejected. | confirmed, but see I2 |
| Remark 1: t = 1 certified | audit_thresholds: "ACCEPT (IRDCS of [1,45], moduli 12..31 …)" | confirmed |
| Remark 2: (9,27) read as Z is rejected at t = 5, 7, 11, 13 | E_perturbations: D2 at all four | confirmed |
| Outside the gate: reconstruction for every admissible t ≤ 10000 and t = 100001, 100003; generator for every admissible t ≤ 999 and t = 1001, 2003 | LOG.md (3332 values of t plus two) and `research/P05_MPS1_CONSTRUCTION_2026-10-02.md` l. 110 | confirmed |
| "about 4 minutes on 2 cores" | local log 219 s total. The CI base stage alone took 324 s, so CI is slower. | acceptable |

### 2.3 Mathematical spot checks (light, correlated)

* **Lemma 6(1) is wrong in one detail.** It says "The tight cases are (6, 26) with 2Y − X = 46, and (19, 40) with
  Y = 40 = 2X + 2." Lemma 1 requires Y ≥ 2X + 1 = 39, so (19, 40) has slack 1 and is **not** tight. The gate's audit
  lists exactly three tight inequalities: Z(6,26), W(9,27) and T(22,12). That matches Remark 2's "three plan
  inequalities are tight" but contradicts the list in Lemma 6(1). I re-checked all 12 Z pairs by hand: only (6,26)
  is tight. See issue I2.
* I wrote my own builder in scratch, using the formulas of §2–§5 only, and checked it from the definition (full
  trace, distinct moduli, exact cover, moduli = [12t − h, 31t + h], minimum (23t + 1)/2). It passes for every
  admissible t < 300 and for t = 1.
* Appendix A: 100 classes, each a full trace with 2 or 3 points, an exact cover of [1, 225], and moduli exactly
  58..157. It equals, as a set of congruences, `results/P05/mps1_construction/certs_explicit/irdcs_n225_t5.json`,
  read in [first, modulus] format. Confirmed.
* I re-read Lemmas 3–5 and the point count of §6 (26t + 15t + 4t). I found no error. The bound o_j ≤ 2t − 3 − h is
  correct, and so is the inequality t + 1 + 3(k − 1) ≤ t + h in Lemma 5.

### 2.4 References and claims about prior work

| Item | Recorded source | Result |
|---|---|---|
| [MPS09] bibliographic data, doi, figshare 31494919 / file 62384035, md5 | STATEMENT_FIDELITY S1; quote-fidelity replication §1 | supported |
| [MPS09] "length 47 … least modulus 10"; printed example leaves 15 and 46 uncovered | S1′; replication §3 | supported (notation: I5) |
| [MPS09] p. 2 mentions Langford/Skolem | PRIOR_ART_AUDIT row "Lang" ("MPS09m p. 2 draws the parallel") | supported. The defect results are marked UNVERIFIED_FROM_MEMORY in the audit, and the manuscript does not cite them. |
| [MPS07] problem (3), algorithms only | S2; audit | supported |
| [WCNT06] 006:13(iii), 1 < m1 < … | S3 | supported |
| [WCNT06] "The remarks give a tripling construction which, by the repository's 2026-09-26 audit, has least modulus 3" | `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` attributes the ×3 "good IRDCS" tripling (least modulus 3, lengths 27·3^k) to **[MPS09] §3** (l. 51–52, 150). Its WCNT06 entry (l. 64–67) mentions no tripling remark. Only PRIOR_ART_AUDIT_2026-10-03 makes the WCNT attribution. | **provenance mis-cited, issue I6** |
| [Ema11]: doi, closest prior work, M = 40 and 50, "requires some luck", Conj. 5.1 for M < 20, Lemma 5.1 n ≥ 2M + 6 | S4; PRIOR_ART_AUDIT Ema11 row | supported |
| [Ema12] "Integers 12A (2012) A8, doi:10.1515/integers-2012-0038" | PRIOR_ART_AUDIT (Crossref metadata). `research/P05_M3_THEOREM.md` l. 548 records "Integers 12 (2012), A8 / 12(6) 1239–1245". | inconsistent across repository records, issue I7 (low) |
| [LMT12] "Lyman, Morris, Toomey, *IRDCS* … (First names and exact title to be confirmed)"; packet: "first names of the last two not recorded" | `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` l. 92–95 records "L. Lyman, T. Morris, B. Toomey, *Incongruent Restricted Disjoint Covering Systems*, report of the 2012 Cornell SMI REU (advisor M. Kozek), 17 September 2012, 23 pp.", URL and SHA-256, read in full | recorded data unused, issue I8 (low) |
| [H15] Hough, Ann. of Math. 181 (2015), arXiv:1307.0874, abstract only, least modulus bounded | PRIOR_ART_AUDIT H15 row | supported; inspection level stated |
| "Covering systems of the integers go back to Erdős" (§1) | no Erdős source in literature/ or in the P05 prior-art files checked | unsourced, issue I9 (low) |
| MO 499017: "all four revisions", created 2025-08-11, last edited 2026-08-17 | `red_team/replication_2026-10-03/mo499017_api/r.json`: revisions 1–4; the last is 2026-08-17 06:04 UTC | supported |
| Packet: Myerson supervised Emanuel's thesis (MO 499017, update of 16 Aug 2026) | rbody.json: "the dissertation written by Paul Emanuel under my supervision at Macquarie University in 2011"; the body has an "Update (16 August 2026)" section | supported |
| Packet: Myerson is editor of the WCNT list | S3 "G. Myerson (ed.)" | supported |
| Packet: MR2519179 for MPS 2009 | `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` l. 39 | supported (recorded, not re-read today) |
| Novelty-search statement (OpenAlex, Semantic Scholar, Crossref, arXiv, Zenodo, web, MO; Scholar/MathSciNet/zbMATH not reached) | PRIOR_ART_AUDIT §2 and §4 | supported |
| "The plan was found by CP-SAT" (disclosure) | `research/P05_MPS1_CONSTRUCTION_2026-10-02.md` l. 129; `P05_MPS1_EXPLORATION_2026-10-02.md` l. 174 | supported |
| §9 item 1: 61t and 65t families with 102 t per family; plans for K = 46, 49, 50, 53, 54, 57, 58 | F02 FINDING; STATUS l. 46; EXPLORATION l. 174 | supported |
| §9 item 3: Theorem LB "120m ≤ 31(n + 1) + 260", Lean-verified; six solver searches timed out (UNKNOWN) | `research/P05_LB_LEAN_FORMALISATION_2026-10-02.md` l. 3, 11 (Lean 4.24.0, no sorry); F02 FINDING l. 54–55; STATUS l. 46 | supported |

---

## 3. (c) AI-use disclosure and hedged wording

* **Status wording.** Both files say "proposed new result pending independent expert review and bibliographic
  confirmation". A grep finds no "SOLVED", "first", "novel" or "breakthrough" claims. The novelty wording is
  "apparently new; specialist bibliographic confirmation required. Not finding something does not prove novelty."
  That is acceptable. "We answer this affirmatively" in the abstract is a mathematical claim, hedged by the status
  line directly above it. **Compliant.**
* **Correlated evidence.** This is stated in §7 ("not independent human verification … correlated evidence"), in
  §9 item 4, in the Appendix A tag "[certified; same-model caveat]" and in packet §9. **Compliant.**
* **Draft disclosure (§10).** It names Anthropic Claude models and the OpenAI Codex extension, says the plan was
  found by CP-SAT, leaves placeholders for the human contribution and the extent of human verification, and defers
  to venue policy. It is marked draft and not final. **Compliant.**
* **Inconsistency (issue I4).** The manuscript header says all work was done by "instances of one LLM family", and
  §9 item 4 says "Every audit, reconstruction and checker is the work of instances of one LLM family". The §10
  disclosure, packet header and LOG/STATUS ("Codex continuation", `literature/2026-10-02-codex-audit.md`,
  `work/A4_extension/README.md`) show that an OpenAI Codex agent did the F02 extension and one audit. The gate
  checkers in the manifest appear to be single-family, but the global sentences are inaccurate. The packet header
  is already worded correctly.
* **Authorship and disclosure decisions** are left to the owner. The outreach email is marked "DRAFT, NOT SENT".
  **Compliant.**

---

## 4. Issues and fixes

| id | Severity | Where | Problem | Fix |
|---|---|---|---|---|
| I1 | medium | manuscript §7 table, stage 5; packet §5; HANDOFF_CHECKLIST l. 21 | The figure "575 mutations rejected" is stale. The gate at the cited commit (CI artifact of run 37133112965 and local evidence at 7b9dd28) reports **617** mutations rejected, 14 positive controls and 10 clauses. 575 comes from an earlier local run on snapshot c9533d15. | Change to "617 mutations rejected, 14 positive controls accepted (10 rejection clauses)". If desired, cite the artifact's negative_controls.json. |
| I2 | medium (factual error in a [proved] lemma's verification text) | manuscript Lemma 6(1) | It calls (19, 40) a tight case ("Y = 40 = 2X + 2"). Lemma 1 needs Y ≥ 2X + 1 = 39, so the slack is 1. The audit's three tight inequalities are Z(6,26), W(9,27) and T(22,12). | Rewrite as "The only tight Z case is (6, 26), with 2Y − X = 46." Optionally add that the three tight inequalities in the whole plan are Z(6,26), W(9,27) and T(22,12). |
| I3 | medium (reproducibility) | manuscript §10; packet §5 and §7 | The verified commit 7b9dd28 is reachable only through `refs/pull/143/head`. A plain clone followed by `git checkout 7b9dd28` fails. The statement "between 7b9dd28 and the current main head, the only PS-L055 changes are status files … and this manuscript and packet" is wrong: main `1c217edc` has a tree identical to 7b9dd28's. The status edits are on the unmerged commit 3c5479d9, and the manuscript and packet are not committed yet. | Either create and push the tag `ps-l055-expert-review-v1` on 7b9dd28 before release (owner gate C12), or also cite main `1c217edc` (identical tree; green push run 37134217129 of the same workflow, to be confirmed with `gh run view`). Restate the "later commits" sentence against the actual commits once the manuscript and packet are committed. |
| I4 | low | manuscript header (l. 5) and §9 item 4 | "Instances of one LLM family" contradicts the §10 disclosure and the packet header: the F02 extension and one literature audit were done by an OpenAI Codex agent. | Use the packet's wording: "(instances of one LLM family; one extension, F02, and one audit by an OpenAI Codex agent)". In §9 item 4, say that the gate checkers and reconstruction are single-family. |
| I5 | low | manuscript §8 [MPS09] bullet | "adding S(31, 15)" uses MPS's S(m, a) order, which conflicts with the manuscript's own S(a, m) convention in §2. | Write "adding the class 15 (mod 31)", or "S(15, 31) in our notation". |
| I6 | low | manuscript §8 [WCNT06] bullet | It attributes a tripling remark to WCNT06 "by the repository's 2026-09-26 audit". That audit attributes the least-modulus-3 tripling family to [MPS09] §3, not to WCNT06. | Re-attribute to [MPS09] §3 (the 2026-09-26 audit, l. 51–52), or cite PRIOR_ART_AUDIT_2026-10-03 and re-read the WCNT remarks before keeping the WCNT attribution. |
| I7 | low | manuscript references [Ema12] | "Integers 12A (2012) A8" disagrees with `research/P05_M3_THEOREM.md` ("Integers 12 (2012), A8 / 12(6) 1239–1245"). | Confirm the volume and pages from the doi landing page before citing. Until then, give the doi and flag the volume as to be confirmed. |
| I8 | low | manuscript references [LMT12]; packet §11 | It says the first names and title are unknown, but the repository records "L. Lyman, T. Morris, B. Toomey, *Incongruent Restricted Disjoint Covering Systems*, 2012 Cornell SMI REU report (advisor M. Kozek), 17 Sep 2012, 23 pp.", with URL and SHA-256. | Use the recorded initials, title, date and URL. Only the full first names, if wanted, remain to be confirmed. |
| I9 | low | manuscript §1, first sentence | "Covering systems of the integers go back to Erdős" has no recorded source. | Cite a source that has been read, or mark the sentence UNVERIFIED_FROM_MEMORY until one is added. |
| I10 | info | both files | The published DM text of MPS 2009 has not been read (O1), and Google Scholar, MathSciNet and zbMATH have not been consulted (O2). This is disclosed correctly. | Owner actions O1 and O2 before submission. |

None of I1–I10 changes the statement, the proof or the fidelity conclusion of §1.
