# P05: exact congruence covers with minimum modulus >= 3

> **Superseded status (banner added 2026-09-26).** The headline status is now `EXPERT_REVIEW_READY`: a
> computer-assisted theorem whose only computational input is the verified finite lemma H351, with a Lean 4 formal
> proof (`lean/P05/`). See `research/P05_STATUS.md` and `research/P05_EXPERT_REVIEW_PACKET.md`. The "candidate
> theorem", "conditional on (H)" and `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM` wording below is historical. Not peer
> reviewed; not a public solved claim.

**Question** (`research/P04_SOURCE_DOSSIER.md`, Q2; `prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md`).
A *cover of length n* is a finite set of congruences `x ≡ a_i (mod m_i)` with pairwise distinct
moduli `m_i >= 2` such that every `x` in `{1..n}` satisfies exactly one congruence and every
congruence is satisfied by at least two elements of `{1..n}`. Is there, for **every** `n >= 17`,
a cover of length `n` whose minimum modulus is `>= 3`? The dossier records this as open on
MathOverflow as of 2026-09-23.

**Current status (2026-09-24).** Candidate theorem: yes, for every `n >= 17` (and for every
`n >= 109` with every modulus divisible by 3). Labels: `PROOF_DRAFT` conditional on the finite
hypothesis (H) of `research/P05_PROOF.md` §5 (351 certificates: N3 41–81, M3 109–326, P 17–108),
which is a `VERIFIED_FINITE_RESULT`. Novelty after the primary-source audit of 2026-09-25
(`research/PRIOR_ART_AUDIT_2026-09-25.md`): the Main Theorem is `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, hence
`APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`. The divisible-by-3 statement is `PARTIAL_PRIOR_ART`: Myerson–Poon–Simpson
2009 and Emanuel 2011 give such IRDCS at n = 129 and n = 99 (`research/P05_PROOF.md` §10.1 and §12). Publication
status `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`. Not `SOLVED`. The stronger candidate (every
modulus divisible by 3 for 98 ≤ n ≤ 107 and every n ≥ 109; candidate characterisation: exactly
n ≥ 98, n ≠ 108) is in `research/P05_M3_THEOREM.md`. Five audits (A1–A5) found no mathematical
error; see `research/P05_PROOF.md` §13 and the package `results/P05/2026-09-24_candidate/`. Prior-art
audits: `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`,
`research/PRIOR_ART_AUDIT_2026-09-25.md` (primary sources).

**Which construction.** The proof's canonical construction is its **fixed rule**: bases exactly
(H), fixed lanes (`research/P05_PROOF.md` §9; re-implemented in `tests/p05/cleanroom_construct.py`).
This package's `construct.py` uses a different, **base-first** rule (below): it uses any verified
base certificate on disk before recursing. Both are valid instances of the same recursion, but they
output different covers (for example 281 classes at n = 10^6 here, 255 under the fixed rule). The
sweeps and tests in this file check the base-first rule.

**Normalization.** A class is `(a, m)` with `1 <= a <= m`. Inside `[1, n]` it is
`S(a, m) = {a, a+m, ...} ∩ [1, n]`, so `a` is its least element.

## Summary (2026-09-23)

| claim | label |
|---|---|
| Base certificates for P at n = 11, 17–330; for N3 at n = 34, 36–39, 41–100; for M3 at n = 98–107, 109–340 (622 files). Each is accepted by 4 checkers here and also by the C verifier `verifiers/p04_verify.c` | `VERIFIED_FINITE_RESULT` |
| No P cover for n = 12–16 | `VERIFIED_FINITE_RESULT` (updated 2026-09-24): two complete enumerations (`tests/p05/test_verifiers.py`), R2's C enumerator and a CaDiCaL model count; ledger lines appended. Not used in the proof |
| No N3 cover for n = 11–33, 35, 40; no M3 cover for n = 17–97, 108 (and, by R2/A4, n = 3–16) | `DRAT_CERTIFIED_FINITE_RESULT` (2026-09-27, `research/P05_DRAT_CERTIFICATION_2026-09-27.md`; previously `TWO_SOLVER_FINITE_RESULT`): CP-SAT and CaDiCaL agree (ledger lines appended), plus a complete enumeration for N3 and a SAT-free method for M3 n ≤ 97 (`research/P05_M3_THEOREM.md` §6). Not used in the proof |
| Lane lemma + N3/M3 recursions + threshold induction: dom(N3) ⊇ [41, ∞), dom(M3) ⊇ [109, ∞) | `PROOF_DRAFT` |
| Together: **a cover of length n with minimum modulus >= 3 exists for every n >= 17** (in this package's base-first rule: M3 covers, from a base certificate or the recursion, for n = 98–107 and every n >= 109; direct P certificates for n = 17–97 and n = 108. The proof's fixed rule uses the direct P certificates for all of 17–108) | candidate theorem: `PROOF_DRAFT` conditional on (H), a `VERIFIED_FINITE_RESULT`. Novelty `NO_PRIOR_STATEMENT_FOUND_2026-09-25` (`APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`). Not `SOLVED`: it needs independent human review (the bibliographic checks were done on 2026-09-25) |
| `build_P(n)` passes the internal O(n + k) checker for **every n in [17, 100000]**: 99,984 covers, 0 failures, about 73 s. It also passes with the recursion-first rule (about 64 s) and with the literal O(n·k) check for n ≤ 3000 (about 45 s) | `VERIFIED_FINITE_RESULT` for those n (it does not replace the proof) |

The intended base ranges were all achieved: N3 on [41, 82], M3 on [109, 326], and P on [17, 108].
The case split did **not** need to change. The proof's hypothesis (H) uses N3 on [41, 81] only
(a = 82 follows from N3(41)). These ranges are sufficient, not minimal: the steps already work from
a = 81 (with the other lane) and from n = 325, so M3/325 and M3/326 (and N3/81, if the lane may be
chosen) are redundant (audit A2; `research/P05_PROOF.md` §6, §7, §10.3).

There was one deviation in *how* certificates were found. The exact M3 model returned UNKNOWN
(120 s limit) for n = 279, 280, 281, 282, 284 and 286. Those values, and every n in [287, 340]
(which the exact model never ran), were found by the incomplete lane-split search (`--method lanesplit`, below). Their certificates were verified
exactly like all the others.


## Files

| path | what it is |
|---|---|
| `src/p05/families.py` | families `P` (m >= 3), `N3` (3 ∤ m, so 2 is allowed), `M3` (3 \| m), `ANY`; `definition_check` (literal, O(n·k)) and `fast_check` (byte-array walk, O(n + k)) |
| `src/p05/base_search.py` | CP-SAT exact-cover search; writes the ledger and the base certificates |
| `src/p05/construct.py` | lane lemma, N3/M3 recursions, domain closure, `build_P(n)`, CLI |
| `tests/p05/test_construct.py` | unittest suite (see [Tests](#tests)) |
| `results/P05/ledger.jsonl` | append-only, one line per (family, n) search |
| `results/P05/base/{P,N3,M3}/nNNNN.json` | base certificates `{"n", "family", "classes": [[a,m],...], "min_hits": 2, "note"}` |

## Families

* **P(n)**: a cover of length n whose moduli are all `>= 3`. This is the target.
* **N3(n)**: a cover of length n with no modulus divisible by 3. Modulus 2 is allowed.
* **M3(n)**: a cover of length n whose moduli are all divisible by 3. Every modulus is then
  `>= 3`, so **every M3 cover is a P cover**.

## Base search (`base_search.py`)

For fixed `n` and family `F`, the model has one Boolean `y_(a,m)` for each class `(a, m)` with
`1 <= a <= m`, `m` allowed in `F`, and `a + m <= n` (at least 2 hits). The constraints are:

* for each `x` in `[1, n]`: `ExactlyOne(y_(a,m) : x ∈ S(a,m))`;
* for each modulus `m`: `AtMostOne(y_(a,1..m))`.

This is exactly the definition, so a SAT answer is a cover. An INFEASIBLE answer shows
non-existence only as far as CP-SAT is trusted: it was a **single-solver side result** and is
labelled so in its ledger line. All 112 INFEASIBLE lines (P 12–16, N3, M3) were later reproduced
with CaDiCaL and, for P and N3, a complete C enumeration; the ledger has one appended line per
(family, n) with the new label (2026-09-24). No INFEASIBLE result is used in the proof.

Before a certificate is written, it must be accepted by all of these:

1. `families.definition_check`: loops over every x and every class, and checks the family predicate and normalization.
2. `families.fast_check`.
3. `verifiers/p04_verify.py CERT --min-hits 2`, run as a subprocess on the file.
4. `p04_verify.verify(n, classes, min_hits=2, min_modulus=3 for P/M3, 2 for N3)`, called in-process.

A certificate that fails any check is not written, and its ledger status is `REJECTED`. None was.
As an extra check after the runs, all 622 certificates were also accepted by the independent C
verifier:

```sh
gcc -O2 -std=c99 -o /tmp/p04_verify_c verifiers/p04_verify.c
for f in results/P05/base/*/n*.json; do /tmp/p04_verify_c --min-hits 2 "$f" >/dev/null || echo BAD "$f"; done
```

The C verifier checks only the plain definition. It does not check `min_modulus` or the family
predicate; checks 1, 2 and 4 cover those.

Each ledger line records: `n`, `family`, `status` (SAT / INFEASIBLE / UNKNOWN / REJECTED), `seconds`,
`solver_version` (ortools 9.15.6755), `workers`, `time_limit`, `random_seed`, `git_commit`,
`src_p05_dirty`, `code_sha256` (of `base_search.py`), `utc`, the exact `command`, `hint` (the
seed file, if a solution hint was used), `num_candidates`, and, for SAT, `cert`, `cert_sha256`
and `num_classes`.

```sh
python3 -m src.p05.base_search --family P  --range 11 330 --time-limit 120 --workers 2
python3 -m src.p05.base_search --family N3 --range 11 100 --time-limit 120 --workers 2 --hint-json SCRATCH/B3_11_80.json
python3 -m src.p05.base_search --family M3 --range 17 340 --time-limit 120 --workers 2 --hint-json SCRATCH/V_17_200.json
```

**`--method lanesplit`** is for M3 only. It is an incomplete structured search: it can find
SAT, and otherwise reports UNKNOWN, never INFEASIBLE. It was added because the exact model
started to time out at 120 s for some `n` in `[279, 286]`. For each choice of lane `r_s = 3, 2, 1`
for the single class `(r_s, 3)`, and each order `(A, B)` of the two remaining lanes, it runs two
stages:

1. CP-SAT finds a cover `C_A` of length `ℓ_A`, minimizing the number of classes, with a 10 s limit.
   The best cover found is kept.
2. CP-SAT finds a cover `C_B` of length `ℓ_B` whose moduli avoid those of `C_A`, with a 20 s limit.

The result is `{(r_s,3)} ∪ lift_{3,A}(C_A) ∪ lift_{3,B}(C_B)`, an M3 cover by the lane lemma.
The certificate goes through the same four checks before it is written. The ledger records
`method`, the lane choice and the sizes of `C_A` and `C_B`.

```sh
python3 -m src.p05.base_search --family M3 --n 279 280 281 282 284 286 $(seq 287 340) --method lanesplit --time-limit 120 --workers 2
```

`--hint-json` loads the orchestrator's preliminary scratch solutions
(`{"n": [status, [[a,m],...]]}`). A hint is used only if it passes `definition_check`, and it
is passed to CP-SAT only as a *solution hint*. Every certificate is still found by CP-SAT in this
package and goes through the four checks above. The ledger `hint` field shows which n used a
hint. Other options: `--n N ...`, `--seed`, `--skip-existing`, `--ledger`, `--base-dir`.

## Construction (`construct.py`) — PROOF_DRAFT

**Lanes.** For `q >= 2` and `r ∈ {1..q}`, let `Λ_r = {x ∈ [1,n] : x ≡ r (mod q)} = {r + q(t-1) : t = 1..ℓ_r}`,
where `ℓ_r = floor((n-r)/q) + 1`. Then `ℓ_1 >= ℓ_2 >= ... >= ℓ_q`.

**Lane lemma.** Let `C` be a cover of length `ℓ_r`. Then
`lift_{q,r}(C) = {(r + q(c-1), q·d) : (c,d) ∈ C}` partitions `Λ_r` exactly, class by class, with
the same hit counts. Normalization is preserved: `1 <= r + q(c-1) <= qd`. The single class
`(r, q)` covers `Λ_r` with `ℓ_r` hits.

*Proof.* Let `A = r + q(c-1)`. If `t ∈ [1, ℓ_r]` and `t ≡ c (mod d)`, then
`x = r + q(t-1)` lies in `[1, n]` and `x - A = q(t-c) ≡ 0 (mod qd)`. Conversely, suppose
`x ∈ [1,n]` and `x ≡ A (mod qd)`. Then `x ≡ r (mod q)`, so `x = r + q(t-1)` with
`1 <= t <= ℓ_r`, and `q(t-c) ≡ 0 (mod qd)` gives `t ≡ c (mod d)`. The map `t ↦ r + q(t-1)` is a
bijection from `[1, ℓ_r]` onto `Λ_r`, so the partition of `[1, ℓ_r]` given by `C` becomes a
partition of `Λ_r` with the same class sizes. Finally, `c <= d` and `r <= q` give `A <= qd`. ∎

**Recursions.** They separate moduli by 3-adic valuation, so moduli never collide.

* `N3(a) = {(r_s, 2)} ∪ lift_{2,r}(N3(ℓ_r))` with `{r_s, r} = {1, 2}`. This needs `ℓ_{r_s} >= 2`
  and `ℓ_r ∈ dom(N3)`. The moduli are 2 and `2d` for d in `N3(ℓ_r)`. Since `d >= 2`, `2d >= 4`,
  and `3 ∤ 2d`, so the moduli are distinct and none is a multiple of 3.
* `M3(n) = {(r_s, 3)} ∪ lift_{3,r_i}(N3(ℓ_{r_i})) ∪ lift_{3,r_v}(M3(ℓ_{r_v}))` with
  `{r_s, r_i, r_v} = {1,2,3}`. This needs `ℓ_{r_s} >= 2`, `ℓ_{r_i} ∈ dom(N3)` and
  `ℓ_{r_v} ∈ dom(M3)`. The moduli fall into three groups:
  * `3`, with `v3 = 1`;
  * `3d` for d in the N3 cover: `v3 = 1` and the value is `>= 6`;
  * `3d'` for d' in the M3 cover: `v3 >= 2`.

  The groups are pairwise disjoint and every modulus is divisible by 3.

The lanes of `[1,a]` mod 2 (or of `[1,n]` mod 3) partition the interval, so by the lane lemma
each recursion yields a cover with at least 2 hits per class.

**Deterministic rule** (fixed in code as `N3_ORDER`, `M3_ORDER`):

* `prefer="base"` (the default). If a base certificate exists for `(family, n)`, use it.
  Otherwise use the *first* admissible lane assignment in this order:
  * N3: `(r, r_s) = (2,1), (1,2)`. The recursion goes into the shorter lane 2 first.
  * M3: `(r_v, r_i, r_s) = (1,2,3), (1,3,2), (2,1,3), (2,3,1), (3,1,2), (3,2,1)`. In words: M3 on the
    longest lane, N3 on the middle lane, and the single class `(r_s, 3)` on the shortest lane.
* `prefer="recursion"` uses the same order, but falls back to a base certificate only when no
  assignment is admissible. This shows which base certificates the proof actually needs.
* Neither mode is the proof's fixed rule (bases exactly (H), lanes `r = 2` for N3 and
  `(r_v, r_i, r_s) = (1, 2, 3)` for M3). All three are valid instances of Propositions 4.1–4.2 of
  `research/P05_PROOF.md`; the proof's rule is the canonical one, and it is re-implemented in
  `tests/p05/cleanroom_construct.py`.
* `build_P(n)` returns `M3(n)` if `n ∈ dom(M3)`. Otherwise it returns the direct P base
  certificate. If neither exists it raises `NotInDomain`.

**Domain closure for all n (the induction).** `infinite_thresholds()` computes two numbers. Its
criteria, `[L, 2L]` and `[K, 3K-1]`, are conservative; the proof's sharper forms are `[L, 2L-1]`
(fixed lane) and `[K, 3K-3]` (`research/P05_PROOF.md` §6–§7).

* `L`, the least `L` with `[L, 2L] ⊆ dom(N3)`. For `a >= 2L+1`, both lanes mod 2 have length
  `>= floor(a/2) >= L` and `< a`. By strong induction, `dom(N3) ⊇ [L, ∞)`.
* `K`, the least `K >= L` with `[K, 3K-1] ⊆ dom(M3)`. For `n >= 3K`, every lane mod 3 has length
  `>= floor(n/3) >= K >= L` and `< n`, so M3 on one lane, N3 on a second and the single class on
  the third is admissible. By strong induction, `dom(M3) ⊇ [K, ∞)`.

The P question for `n >= K` then follows from `M3 ⊂ P`. The remaining finite range `[17, K-1]` is
checked value by value against `dom(M3)` and the direct P certificates.

```sh
python3 -m src.p05.construct --n 1000                      # certificate JSON (note: derivation + fast_check)
python3 -m src.p05.construct --n 500 --family N3
python3 -m src.p05.construct --range 17 100000 --check     # build + fast_check every n
python3 -m src.p05.construct --range 17 3000 --check --definition   # O(n·k) literal check instead
python3 -m src.p05.construct --domain --bound 3000         # coverage, closure, thresholds, gaps
python3 -m src.p05.construct --domain --prefer recursion   # minimal base set actually used
```

## Results

### Base searches

These are all in `results/P05/ledger.jsonl` (741 search lines; 112 relabel lines were appended on
2026-09-24, one per INFEASIBLE (family, n)). The machine has 4 shared CPUs; CP-SAT ran with 2
workers, seed 0 and ortools 9.15.6755.

| family | n searched | SAT (certificate written) | INFEASIBLE (CP-SAT; reproduced 2026-09-24, see above) | UNKNOWN | wall time |
|---|---|---|---|---|---|
| P  | 11–330 | 11, 17–330 (315) | 12–16 | none | 313 s total, max 8.5 s |
| N3 | 11–100 | 34, 36–39, 41–100 (65) | 11–33, 35, 40 | none | 20 s total |
| M3 (exact) | 17–286 | 98–107, 109–278, 283, 285 | 17–97, 108 | 279–282, 284, 286 (120 s each; 279 also UNKNOWN with `subsolvers: no_lp, quick_restart_no_lp`) | 3,393 s total (the 102 hinted n took 9 s) |
| M3 (lanesplit) | 279–282, 284, 286–340 | all 60 | none (the method is incomplete) | none | 629 s total, 10–13 s each |

* Solution hints from the scratch seed files were used for N3 at n = 34–80 and for M3 at
  n = 98–200. The ledger field `hint` records this. All other n were solved from scratch.
* The P certificates for n >= 109 are side data: `build_P` uses the M3 recursion there.
* Largest certificates: P n=328 has 133 classes; N3 n=98 has 34; M3 n=322 has 58.

### Domain closure (`python3 -m src.p05.construct --domain --bound 5000`)

* The N3 threshold is L = 41, because [41, 82] ⊆ dom(N3). So dom(N3) = {34, 36–39} ∪ [41, ∞).
* The M3 threshold is K = 109, because [109, 326] ⊆ dom(M3). So dom(M3) = [98, 107] ∪ [109, ∞).
* dom(P) = {11} ∪ [17, ∞), and there is **no gap** in [17, ∞).
* The base certificates that are actually needed, from `--prefer recursion`, a smaller set than
  the one computed:
  * P: 17–97 and 108;
  * N3: 34, 36–39, 41–66, 70, 80;
  * M3: 98–107, 109–291 and 324.

  M3 at 324 = 3·108 has to be a base because M3(108) does not exist: all three lanes of 324 mod 3
  have length 108. With `--prefer base` the build uses N3 bases 50–100 and M3 bases 98–107 and
  109–340.

### Construction sweeps

| command | result | time |
|---|---|---|
| `python3 -m src.p05.construct --range 17 100000 --check` | 99,984 checked, 0 failures, 0 outside the domain; at most 224 classes (n = 75655) | 73 s |
| `... --range 17 100000 --check --prefer recursion` | 99,984 checked, 0 failures | 64 s |
| `... --range 17 3000 --check --definition` (literal O(n·k) check) | 2,984 checked, 0 failures | 45 s |
| `... --range 41 100000 --check --family N3` | 99,960 checked, 0 failures | 18 s |

`--check` also applies the M3 family check (every modulus ≡ 0 mod 3) whenever n ∈ dom(M3).


## Tests

```sh
python3 tests/p05/test_construct.py
```

The checks in the suite are independent of `families.py`. They use their own brute-force
definition check, which loops over every `x` and evaluates `(x - a) % m == 0` for every class,
plus `verifiers/p04_verify.py`. The suite covers:

* **Lane lemma:**
  * lane lengths and points against brute force;
  * 3000 random single classes, checked pointwise;
  * 1500 random exact partitions (random residue splitting) lifted into random lanes;
  * 400 random full lane decompositions of `[1, n]`;
  * lifts of 60 real base certificates.
* **Base certificates:** every certificate in `results/P05/base`, checked with brute force and
  `p04_verify.verify`.
* **Recursions:**
  * `build_P(n)` for **every** `n ∈ [17, 3000]`, brute-force checked, with the M3 family asserted
    where `n ∈ dom(M3)`;
  * the recursion-first rule on a stride-7 sample plus boundary values;
  * N3/M3 for `a, n < 1200`;
  * boundary `n`: 108, 109, 326, 327, 328, `3^k ± 1` and `3^k` for `k = 3..10`, and `2^k ± 1` and
    `2^k` for `k = 5..16`, under both rules;
  * `n = 10^5`, 99991 and `2·3^10 + 1`, brute-force checked;
  * the lane structure of recursively built M3 covers: lane `r_s` is exactly `{(r_s,3)}`, the
    moduli in lane `r_i` have `v3 = 1`, and the moduli in lane `r_v` have `v3 >= 2`.
* **Domain:** thresholds `L` and `K` exist, there is no P gap in `[17, 5000]`, and
  `10^5, 10^6, 10^9 ∈ dom(M3)`.
* **Checkers:** mutated covers are rejected by `fast_check` and `definition_check` exactly when
  brute force rejects them.
* **base_search end to end** on n = 11, 12, 16, 17 (P) and 33, 34 (N3), using a temporary ledger,
  plus a lane-split M3 search at n = 130.

Runtime is about 65 s single-threaded, 16 tests, all passing on 2026-09-23.

## Status labels

* Base certificates: `VERIFIED_FINITE_RESULT`. Each one is a verified cover, accepted by four
  checkers, two of them independent of this package: the Python and C verifiers in `verifiers/`.
  All 622 were later also accepted by the Rust verifier `verifiers/p05_verify_rs` (a third author;
  same-LLM caveat), and the 351 files of (H) were regenerated from scratch in a clean clone (audit
  A3, `results/P05/reproduction/`).
* INFEASIBLE entries: no P cover for n = 12–16 is a `VERIFIED_FINITE_RESULT`; the N3 and M3
  entries are `TWO_SOLVER_FINITE_RESULT` (CP-SAT and CaDiCaL agree). None is used in the proof.
* The lane lemma, the recursions and the threshold induction: `PROOF_DRAFT`. The argument is
  short and conventional. Five agent audits found no mathematical error, but it has not had
  independent human review.
* The "every n >= 17" statement is a **candidate theorem**: `PROOF_DRAFT` conditional on (H), a
  `VERIFIED_FINITE_RESULT`. Novelty: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, hence
  `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`; publication status: `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`. It must not be
  called `SOLVED`, and no priority or unconditional novelty is claimed. The prior-art status is in
  `research/P05_PROOF.md` §12; the remaining item is expert review.
