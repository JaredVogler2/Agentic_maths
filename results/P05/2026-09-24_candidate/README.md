# P05 discovery package, 2026-09-24: IRDCS with minimum modulus ≥ 3 for every n ≥ 17 (candidate theorem)

> **Superseded status (banner added 2026-09-26).** The headline status is now `EXPERT_REVIEW_READY`: a
> computer-assisted theorem whose only computational input is the verified finite lemma H351, with a Lean 4 formal
> proof (`lean/P05/`). See `research/P05_STATUS.md` and `research/P05_EXPERT_REVIEW_PACKET.md`. The "candidate
> theorem", "conditional on (H)" and `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM` wording below is historical. Not peer
> reviewed; not a public solved claim.

| item | label |
|---|---|
| **Main Theorem** (below) | **candidate theorem**: `PROOF_DRAFT`, conditional on (H) |
| **(H)**: 351 certificate files | `VERIFIED_FINITE_RESULT` |
| Stronger candidate (every modulus divisible by 3) | candidate theorem: `PROOF_DRAFT`, conditional on its 269 certificate files; `PARTIAL_PRIOR_ART` (§9) |
| Candidate characterisation (exactly n ≥ 98, n ≠ 108) | candidate characterisation; the non-existence side is a `TWO_SOLVER_FINITE_RESULT` |
| Novelty (updated 2026-09-25, §9) | Main Theorem: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, hence `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`. Stronger candidate: `PARTIAL_PRIOR_ART` |
| Publication status | `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM` |

Nothing here is `SOLVED`. No priority and no unconditional novelty is claimed. The argument was written and audited
by AI agents; **no human expert has reviewed it**.

Files in this package:

* `README.md`: this file;
* `note.md`: a short self-contained note with the full argument;
* `candidate.json`: construction summary, labels, and the manifest of the base certificates (SHA-256 and size of
  every file).

The full proof draft is `research/P05_PROOF.md`; §13 there is the audit trail.

---

## 1. Statement

**Definitions.** An *IRDCS of length n* (n ≥ 1) is a finite set of congruences x ≡ a_i (mod m_i) with the following
properties:

* the moduli m_i are pairwise distinct and m_i ≥ 2;
* every integer x with 1 ≤ x ≤ n satisfies exactly one of the congruences;
* every congruence is satisfied by at least two integers of [1, n].

After reducing each a_i into [1, m_i], this is a *cover* in the sense of `research/P05_PROOF.md` §1.

We write **P** for IRDCS in which every modulus is ≥ 3, **N3** for those in which no modulus is divisible by 3 (modulus
2 is allowed), and **M3** for those in which every modulus is divisible by 3.

**Reading of the question (assumptions made explicit).**

* "Minimum modulus ≥ 3" means that every modulus is ≥ 3.
* Exactness and the two-hit condition refer to [1, n] only. The classes need not be disjoint in ℤ.
* "Incongruent" means distinct moduli.

Audit A5 checked other readings of the definition of Myerson–Poon–Simpson (MPS). Those that are not automatic are
refuted by MPS's own existence claims (`research/P05_PROOF.md` §1).

**Main Theorem (candidate; MathOverflow Q2).** Assume (H). Then for every n ≥ 17 there is an IRDCS of length n whose
minimum modulus is ≥ 3. For every n ≥ 109 there is one in which every modulus is divisible by 3.

**(H).** Each of these 351 files lists a valid cover of the stated family and length:

* `results/P05/base/N3/n0041.json` … `n0081.json`, the N3 family, 41 ≤ a ≤ 81 (41 files);
* `results/P05/base/M3/n0109.json` … `n0326.json`, the M3 family, 109 ≤ n ≤ 326 (218 files);
* `results/P05/base/P/n0017.json` … `n0108.json`, the P family, 17 ≤ n ≤ 108 (92 files).

"Valid" is the finite definition, plus the family predicate, normalised residues 1 ≤ a ≤ m, and JSON fields `n`,
`family` and `min_hits` = 2 that match the file name and directory. Manifest SHA-256:
**`f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`** (§6).

**Stronger candidate (`research/P05_M3_THEOREM.md`).** An IRDCS with every modulus divisible by 3 exists for
98 ≤ n ≤ 107 and for every n ≥ 109. This uses 269 files: N3 41–81, M3 98–107 and M3 109–326. Its manifest is
`a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664`.

**Candidate characterisation.** For n ≥ 1, an IRDCS of length n with every modulus divisible by 3 exists if and only if
n ≥ 98 and n ≠ 108. The "only if" half is a `TWO_SOLVER_FINITE_RESULT` (§3).

**Corollary.** Assume (H) and the complete enumerations for n ≤ 24. Then, for n ≥ 1, an IRDCS of length n with minimum
modulus ≥ 3 exists if and only if n = 11 or n ≥ 17.

## 2. The construction

Lanes: ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1. Lifting: lift_{q,r}(C) = {(r + q(c − 1), qd) : (c, d) ∈ C}. The proof's
**fixed rule**, which is the canonical construction, is:

* N3(a) = base file for 41 ≤ a ≤ 81. For a ≥ 82: {(1, 2)} ∪ lift_{2,2}(N3(⌊a/2⌋)).
* M3(n) = base file for 109 ≤ n ≤ 326. For n ≥ 327:
  {(3, 3)} ∪ lift_{3,2}(N3(⌊(n + 1)/3⌋)) ∪ lift_{3,1}(M3(⌈n/3⌉)).
* P(n) = base file for 17 ≤ n ≤ 108, and M3(n) for n ≥ 109.

Moduli never collide. In the M3 step they are 3 (with v_3 = 1), then 3d for d from the N3 cover (v_3 = 1, ≥ 6), then
3d′ for d′ from the M3 cover (v_3 ≥ 2). In the N3 step they are 2 and 2d with d ≥ 2 and 3 ∤ d.

The covers have O(log² n) classes (fixed rule):

| n | 10^3 | 10^5 | 10^6 | 10^9 | 10^100 |
|---|---|---|---|---|---|
| classes | 61 | 184 | 255 | 495 | 37 722 |

`src/p05/construct.py` implements a different, **base-first** rule. It uses any verified base file on disk (N3 up to
100, M3 98–107 and 109–340) before recursing. Its covers are another valid instance of the same recursion, but they
differ: for example, 281 classes at n = 10^6.

## 3. What is proven and what is computed

| part | how established | label |
|---|---|---|
| Lane lemma, assembly lemma, valuation separation, the N3 and M3 steps, Theorems A and B, Main Theorem, size bound | proved by hand in `research/P05_PROOF.md` §2–§9; audited by A1 (independent proofs, exhaustive and z3 checks), A2 (thresholds, symbolic and brute force), A4 (independent rewrite) and A5 (hidden assumptions) | `PROOF_DRAFT` |
| (H), 351 files | three verifiers (C, Python, Rust by a third author) plus literal checkers with family predicates; regenerated from scratch in a clean clone with no hints (A3), accepted by four checkers | `VERIFIED_FINITE_RESULT` |
| M3/98–107 (for the stronger candidate) | accepted by the same verifiers, and by A4's two algorithms and the Rust verifier | `VERIFIED_FINITE_RESULT` |
| No IRDCS of any kind for 1 ≤ n ≤ 10 or 12 ≤ n ≤ 16 | four complete methods: brute force, CP-SAT solution enumeration, R2's C enumerator, CaDiCaL model count | `VERIFIED_FINITE_RESULT`; not used in the Main Theorem |
| M3(n) = ∅ for n ≤ 97 and n = 108 | CP-SAT and CaDiCaL (two encodings), Kissat for 108, a SAT-free lane-mask enumeration for n ≤ 97, a hand proof for n ≤ 49 | `TWO_SOLVER_FINITE_RESULT`; not used in the Main Theorem |
| N3(a) = ∅ for 11 ≤ a ≤ 33, a = 35, a = 40 | CP-SAT, CaDiCaL, and R1's complete C enumeration | `TWO_SOLVER_FINITE_RESULT`; not used in the Main Theorem |
| Constructed covers for finitely many n (§5) | direct verification | `VERIFIED_FINITE_RESULT` for those n; it does not replace the proof |

The proof uses computation **only** through (H). No INFEASIBLE, UNSAT or UNKNOWN outcome is used.

## 4. Exact commands

Run everything from the repository root, `/home/user/Agentic_maths`. The commands below were run for this package on
2026-09-24 unless marked otherwise.

```sh
# (H): manifest (expect f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b)
python3 - <<'EOF'
import hashlib
H = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [("P", n) for n in range(17, 109)]
h = hashlib.sha256()
for f, n in H:
    p = f"results/P05/base/{f}/n{n:04d}.json"
    h.update(f"{f}/n{n:04d}.json:{hashlib.sha256(open(p, 'rb').read()).hexdigest()}\n".encode())
print(h.hexdigest())
EOF

# (H): C and Python verifiers (result: 351/351 accepted by both)
gcc -O2 -Wall -Wextra -o /tmp/p05_verify verifiers/p05_verify.c
for a in $(seq 41 81); do f=results/P05/base/N3/n$(printf %04d $a).json
  /tmp/p05_verify --min-hits 2 --min-modulus 2 $f && python3 verifiers/p05_verify.py --min-hits 2 --min-modulus 2 $f; done
for n in $(seq 109 326) $(seq 17 108); do [ $n -ge 109 ] && F=M3 || F=P; f=results/P05/base/$F/n$(printf %04d $n).json
  /tmp/p05_verify --min-hits 2 --min-modulus 3 $f && python3 verifiers/p05_verify.py --min-hits 2 --min-modulus 3 $f; done

# (H): Rust verifier with family predicates, file names and normalisation (result: 41 + 218 + 92 ACCEPT)
(cd verifiers/p05_verify_rs && CARGO_TARGET_DIR=/tmp/p05rs cargo build --release --offline)
V=/tmp/p05rs/release/p05_verify_rs; O="--path-check --family-check --require-normalized"
$V --min-modulus 2 $O results/P05/base/N3/n00{41..81}.json
$V --min-modulus 3 $O results/P05/base/M3/n0{109..326}.json
$V --min-modulus 3 $O results/P05/base/P/n00{17..99}.json results/P05/base/P/n0{100..108}.json

# the proof's fixed rule, clean-room implementation (every n in [17, 2000]; ALL_OK true, exit 0, 3 s;
# the default --hi 20000 and R3's --hi 30000 runs also passed)
python3 tests/p05/cleanroom_construct.py --hi 2000 --nrandom 10 --out /tmp/p05_cleanroom

# the repository's base-first rule, every n <= 10^5 with both verifiers (about 220 s; not re-run today)
bash results/P05/verification/run_all.sh /tmp/p05_mass

# test suites (results in section 7)
python3 tests/p05/test_verifiers.py --quick
python3 tests/p05/test_construct.py
python3 tests/p05/audit_lemmas.py --quick; python3 tests/p05/audit_thresholds.py --quick; python3 tests/p05/audit_hidden.py --quick

# regenerate (H) from scratch, no hints (audit A3; about 1.2 h wall with 2 workers; not re-run today). Use a scratch
# --base-dir and --ledger so that the committed files and the ledger are not touched.
python3 -m src.p05.base_search --family P  --range 17 108  --time-limit 120 --workers 2 --seed 0 --ledger /tmp/regen/ledger.jsonl --base-dir /tmp/regen/base
python3 -m src.p05.base_search --family N3 --range 41 81   --time-limit 120 --workers 2 --seed 0 --ledger /tmp/regen/ledger.jsonl --base-dir /tmp/regen/base
python3 -m src.p05.base_search --family M3 --range 109 286 --time-limit 120 --workers 2 --seed 0 --ledger /tmp/regen/ledger.jsonl --base-dir /tmp/regen/base
python3 -m src.p05.base_search --family M3 --n <every n in 109..326 still missing> --method lanesplit --time-limit 120 --workers 2 --seed 0 --ledger /tmp/regen/ledger.jsonl --base-dir /tmp/regen/base

# non-existence side results, re-run on 2026-09-24 (scripts in the appendix; results appended to the ledger)
gcc -O2 -Wall -o enum_x enum_x.c; gcc -O2 -Wall -o enum_small enum_small.c
for n in $(seq 1 16); do ./enum_x $n 3 2; ./enum_x $n 2 2; done   # count=0 except n = 11 (count=2)
python3 sat_count.py 3 16                                           # 0 models except n = 11 (2), for M = 2 and M = 3
python3 sat_family.py N3 3 40                                       # UNSAT except a = 34, 36..39
./enum_small 11 40 2 1                                              # covers=0 except a = 34, 36..39 (24 min)
gcc -O2 -march=native -o irdcs_enum irdcs_enum.c
for L in $(seq 11 40); do ./irdcs_enum $L > L$L.txt; done           # all IRDCS modulus sets; N3 sets only at 34, 36..39
python3 sat_family.py M3 3 108                                      # UNSAT for 3..97 and 108; SAT for 98..107 (646 s)
```

## 5. Explored domain

* **Base searches** (`results/P05/ledger.jsonl`, OR-Tools CP-SAT 9.15.6755, 2 workers):
  * P, n = 11–330: SAT at 11 and 17–330; INFEASIBLE at 12–16.
  * N3, a = 11–100: SAT at 34, 36–39 and 41–100; INFEASIBLE at 11–33, 35 and 40.
  * M3, exact model, n = 17–286: SAT at 98–107, 109–278, 283 and 285; INFEASIBLE at 17–97 and 108; UNKNOWN (120 s) at
    279–282, 284 and 286.
  * M3, lane-split search, n = 279–282, 284 and 286–340: all SAT.
  * In total there are 622 certificate files on disk, and all are verified. Only the 351 files of (H) are used.
* **Constructed covers checked against the definition.**
  * Base-first rule: every n ∈ [17, 10^5], and n = 10^6, 10^7, 5·10^7 and 10^8.
  * Fixed rule: every n ∈ [17, 60 000] (proof writer), every n ∈ [17, 30 000] (clean room, C and Rust verifiers),
    [98, 107] ∪ [109, 30 000] plus spot values up to 10^7 + 1 (A4), and every n ≤ 1000 literally plus 238 random and
    boundary n up to 10^6 (A5).
* **The case split.** For every n ∈ [17, 10^7], and for 2000 random n up to 10^100, the recursion requests only files
  of (H), never goes below 41 or 109, and uses every file of (H) (A2, A5).
* **The lemmas.** A1 checked the lane lemma exhaustively (9.7 million tuples, q ≤ 12, n ≤ 300; in C up to n ≤ 500)
  and proved it with z3 for q = 2, q = 3 and symbolic q. A1 also checked Propositions 4.1 and 4.2 for every lane
  assignment.
* **Enumerations.** Every IRDCS of length ≤ 33 was enumerated twice (A4 and R2; the counts agree with OEIS A123298).
  Every cover of length ≤ 24 was enumerated for the other readings of the definition (A5). There is no system that is
  disjoint in ℤ for n ≤ 60.

## 6. Environment and hashes

**Environment.**

* Software: Python 3.11.15, numpy 2.4.6, OR-Tools 9.15.6755, python-sat 1.9.dev15 (CaDiCaL 1.5.3 / 1.9.5, Kissat
  4.0.4), gcc 13.3.0 (Ubuntu 13.3.0-6ubuntu2~24.04.1), rustc and cargo 1.94.1.
* Hardware: Linux 6.18.44, 4 shared CPUs (Intel Xeon).
* Repository: branch `claude/optimistic-euler-em45dv`, HEAD `aba814b2a4d53728496823269b8d63d3e8489fa4` when this
  package was made, plus this package's uncommitted edits.

**Manifests** (text of lines `FAM/nNNNN.json:<sha256 of the file>` + `\n`, in the stated order):

| set | order | SHA-256 |
|---|---|---|
| **(H), 351 files** | N3 41..81, M3 109..326, P 17..108 | **`f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`** |
| M3 statement, n ≥ 109 part (259 files) | N3 41..81, M3 109..326 | `b3ffefdee99323a39a031a1705a7d24c48afd01a4e45bfa22b8a086a278ccca8` |
| M3 statement, all 269 files | N3 41..81, M3 98..107, M3 109..326 | `a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664` |
| A3's regenerated (H) (a different valid set) | as for (H) | `0667eee2ad99527676021eade30333082cc324ddf08062583396c2ad5df0052b` |

The SHA-256 of each file is in `candidate.json` (`base_set_manifest.H_files` and `M3_98_107_files`).

**Key files at packaging time:**

| file | SHA-256 | what |
|---|---|---|
| `results/P05/2026-09-24_candidate/note.md` | `42aeda62607178e4e74f76add1f60bc76a4e38eb9eccf9c6bc94294d6b5fd4cb` | this package: the note |
| `results/P05/2026-09-24_candidate/candidate.json` | `c17a7a40709fa21825781a521d0b04ec0d298d9a9c2f2dade0a3556f304d9131` | this package: construction summary and base-set manifest |
| `research/P05_PROOF.md` | `649f0abc307f9cbc33941203b0c312e66b3c81dc91d7f9851025f42d305d5503` | proof draft, revised 2026-09-24 (audited version: 64cd04aa…d344) |
| `research/P05_M3_THEOREM.md` | `b5d5604f7c9c203980895f82e834b452b064eff05ea0c7306dd700464cc33f6b` | stronger statement (audit A4), with audit-driven fixes |
| `research/P05_STATUS.md` | `c643f3c96f90334805625ef2e8dbca4c24e7b2225d0b6b830f08a800408dc72e` | status |
| `research/P05_AUDIT_LEMMAS.md` | `8d415e942346bd9b5066da1d32759902f8a98195e5a33c0181bbc1a0ec696c9d` | audit A1 |
| `research/P05_AUDIT_THRESHOLDS.md` | `e7633a013f4746978b2caf541130d7898faf019c40b8498f4124df4e52d95a99` | audit A2 |
| `research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md` | `b837b4c0c9231e17e6e6d5d21689ca877ef23114304e4f57389d9fcaa8f78266` | audit A5 |
| `results/P05/reproduction/README.md` | `ae47467ecda3943df710aad9e0f65f923e64c1242d746d814f3edb9e3fdfba51` | audit A3 |
| `results/P05/reproduction/regenerated_H.jsonl` | `804388221b70515ab897d939ece53e53e1c22c76f32f90dd0e7f294a95cd35b8` | audit A3: the regenerated (H) |
| `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md` | `1031d8b04b3361215f4f558ba8eb1af34bddac25fefd77e8c3be91cf8b952be9` | prior-art audit |
| `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md` | `97d73fab89decb1f6aae92501a326de2a4d8a49fb19b8dde1f6fc1d9df34c851` | prior-art snippets |
| `results/P05/ledger.jsonl` | `0972216403b03886cdb84e4df239e3669ed8dbc02b353ee09e5c637a9678de93` | search ledger, after the 112 appended lines |
| `results/P05/verification/base_manifest.sha256` | `5ec3d957886c575122f355566b72b69a564194905e088e9d0e759ff98b3b7b07` | sha256sum of all 622 base files |
| `verifiers/p05_verify.py` | `73c22ab2a56b47bf9fb6ac25c205179649d359abe388cf071401c0b82b24b2fc` | Python verifier |
| `verifiers/p05_verify.c` | `0ea30a3a7de572ba9ca481fe86429b5dfe7fd9bed653f1b0c6df8d881a0db5fa` | C verifier |
| `verifiers/p05_verify_rs/src/main.rs` | `8dd1da5cf35eee1159cce57f3e6d2a61d247e44650a6175fde4858490597f3a1` | Rust verifier (third author) |
| `src/p05/construct.py` | `c386dbfd56c98922adb641cee1f2529c26f8e58e621c0e1886655ac500cb393c` | construction, base-first rule |
| `src/p05/base_search.py` | `627c9fd48b81f87564b5d2e33aa4f5df55bd712214c5ae23c5e8d1a8d8e7c802` | certificate search |
| `src/p05/families.py` | `4e9e474c467f3c10395f623ef9df0732e4439aba3d1ccd60ba1c0fe28a31988f` | family predicates and checkers |
| `tests/p05/cleanroom_construct.py` | `5a0dc21f41cd621202882cf11f60a6d036dec7be8f5e25ed284b2517a232d9d6` | clean-room fixed-rule construction (R3-6 fix applied) |
| `tests/p05/test_verifiers.py` | `773d03d88ca1f262fb4fa96bb4190be1db4180be197f5891a4bdbe8ec2ffba92` | verifier tests |
| `tests/p05/test_construct.py` | `f09a6b959f5ed442a39e0549ac1d5a2dd1e97c520a8f6118f4a1cfa376f6b922` | construction tests |

The SHA-256 of this README is not listed here, because it would change the README.

**Revised after packaging (2026-09-25).** The prior-art labels were updated after the primary-source audit
`research/PRIOR_ART_AUDIT_2026-09-25.md` (§9). The files changed were:
* this README, `note.md`, and the `labels` and `documents` entries of `candidate.json`;
* `research/P05_PROOF.md`, `research/P05_M3_THEOREM.md`, `research/P05_STATUS.md` and `research/P05_PAPER_DRAFT.md`;
* `src/p05/README.md`;
* a dated update note at the top of `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md` and of
  `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`, a re-check line in
  `research/P05_CONGRUENCE_COVER_MIN_MODULUS/README.md`, and a pointer to the current label in
  `results/P05/verification/README.md` and `results/P05/reproduction/README.md`.

No certificate, manifest or mathematical statement changed. The hashes in the table above are those at packaging time.

## 7. Test results (2026-09-24, this package)

| command | result |
|---|---|
| `python3 tests/p05/test_verifiers.py --quick` | 23 tests, OK (12.3 s; final run 23:46 UTC) |
| `python3 tests/p05/test_construct.py` | 16 tests, OK (49.0 s; final run 23:46 UTC) |
| `python3 tests/p05/audit_lemmas.py --quick` | 20 tests, OK (29.9 s) |
| `python3 tests/p05/audit_thresholds.py --quick` | 158 checks, 0 failed (7.2 s) |
| `python3 tests/p05/audit_hidden.py --quick` | 36 checks, 0 failed (7.3 s) |
| `python3 tests/p05/cleanroom_construct.py --hi 2000 --nrandom 10` | ALL_OK, exit 0 (3.1 s); N3 range [41, 2000] checked, 1960/1960 accepted by the C verifier |
| `python3 tests/p05/cleanroom_construct.py --hi 30 --nrandom 2` (the R3-6 fix) | ALL_OK, exit 0; the empty N3 range is reported as `"skipped": true` |
| C and Python verifiers on the 351 files of (H) | 351/351 accepted by both |
| Rust verifier with `--path-check --family-check --require-normalized` | 41 + 218 + 92 ACCEPT, 0 REJECT |
| (H) manifest recomputed | `f0768e6c…6f8b`, equal to `research/P05_PROOF.md` §11.2 |
| non-existence re-runs (§4) | as expected: see the 112 ledger lines with `record_type` `reproduction_and_relabel_2026-09-24` |


## 8. Failure modes and caveats

1. **Conditional on (H).** The theorem is only as good as the 351 certificates. They were checked by several
   programs in three languages and regenerated from scratch, but **all checkers were written by instances of the same
   LLM**. A software-free check means checking 351 covers by hand (n ≤ 326, at most 58 classes each).
2. **No human review; no formalisation.** Five agent audits are not a substitute for a human referee. After the
   audits, the proof text was revised with sentence-level fixes. The audits read the earlier version (SHA-256
   `64cd04aa…d344`), so the revision itself should be re-read by a human.
3. **Reading of the question.** If Q2 intended "minimum modulus ≥ 3" differently, or intended exactness in ℤ, the
   theorem does not apply. The two alternative readings that are not automatic are refuted as MPS's definition by
   MPS's own existence results (audit A5).
4. **Non-existence side.** The characterisation's "only if" half rests on SAT/CP solvers and enumerations, with no
   checked proof certificate in the repository. An unmerged re-run of audit A4 reports DRAT proofs checked by drat-trim
   (scratch only; not reviewed). This side is not used in the Main Theorem.
5. **Which construction.** The proof's fixed rule and `src/p05`'s base-first rule give different covers. Class counts
   quoted without qualification refer to the fixed rule.
6. **Bases.** The base ranges are sufficient, not minimal: 349 files suffice with the fixed lanes, and 348 with a free
   lane choice. The certificates are not canonical; A3's regeneration found different valid certificates for 156 of
   the 351 lengths.
7. **Huge n.** For very large n, for example 10^100, correctness of the cover rests on the proof, not on a direct
   check.

## 9. Prior-art status

* **Web audit, 2026-09-23** (`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`). It read an accessible copy of MPS
  2009 and the full text of Emanuel 2012 (odd IRDCS for 83 ≤ n ≤ 101). For Emanuel's 2011 thesis it saw only metadata
  (chapters on minimum hits ≥ 3, large minimum modulus with an example of minimum modulus 50, and odd moduli). It also
  saw OEIS A123298 and the 2026 divisible-by-4 construction (lane lifting mod 4, n = 344), which it lists as
  methodological prior art. Result: no statement of the Main Theorem was found. Its labels:
  `NO_MATCH_FOUND_IN_TARGETED_WEB_AUDIT_2026-09-23`, `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`,
  `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`.
* **Search snippets, 2026-09-24** (`research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`; `research/P05_M3_THEOREM.md` §8,
  with 18 queries). Nothing matched the all-n statements. The MathOverflow page did not surface.
* **New caveat (2026-09-24).** The divisible-by-4 repository's README, `PROVENANCE.md` and note generator
  `build_note.py` were re-read today. Their SHA-256 values are `d3f33abc…fa53a26`, `4bb90f87…1b11b3` and
  `cefd483b…d5f880`. The note, generated with OpenAI Codex, says that MPS "asked whether, for every positive integer
  k, an IRDCS exists whose moduli are all divisible by k. Their paper records the cases k = 2 and k = 3." This is
  **secondhand** and was not checked against MPS 2009; the 2026-09-23 audit, which read an accessible copy of MPS
  2009, does not mention such a question. If the note is accurate, the existence of *some* IRDCS with all moduli
  divisible by 3 is prior art. The all-n form, the thresholds 98 and 108, and the characterisation were not seen in
  any source. An unmerged re-run of audit A4 proposed the label `NOVELTY_UNRESOLVED_PARTIAL_PRIOR_ART` for the
  divisible-by-3 statement. This package keeps the label prescribed for the whole P05 package, with this caveat
  attached. The caveat is flagged for a decision.
* **Resolution (2026-09-25; `research/PRIOR_ART_AUDIT_2026-09-25.md`).** With web access, the repository-review session
  read MPS 2009 (authors' preprint) and MPS, IWOCA 2007, in full, the relevant chapters of Emanuel's 2011 thesis, and
  the current MathOverflow page, and queried citation indexes. It found:
  * **the caveat was accurate.** MPS 2009 Open Problem (3) (= MPS 2007 Open Problem (5)) lifts two IRDCS of length 43
    with disjoint modulus sets to two lanes mod 3 and adds S(3, 0). This gives an IRDCS of length 129 with every modulus
    divisible by 3. Emanuel's thesis (§2.4.0.1) gives one of length 99. The stronger candidate is therefore
    **`PARTIAL_PRIOR_ART`**: existence at particular lengths and the one-step construction are known, while the all-n form,
    the thresholds 98 and 108 and the characterisation appear in no source read;
  * **the Main Theorem appears in no source read**: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`. MPS reach every n ≥ 17 only by
    doubling, which uses modulus 2. Q2 is still open on MathOverflow (answer last edited 2026-08-17);
  * **a side result.** For every n ≥ 327 the fixed-rule cover contains the consecutive moduli 9, 6, 3. This answers a
    question of Emanuel's thesis (§2.4.0.2); it is a `PROOF_DRAFT` conditional on (H).
* **Required before any public claim** (updated 2026-09-25):
  1. to 4. done (MPS 2009 and 2007, the MathOverflow answer, Emanuel's thesis, citation indexes). MathSciNet, zbMATH and
     Google Scholar were not queried;
  5. obtain expert review and contact a subject expert. **This is the remaining item.**

## 10. Open minor issues

* **A4-3.** No checked DRAT/LRAT proof for the non-existence side is in the repository (see §8, item 4).
* **A2-2 (optional part, declined).** (H) was not restated with 349 or 348 files. The hashed 351-file set is what
  was verified.
* **A2-5.** No change: this finding concerns the audit request, not a claim in the proof.
* **Appendix scripts.** The appendix scripts of `research/P05_PROOF.md` are kept verbatim. They describe the checks
  as run on 2026-09-23.
* **Conservative closure criteria in `src/p05`.** `src/p05/construct.py`'s `infinite_thresholds()` still uses the
  criteria [L, 2L] and [K, 3K − 1]. The code is unchanged; `src/p05/README.md` documents this.
* **Scripts outside the repository.** The reviewer scripts used for the non-existence re-runs live in scratch; they
  are reproduced verbatim below.
* **Novelty label for the divisible-by-3 statement.** Decided on 2026-09-25 from the primary sources:
  `PARTIAL_PRIOR_ART` (§9).

## Appendix: scripts of the 2026-09-24 non-existence re-runs (verbatim)

These are byte-identical copies of reviewer R2's `r2/sat_family.py`, `r2/sat_count.py` and `r2/enum_x.c`, and of
reviewer R1's `r1/enum_small.c`. Both reviewers wrote them from the definition, independently of `src/p05`. The fifth
program, `irdcs_enum.c`, comes from the unmerged re-run of audit A4 (scratch `a4/run3/`); it was used only as a
second enumeration for the N3 lines of the ledger. An N3 modulus set is a line of its output (a bitmask, bit m for
modulus m) with no bit at a multiple of 3.

### `sat_family.py` (SHA-256 `856922c515a5bf4d1dca2f0f33ee84b8e93ca496329d251639e52bdfb4b3645c`)

```python
# R2: existence of family-restricted covers by SAT (pysat), residue encoding; independent of src/p05.
import sys, itertools, json, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

def exists(n, allowed, solver="cadical153"):
    var, cls = {}, {}
    for m in range(2, n + 1):
        if not allowed(m): continue
        for a in range(m):
            S = [x for x in range(1, n + 1) if x % m == a]
            if len(S) >= 2:
                var[(a, m)] = len(var) + 1; cls[(a, m)] = S
    top = len(var)
    clauses = []
    for x in range(1, n + 1):
        lits = [v for k, v in var.items() if x in cls[k]]
        if not lits: return False, None
        enc = CardEnc.equals(lits=lits, bound=1, top_id=top, encoding=EncType.seqcounter)
        top = max(top, enc.nv); clauses += enc.clauses
    bym = {}
    for (a, m), v in var.items(): bym.setdefault(m, []).append(v)
    for m, vs in bym.items():
        if len(vs) > 1:
            enc = CardEnc.atmost(lits=vs, bound=1, top_id=top, encoding=EncType.seqcounter)
            top = max(top, enc.nv); clauses += enc.clauses
    inv = {v: k for k, v in var.items()}
    with Solver(name=solver, bootstrap_with=clauses) as s:
        if not s.solve(): return False, None
        sol = sorted(inv[l] for l in s.get_model() if l > 0 and l in inv)
    # literal re-check
    for x in range(1, n + 1): assert sum(1 for a, m in sol if x % m == a) == 1
    assert len({m for a, m in sol}) == len(sol) and all(allowed(m) for a, m in sol)
    return True, sol

if __name__ == "__main__":
    fam, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    allowed = {"M3": lambda m: m % 3 == 0, "N3": lambda m: m % 3 != 0, "P": lambda m: m >= 3}[fam]
    for n in range(lo, hi + 1):
        t = time.time(); ok, sol = exists(n, allowed)
        print(json.dumps({"fam": fam, "n": n, "sat": ok, "sec": round(time.time() - t, 2)}), flush=True)
```

### `sat_count.py` (SHA-256 `75c1a595c427c98c723018bafb8f80ae433c3d370ed13241a878ab7d5f6b87f4`)

```python
# R2 second, algorithmically different method: SAT (pysat/CaDiCaL) with a residue-based encoding.
# Variable y[(a,m)] for 0 <= a < m, m in [M, n], class {x in [1,n]: x % m == a} with >= H elements.
# Constraints: each x in exactly one selected class (at-least-one clause + pairwise at-most-one),
# at most one selected residue per modulus (pairwise). Count all models by blocking clauses.
import sys, itertools
from pysat.solvers import Solver

def count(n, M, H, limit=10**6, solver="cadical153"):
    var = {}
    cls = {}
    for m in range(max(M, 1), n + 1):
        for a in range(m):
            S = [x for x in range(1, n + 1) if x % m == a]
            if len(S) >= H:
                var[(a, m)] = len(var) + 1
                cls[(a, m)] = S
    clauses = []
    for x in range(1, n + 1):
        lits = [v for k, v in var.items() if x in cls[k]]
        if not lits:
            return 0, []
        clauses.append(lits)
        clauses += [[-p, -q] for p, q in itertools.combinations(lits, 2)]
    bym = {}
    for (a, m), v in var.items():
        bym.setdefault(m, []).append(v)
    for m, vs in bym.items():
        clauses += [[-p, -q] for p, q in itertools.combinations(vs, 2)]
    inv = {v: k for k, v in var.items()}
    sols = []
    with Solver(name=solver, bootstrap_with=clauses) as s:
        while s.solve():
            mdl = s.get_model()
            pos = [l for l in mdl if l > 0 and l in inv]
            sols.append(sorted(inv[l] for l in pos))
            s.add_clause([-l for l in pos])
            if len(sols) >= limit:
                break
    return len(sols), sols

if __name__ == "__main__":
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for M in (2, 3):
        row = []
        for n in range(lo, hi + 1):
            c, sols = count(n, M, 2)
            # re-verify every model literally
            for sol in sols:
                ms = [m for a, m in sol]
                assert len(set(ms)) == len(ms) and min(ms) >= M
                for x in range(1, n + 1):
                    assert sum(1 for a, m in sol if x % m == a) == 1
                for a, m in sol:
                    assert sum(1 for x in range(1, n + 1) if x % m == a) >= 2
            row.append((n, c))
        print("M=%d" % M, row, flush=True)
```

### `enum_x.c` (SHA-256 `f730ae82820dde673373c8bc84cb033e938e867aa996ed28694f6bd7a16a5713`)

```c
/* R2 independent enumerator (written from the definition only).
 * Counts all covers of [1,n]: sets of congruence classes (a mod m) with
 * pairwise distinct moduli m >= M, every x in [1,n] in exactly one class,
 * every class containing >= H points of [1,n].
 * Branching: smallest uncovered x. The class containing x must have x as its
 * least element in [1,n] (any smaller member would already be covered by a
 * different class, contradicting exactness), so the class is x, x+m, x+2m, ...
 * Each cover is generated exactly once (classes are determined by (least member, m)).
 * usage: enum_x n M H [print]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static int n, M, H, PRINT;
static long long count;
static int stk_a[128], stk_m[128], depth;

static void rec(uint64_t covered, uint64_t usedm) {
    uint64_t full = (n == 64) ? ~0ULL : ((1ULL << n) - 1);
    if (covered == full) {
        count++;
        if (PRINT) {
            printf("[");
            for (int i = 0; i < depth; i++) printf("%s[%d,%d]", i ? "," : "", stk_a[i], stk_m[i]);
            printf("]\n");
        }
        return;
    }
    int x = 1;
    while (covered & (1ULL << (x - 1))) x++;
    for (int m = (M > x ? M : x); x + (H - 1) * m <= n; m++) {  /* m >= x: else x-m >= 1 is in the class */
        if (usedm & (1ULL << m)) continue;
        uint64_t cls = 0;
        int ok = 1;
        for (int y = x; y <= n; y += m) {
            if (covered & (1ULL << (y - 1))) { ok = 0; break; }
            cls |= 1ULL << (y - 1);
        }
        if (!ok) continue;
        stk_a[depth] = x; stk_m[depth] = m; depth++;
        rec(covered | cls, usedm | (1ULL << m));
        depth--;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage\n"); return 2; }
    n = atoi(argv[1]); M = atoi(argv[2]); H = atoi(argv[3]);
    PRINT = argc > 4;
    if (n < 1 || n > 63 || M < 1 || H < 1) { fprintf(stderr, "range\n"); return 2; }
    count = 0; depth = 0;
    rec(0, 0);
    if (!PRINT) printf("n=%d M=%d H=%d count=%lld\n", n, M, H, count);
    return 0;
}
```

### `enum_small.c` (SHA-256 `7bf3896a34d84550649314c5ea10e2a9889fda11173deb818b010cb16768007a`)

```c
/* R1: count covers of [1,n] (distinct moduli >= M, every class >= 2 hits, exact) by least-uncovered branching. */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long u64;
static int n, M; static long long count; static int used[64];
static int pred_ok(int m, int fam){ /* fam 0: any; 1: N3 (3!|m); 2: M3 (3|m) */
  return fam==0 || (fam==1 && m%3) || (fam==2 && m%3==0); }
static int fam;
static void dfs(u64 cov){
  if (cov == ((n==64)?~0ULL:((1ULL<<n)-1))) { count++; return; }
  int x = __builtin_ctzll(~cov) + 1; /* least uncovered, 1-based */
  for (int m = (M > x ? M : x); x + m <= n; m++) { /* class through x has least member x iff m >= x */
    if (used[m] || !pred_ok(m,fam)) continue;
    u64 pts = 0; int ok = 1;
    for (int y = x; y <= n; y += m) { u64 b = 1ULL<<(y-1); if (cov & b) { ok = 0; break; } pts |= b; }
    if (!ok) continue;
    used[m] = 1; dfs(cov | pts); used[m] = 0;
  }
}
int main(int argc, char **argv){
  int lo = atoi(argv[1]), hi = atoi(argv[2]); M = atoi(argv[3]); fam = argc>4 ? atoi(argv[4]) : 0;
  for (n = lo; n <= hi; n++){ count = 0; dfs(0); printf("n=%d M=%d fam=%d covers=%lld\n", n, M, fam, count); fflush(stdout);}
  return 0;
}
```

### `irdcs_enum.c` (SHA-256 `71cc4a9a89429008624d8e7a8205cf79a13dff5ecd8b24d1cb9c8074b65047fc`)

```c
/* A4 (run 3): exhaustive enumeration of all IRDCS of length L (L <= 62), written from the definition only.
 *
 * IRDCS of length L = set of classes (s, m), m >= 2, 1 <= s <= m (s = least positive member), pairwise distinct
 * moduli, whose traces T(s,m) = {s, s+m, ...} ∩ [1,L] partition [1,L], every trace having >= 2 points
 * (equivalently s + m <= L).  So an IRDCS is exactly an exact cover of the points 1..L by "options" (admissible
 * classes), in which every modulus is used at most once.
 *
 * Search (Knuth's Algorithm X, bitmask form): at every node pick the uncovered point with the fewest compatible
 * options (an option is compatible if its trace avoids the covered points and its modulus is unused); branch on
 * each of them.  Each exact cover is produced exactly once (standard for Algorithm X: the options through the
 * chosen point are pairwise distinct and each solution contains exactly one of them).
 *
 * Output: stderr "L=.. count=.. distinct_modulus_sets=.. nodes=.."; stdout: the distinct modulus sets as
 * decimal bitmasks (bit m <-> modulus m), sorted ascending, one per line.
 * usage: irdcs_enum L > sets_L.txt
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define MAXO 4096
static int L;
static int nopt;
static uint64_t opt_pts[MAXO];      /* bit (y-1) set iff y in the trace */
static int opt_m[MAXO];
static int *through[64];            /* options containing point y */
static int nthrough[64];
static long long count, nodes;

static uint64_t *tab; static size_t tabcap, tabn;
static void insert(uint64_t k);
static void grow(void) {
    size_t oc = tabcap; uint64_t *ot = tab;
    tabcap *= 2; tab = calloc(tabcap, sizeof *tab); tabn = 0;
    if (!tab) { fprintf(stderr, "oom\n"); exit(3); }
    for (size_t i = 0; i < oc; i++) if (ot[i]) insert(ot[i]);
    free(ot);
}
static void insert(uint64_t k) {
    size_t h = (size_t)((k * 0x9E3779B97F4A7C15ULL) >> 17) & (tabcap - 1);
    while (tab[h]) { if (tab[h] == k) return; h = (h + 1) & (tabcap - 1); }
    tab[h] = k; tabn++;
    if (tabn * 2 > tabcap) grow();
}

static void search(uint64_t covered, uint64_t used, uint64_t full) {
    nodes++;
    if (covered == full) { count++; insert(used); return; }
    int best = -1, bestc = 1 << 30;
    uint64_t unc = full & ~covered;
    while (unc) {
        int y = __builtin_ctzll(unc) + 1; unc &= unc - 1;
        int c = 0;
        for (int i = 0; i < nthrough[y]; i++) {
            int o = through[y][i];
            if (!(opt_pts[o] & covered) && !((used >> opt_m[o]) & 1)) { if (++c >= bestc) break; }
        }
        if (c < bestc) { bestc = c; best = y; if (c == 0) return; }
    }
    for (int i = 0; i < nthrough[best]; i++) {
        int o = through[best][i];
        if (!(opt_pts[o] & covered) && !((used >> opt_m[o]) & 1))
            search(covered | opt_pts[o], used | (1ULL << opt_m[o]), full);
    }
}

static int cmp(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b; return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    L = atoi(argv[1]);
    if (L < 1 || L > 62) return 2;
    for (int m = 2; m < L; m++)
        for (int s = 1; s <= m && s + m <= L; s++) {
            if (nopt >= MAXO) { fprintf(stderr, "too many options\n"); return 3; }
            uint64_t p = 0;
            for (int y = s; y <= L; y += m) p |= 1ULL << (y - 1);
            opt_pts[nopt] = p; opt_m[nopt] = m; nopt++;
        }
    for (int y = 1; y <= L; y++) {
        through[y] = malloc(sizeof(int) * (nopt + 1)); nthrough[y] = 0;
        for (int o = 0; o < nopt; o++) if ((opt_pts[o] >> (y - 1)) & 1) through[y][nthrough[y]++] = o;
    }
    tabcap = 1 << 16; tab = calloc(tabcap, sizeof *tab);
    uint64_t full = (1ULL << L) - 1;
    search(0, 0, full);
    uint64_t *arr = malloc((tabn + 1) * sizeof *arr); size_t k = 0;
    for (size_t i = 0; i < tabcap; i++) if (tab[i]) arr[k++] = tab[i];
    qsort(arr, k, sizeof *arr, cmp);
    for (size_t i = 0; i < k; i++) printf("%llu\n", (unsigned long long)arr[i]);
    fprintf(stderr, "L=%d options=%d count=%lld distinct_modulus_sets=%zu nodes=%lld\n", L, nopt, count, k, nodes);
    return 0;
}
```
