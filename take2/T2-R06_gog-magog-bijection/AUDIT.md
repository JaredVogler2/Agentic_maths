# T2-R06 (Gog–Magog trapezoid bijection) — take2 audit (light, read-only)

Take2 ID: **T2-R06** (= repository P06, plus the GPT track in `gpt-p06/`, `experiments/p06_k3_gpt/` and
`research/P06_K3_GPT/`). Naming rules: `take2/README.md`. Governing program: `Prompt2`.
Auditor: take2 audit agent (wave A2), 2026-09-26.
**Ownership.** Repository P06 is **actively owned** by the session on branch `claude/optimistic-babbage-asvdof`
(`research/P06_STATUS.md`: "Do not duplicate"). That session pushes to main frequently.
**Scope of this audit.** Read and skim only, plus a few one-second read-only checks (§4). The audit edited no P06 file,
wrote nothing outside `take2/` and the scratchpad, and started no search.
Status of this file: COMPLETE (2026-09-26). Recommendation: **OWNED_BY_OTHER_SESSION** (§10).

**Snapshot read.** Local `HEAD` 443758f (2026-09-26 12:44 UTC). For every P06 path it is identical to `origin/main`
c0e44d3 (checked with `git diff --stat`). The last commit touching P06 files on main is 2e7c15b (07:01 UTC). No
`git fetch` was run, so the owning session may have newer work that this audit cannot see.

## 1. Frozen problem statement

The frozen statement belongs to the owning session: `research/P06_FROZEN_STATEMENT.md` §8 (463 lines). take2 does
**not** re-freeze it. Summary, as read:

* **Objects** (Zeilberger 1996, (n,k) = "n × k"):
  * (n,k) **Gog** trapezoids d_{i,j}, 1 <= i <= n, j <= min(k, n+1−i). Conditions: rows strictly increasing;
    d_{i,j} <= d_{i+1,j}; d_{i,j} >= d_{i+1,j−1}; first row (1,…,k); d_{i,k} <= i+k−1.
  * (n,k) **Magog** trapezoids c_{i,j}, 1 <= i <= k, j <= n−i+1. Conditions: 1 <= c_{i,j} <= j; columns weakly
    decreasing; rows weakly increasing.
  * #Gog(n,k) = #Magog(n,k): Zeilberger proved it, not bijectively.
* **Primary target T3** (§8.1): explicit maps Φ_n: Magog(n,3) → Gog(n,3) and Ψ_n back, for all n >= 3, that are mutually
  inverse. Requirements:
  * (U1) uniform in n, with a bounded set of rule cases;
  * (U2) polynomial time;
  * (U3) no enumeration, ranking, solver or growing tables at evaluation time, and no reliance on Zeilberger's
    identity;
  * (U4) an explicit inverse.
* **Tier A acceptance** (§8.3):
  * the rule is fitted on n <= 7, then frozen;
  * exhaustive verification for n <= 9 (30,353,908 objects);
  * two independent implementations;
  * certificates with a live checker, and mutation tests;
  * a PROOF_DRAFT, and a re-run of the openness gate.
* **Tier A+** variants: preserve Krattenthaler's (s,t); preserve the BC statistic; extend in m; filtration
  compatibility.
* **Tier B**: e.g. "T2★", an (s,t)-preserving (n,2) bijection.
* **Headline problem**: k = n, i.e. ASM ↔ TSSCPP.
* **Explicitly excluded as progress** (§8.4): the k <= 2 maps, and the §7.2 reductions (images of (n,2) and
  (n−1,3)) "presented as progress on k = 3".

## 2. What exists (file map)

Sizes and last-commit times are from `wc` and `git log -1`, 2026-09-26.

| area | files | contents (audit reading) |
|---|---|---|
| status | `research/P06_STATUS.md` (4.8 KB; last commit 06:24 UTC) | claim, plan (5 phases), status: "no bijection candidate yet; nothing is claimed as novel or solved" |
| openness gate | `research/P06_PRIOR_ART_2026-09-26.md` (24.5 KB; 02:22 UTC) | classification **OPEN_CONFIRMED_AS_OF_2026-09-26** for both the general problem and (n,3); precise table of what is solved (k = 1, k = 2 by Cheballah–Biane and Bettinelli, subclass bijections); query log; adversarial refutation pass; residual uncertainty |
| frozen statement | `research/P06_FROZEN_STATEMENT.md` (30 KB; 02:22 UTC) | definitions, convention dictionary, statistics, count tables, target and tiers (§8) |
| fibre obstruction | `research/P06_FIBRES.md` (31.7 KB; 07:01 UTC, includes a cross-check section) | the diagonal-by-diagonal ("fibred") route is impossible; Lemma 1 and Theorems A–C (PROOF_DRAFT); finite results for other restriction pairs; Bettinelli's map is "crossed" |
| technique survey | `research/P06_TECHNIQUES.md` (62 KB; 07:01 UTC) | catalogue of the k <= 2 techniques; ranked rule families R1–R7 for (n,3) |
| offline dossier | `research/P06_GOG_MAGOG/README.md` | the original seed |
| code | `src/p06/` (35 files, 340 KB). `gogmagog.py`: validators, enumerators, DP and constant-term counters, certificate format `p06-gogmagog-bijection-v1`. `explore/`: fibre explorer. `synth/r1/` (11 .py): CB12 and repair-rule search. `synth/r2/` (10 .py + `r2eng.c`): DSL/program search, prefix feasibility | foundation plus two synthesis rounds |
| verifiers | `verifiers/P06_VERIFIERS.md` (23 KB); `verifiers/p06/` (Rust: `Cargo.toml`, `src/`, fixtures, `run_tests.sh`) | independent Rust counter and certificate checker; the document reports `selftest` 244 passed and Bettinelli Φ/Ψ inverse for n <= 9 (n <= 10 with `--full`) |
| results | `results/P06/` (35 files, 38 MB): `counts/` (the (n,k) table for n <= 20), `fibres/`, `synth/r1/` (CB12 certificates for k = 2, `defects_global_k3.json`, `incremental_natural_tables.json`), `synth/r2/` (Bettinelli verification n <= 9, `prefixfeas_k3`, `search_{B,F,FB}_d3c9.json`) | machine outputs. **No human-written summary of the r1/r2 synthesis outcomes** exists in any .md at this snapshot (Issue I1) |
| GPT track, copy 1 | `research/P06_K3_GPT/` (4 .md) + `experiments/p06_k3_gpt/` (3 .py) | the layout of branch `gpt/p06-k3-bijection-search` (7 commits, 2026-09-26 02:31–02:37 UTC) |
| GPT track, copy 2 | `gpt-p06/research/` (4 .md) + `gpt-p06/experiments/` (3 .py) + `gpt-p06/README.md` | "consolidated from branch `gpt/p06-k3-bijection-search` to avoid conflicts" (commit cd82732) |

**Are the three GPT locations duplicates? Yes, byte for byte.** SHA-256 prefixes computed by this audit:

| file | `gpt-p06/…` | `research/P06_K3_GPT/` or `experiments/p06_k3_gpt/` | branch `gpt/p06-k3-bijection-search` |
|---|---|---|---|
| ATTACK_LOG_2026-09-26.md | 874cf0d365b3 | 874cf0d365b3 | 874cf0d365b3 |
| COMPUTATIONAL_FEASIBILITY.md | 0eb1d9c6cdb5 | 0eb1d9c6cdb5 | 0eb1d9c6cdb5 |
| ADVERSARIAL_TEST_PLAN.md | d8b09532895f | d8b09532895f | d8b09532895f |
| RECURSIVE_BOUNDARY_DISCOVERY.md | 68d504bf38cc | 68d504bf38cc | 68d504bf38cc |
| feature_search.py | d6da052c8543 | d6da052c8543 | d6da052c8543 |
| recursive_boundary.py | 49f476712367 | 49f476712367 | 49f476712367 |
| recursive_fiber_search.py | 74780e3547c3 | 74780e3547c3 | 74780e3547c3 |

`gpt-p06/` adds only its README. The consolidation copied the files but did not remove the originals, so main holds
the same seven files twice (Issue I2).

## 3. Strongest results with labels

These are the owners' labels as read. This audit re-checked only what §4 lists.

| # | result | label (owner) | audit comment |
|---|---|---|---|
| S1 | Openness: explicit (n,3) and general bijections are open. Most recent statement: Bansal–Striker, arXiv:2605.00079 (Apr 2026) | OPEN_CONFIRMED_AS_OF_2026-09-26 | consistent with this audit's own light search (§6) |
| S2 | **Fibre obstruction.** For every k >= 2 and n >= k+2, no (n,k) bijection is compatible with any (n,k−1) bijection under last-column/last-row truncation, because a Gog fibre never has size 3 while Magog fibres of size 3 exist. Theorems B and C cover two more restrictions for all n | PROOF_DRAFT, machine-checked; an independent cross-check re-derived all numbers, and a second reader found no gap (FIBRES "Cross-check") | the strongest mathematical content on P06. It is a structural negative result (Prompt2 Tier E). Novelty: NOVELTY_REQUIRES_EXPERT_REVIEW. The cross-check itself toned down one overstated summary sentence, which is good practice |
| S3 | Foundation: two independent exact counters agree for all (n,k), n <= 20; Rust counter and checker; (n,3) counts 7, 42, 387, 4862, 76505, 1426308, 30353908, … not in the OEIS | VERIFIED_FINITE_RESULT (reproduction of known numbers) | re-checked in part (§4). The OEIS absence was re-confirmed on 2026-09-26 (§6) |
| S4 | Technique R1 (CB-DIAG): on (n,3) it is injective and lands in the right set on 91.5 / 86.1 / 82.1 % of objects (n = 5/6/7); it fails on 4 of 8 inversion patterns | EXPERIMENTAL_OBSERVATION | a near-miss that decays with n. Not a candidate |
| S5 | GPT track: the "recursive boundary" peel. The Gog stratum {d_{2,1} = 2} and the Magog stratum {c_{3,2} = 2} each reduce bijectively to the full (n−1,3) family | GPT notes: "derived recursive lemma, not a novel theorem" | correct (re-verified, §4). **It is a §7.2-type elementary reduction** (Issues I3, I4) |
| S6 | GPT track: a "7-object sub-stratum" in the residuals for n = 5, 6, 7 | "experimental evidence only" | a lead only |

**No Tier A–D result exists.** S2 is a Tier E candidate owned by the other session.

## 4. Reproducibility check (run by this audit, 2026-09-26; all read-only, about 2 s of CPU in total)

All runs used `PYTHONDONTWRITEBYTECODE=1`, with scripts in the scratchpad importing `src/p06/gogmagog.py`. Afterwards,
`git status --porcelain src/ results/` was empty.

| check | result |
|---|---|
| GPT-track duplicate test (`sha256sum` of the 7 files in 3 locations, plus `git show` of the branch) | all identical (table in §2) |
| `gogmagog.check_certificate(…, enumerate_sets=True)` on the stored `results/P06/synth/r1/certs/cb12_n6_k2.jsonl` and `cb12_n7_k2.jsonl` (Cheballah–Biane (n,2) reproductions) | `ok=True`, no errors; 1594 and 12935 objects; sha256 1a7cd27b… and f2681b53…; 0.2 s and 0.5 s |
| `count_dp('gog',n,3)` vs `count_dp('magog',n,3)`, n = 3..12 | equal for all n: 7, 42, 387, 4862, 76505, 1426308, 30353908, 718410140, 18554385514, 515519378644. Matches the STATUS/FROZEN values quoted for n <= 10 |
| GPT peel vs FROZEN §7.2, exhaustive for k = 3, n = 4..7 (`audit_scripts/peel_check.py`; certificate and count checks in `audit_scripts/cert_counts.py`; run with `PYTHONDONTWRITEBYTECODE=1 python3 <script>` from any directory) | (a) The §7.2 Gog s = 1 fibre has size #(n−1,3), always has row 2 = (1,2,3), and "delete row 1" maps it onto Gog(n−1,3). (b) The GPT stratum {d_{2,1} = 2} has size #(n−1,3), and "delete row 1, subtract 1" maps it onto Gog(n−1,3). (c) The two Gog strata are **disjoint**. (d) On the GPT stratum, s takes the values {2, …, n−2}, never 1. (e) The Magog stratum {c_{3,2} = 2} has size #(n−1,3) |

**Not run** (deliberately, per scope): the Rust verifier (`cargo build` would write `target/` into the repository);
the fibre explorer and synthesis pipelines, which are heavy and owned by the other session; the GPT searches.

## 5. Issues found (hostile reading; for the owning session and the human, not for take2 to fix)

* **I1 (stale status file).** `research/P06_STATUS.md` (06:24 UTC) says "On 2026-09-26 no other branch touches P06".
  But branch `gpt/p06-k3-bijection-search` committed P06 k = 3 work at 02:31–02:37 UTC that day, and this work is now
  on main in two places. No owning-session document mentions the GPT track: a `grep` for gpt, d21, c32 and
  "boundary" over all `research/P06_*.md`, `src/p06/README.md` and `verifiers/P06_VERIFIERS.md` finds nothing. The
  status also lists synthesis rounds r1/r2 as "Running". Their outputs have been on main since 07:01 UTC
  (`results/P06/synth/`), with no human-written summary. The owning session is live, so this may simply be lag.
* **I2 (duplicated GPT material).** `research/P06_K3_GPT/` + `experiments/p06_k3_gpt/` and `gpt-p06/` are byte-identical
  copies (§2). The consolidation README says it avoids conflicts, but the originals were left in place. Suggestion
  for the human: keep only `gpt-p06/`. take2 deletes nothing.
* **I3 (GPT headline versus the frozen criteria).** `gpt-p06/README.md` calls the peel "the strongest finding", and
  the attack log calls it "concrete progress".
  * By the owners' frozen rules (FROZEN §8.2 Tier B and §8.4), reductions to the (n−1,3) image are excluded as k = 3
    progress.
  * The GPT **Magog** half is exactly the FROZEN §7.2 reduction: c_{3,2} >= 2, delete column 1, subtract 1.
  * The GPT **Gog** half is a different but equally elementary copy of Gog(n−1,3): row 2 = (2,3,4); delete row 1 and
    subtract 1. The one-line proof: row 2 is strictly increasing with d_{2,j} ∈ {j, j+1}.
  * So the result is correct, but its significance is overstated in wording. The GPT notes themselves hedge
    appropriately ("derived recursive lemma, not a novel theorem"; "absence from this search is NOT a novelty
    proof").
* **I4 (the GPT peel excludes Tier A+(a); VERIFIED_FINITE_RESULT for n <= 7, with a one-line proof for all n).**
  * On the GPT Gog stratum, d_{2,3} = 4 = k+2−1 sits at its bound, so s >= 2 whenever n >= 4. The Magog stratum
    {c_{3,2} = 2} is exactly the s′ = 1 fibre. This follows directly from FROZEN §4.2, where
    s′(c) = #{j : c_{3,j} = 1}: c_{3,1} = 1 always, rows are weakly increasing, and c_{3,2} <= 2.
  * Hence **any bijection built on the GPT induction scaffold maps s′ = 1 objects to Gog objects with s >= 2**. It
    cannot preserve Krattenthaler's s ↦ s′, so it cannot reach Tier A+(a), the natural target.
  * The s-compatible scaffold is FROZEN §7.2's: Gog s = 1 (row 2 = (1,2,3), delete row 1, **no** subtraction) paired
    with Magog c_{3,2} = 2.
  * Both scaffolds leave equinumerous residuals, so plain Tier A is not obstructed by either.
  * This is the only new observation of this audit. It is recorded for the owners and **not** pursued by take2.
* **I5 (typo in FROZEN §7.2).** It says "s = 1 forces d_{2,k} <= k+1, hence row 2 = (1,…,k)". But d_{2,k} <= k+1
  holds for every object by condition (v). The intended statement is d_{2,k} <= k; more precisely, s = 1 means
  d_{i,k} <= k+i−2 for 2 <= i <= n+1−k. The conclusion (row 2 = row 1; deleting row 1 gives a bijection onto
  Gog(n−1,k)) is correct, and was confirmed for k = 3, n = 4..7 (§4).
* **I6 (evidence held in a scratchpad).** The prior-art file's downloaded sources and check scripts, and FROZEN's
  "scratch checks, not project code" (§9), live in the owning session's scratchpad
  (`/tmp/claude-0/…/6d094af6-…/scratchpad/`). The n = 8, 9 Bettinelli certificates exist only as hashes in
  `results/P06/synth/r2/bettinelli_f1_verify_n8-9.json`. This is acceptable for a live session, but it will not
  survive the session. Before any report, the key check scripts should be committed.
* No mathematical error was found in what was read. The FIBRES cross-check already corrected two numbers and one
  overstated summary sentence, and its current text is appropriately scoped.

## 6. Current literature / open status (dated, with URLs)

The owners' gate (`research/P06_PRIOR_ART_2026-09-26.md`, written about 01:30–02:30 UTC on 2026-09-26) is thorough. It
covers Zeilberger, Cheballah–Biane, Bettinelli, Biane–Cheballah, Gangl 2025, Holmlund–Striker 2025, Bansal–Striker 2026,
Huang–Striker 2024, Fischer–Konvalinka, citation lists and OEIS. This audit did **not** duplicate it. Light re-checks,
all accessed 2026-09-26:

* WebSearch "Gog Magog trapezoid bijection k=3 explicit bijection 2026 alternating sign matrices totally symmetric
  self-complementary plane partitions". Results include Bettinelli, https://arxiv.org/abs/1512.03305 ("no explicit
  bijection is known, except for k = 1 … and for k = 2"), Biane–Cheballah https://arxiv.org/abs/1401.6516 and
  https://arxiv.org/pdf/1105.4986, and "Constant term formulas for refined enumerations of Gog and Magog trapezoids"
  (JCTA), https://www.sciencedirect.com/science/article/pii/S009731651830061X. **No k >= 3 claim appeared.**
* OEIS search for the (n,3) counts, https://oeis.org/search?q=387%2C4862%2C76505%2C1426308&fmt=short (fetched): "no
  results". This confirms S3's "not in the OEIS".
* **Status: open**, consistent with the owners' OPEN_CONFIRMED_AS_OF_2026-09-26.

## 7. Publishable partial results and gaps (the owners', listed so that take2's ledger is complete)

* **Tier E candidate:** the fibre-obstruction theorems (S2): Lemma 1 and Theorems A–C, with the "crossed" structure
  of Bettinelli's map.
  * Missing: a formal write-up; a novelty check against the Biane–Cheballah filtration conjectures and Fischer's
    constant-term work; expert review.
  * On its own it is probably a short note. It is more valuable as a section of a paper with a positive result.
* **Minor:** the (n,3) count table (not in the OEIS) is an OEIS contribution, not a paper. Bettinelli's map verified to
  n <= 10 is a reproduction.
* **Tier B stepping stone** (owners' T2★): an explicit (s,t)-preserving (n,2) bijection. It is open, and nothing
  exists for it yet.
* **Not publishable:** the GPT peel (I3). It is elementary and of the §7.2 type.
* **Tier A:** no candidate. The r1/r2 synthesis outputs contain near-miss statistics only (S4). In `defects_global_k3.json`
  the defect rate rises with n: 2.4 / 8.5 / 13.9 / 17.9 % for n = 4 / 5 / 6 / 7.

## 8. Bottleneck

Conceptual. A uniform, invertible rule for the third diagonal is needed, and:
* S2 shows the obvious fibred route is impossible;
* R1's repair rules fail on 4 of 8 inversion patterns, with a coverage that decays with n;
* the frozen criteria (U1–U4) rightly forbid solver- or table-based evaluation.

Coordination is a secondary bottleneck: two tracks (the owning Claude session and the GPT track) work on the same
(n,3) target with no cross-reference (I1, I2), and their induction scaffolds differ (I4).

## 9. Expected return

* **For take2: none.** The problem is owned by an active session with full resources. Any take2 computation would
  duplicate its work and risk conflicts.
* **For the repository:** Tier A would be a significant result on a problem open since the 1980s, but its probability
  is low. The 2026-09-24 triage scored "P06 S1 first explicit (n,3) bijection" at feasibility 25/100
  (`research/TRIAGE_2026-09-24.md`). The Tier E note (S2) is the realistic publishable output.

## 10. Recommendation and next steps

**Recommendation: OWNED_BY_OTHER_SESSION.** take2 does not work on T2-R06.

Next steps:
1. Pass I1–I5 to the human, who can forward them to the owning session. The most useful are:
   * I4: the GPT scaffold is incompatible with (s,t)-preservation; the s-compatible scaffold is §7.2's;
   * I2: the duplicate GPT folders;
   * I1: the status file does not mention the GPT track or the r1/r2 results.
2. take2 re-audits only if the owning session stops, releases P06, or asks for an independent check. An independent
   check would re-derive the fibre-obstruction theorems (S2) or a candidate bijection from their specification.
3. If the owners later write the Tier E note, take2's publication ledger can list it as "owned elsewhere" (no take2
   credit or effort).
