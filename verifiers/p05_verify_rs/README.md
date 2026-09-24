# p05_verify_rs: a third, independent verifier for P05 certificates (Rust)

Reviewer R3 wrote this verifier from the definition below. R3 did **not** read
`verifiers/p05_verify.{py,c}`, `src/p05/*.py`, `tests/p05/*.py` or `results/P05/verification/*`.
It has no external crates: the JSON parser, SHA-256 and all arithmetic are in `src/main.rs`.
It is written in a different language from the other P05 checkers and shares no code with them.
One caveat: it was written by another instance of the same LLM, so what is independent is the
code and the algorithms, not the underlying model.

## Definition checked

A certificate is a JSON object `{"n": int, "classes": [[a, m], ...], "family"?: "P"|"N3"|"M3", ...}`.
Other keys, such as `note` or `min_hits`, must be valid JSON but are otherwise ignored.
The verifier prints **ACCEPT** if and only if all of the following hold:

1. every modulus `m >= --min-modulus` (default 2);
2. the moduli are pairwise distinct;
3. every `x` in `[1, n]` satisfies `x ≡ a (mod m)` for exactly one class;
4. every class is satisfied by at least `--min-hits` elements of `[1, n]` (default 2).

Optional checks:

| flag | what it adds |
|---|---|
| `--family-check` | the `family` field must be present, and its predicate must hold for every modulus. `P`: `m >= 3`. `N3`: `3 ∤ m`. `M3`: `3 \| m`. |
| `--expect-family F` | enforces F's predicate. If a `family` field is present, it must equal F. Use this for streams that have no family field. |
| `--path-check` | for a file named `nNNNN.json`, the json `n` must equal NNNN. If the parent directory is `P`, `N3` or `M3`, the json `family` must equal it. |
| `--expect-n N` | the json `n` must equal N. |
| `--require-normalized` | rejects residues outside `1 <= a <= m`. Without it, any integer `a` is accepted and means the class `a mod m` (Euclidean reduction). |

The input is **MALFORMED** in any of these cases:

* it is not strict RFC 8259 JSON: trailing commas, comments, leading zeros, trailing data and invalid UTF-8 are all rejected;
* it has a duplicate key;
* `n` is not a positive integer literal;
* `classes` is not an array of 2-element integer arrays. Note that `17.0`, `true` and `"17"` are not integers;
* `family` has an unknown value;
* an integer has magnitude `> 2^62`.

Every value is checked with exact `i64`/`u64`/`i128`/`u128` arithmetic. The release build also
has `overflow-checks = true`.

Condition 3 is decided by up to three algorithms, and every algorithm that runs must agree. If
they disagree, the result is `INTERNAL_ERROR` (exit 3).

| method | runs when | idea |
|---|---|---|
| `array` | `n <= --array-max` (4e8) | mark every hit in a byte array; the per-class hit counts must equal the arithmetic ones |
| `crt` | `k <= --pairwise-max` (20000) | `Σ h(a,m) == n` and no two classes meet inside `[1,n]`. For each pair, compute the least common element exactly by CRT (`lcm <= 2^124`). The cost does not depend on n. |
| `literal` | `n <= --literal-max` (5000) and `n·k <= 5e7` | for each x, count the classes with `x mod m == a mod m` |

Exit status: 0 = all ACCEPT; 1 = some REJECT; 2 = some MALFORMED / CANNOT_VERIFY, or a usage error;
3 = INTERNAL_ERROR. Every output line carries the SHA-256 of the exact bytes checked, either the
file or the JSONL line. `--jsonl` treats each non-blank line as one certificate; `--path-check`
does not apply in that mode.

## Build and test

```sh
cd verifiers/p05_verify_rs
CARGO_TARGET_DIR=/tmp/p05rs cargo build --release     # rustc 1.94.1, no dependencies
CARGO_TARGET_DIR=/tmp/p05rs cargo test --release      # 8 tests, < 1 s
V=/tmp/p05rs/release/p05_verify_rs
```

The tests cover:

* SHA-256 test vectors;
* JSON strictness, with 20 malformed inputs plus a nesting-depth limit;
* certificate-shape errors (18 cases);
* a hand-checked cover of `[1,17]` and all of its single-entry mutants (28), plus drops and
  duplicates, compared with a brute-force oracle;
* CRT against brute force on 200,000 random pairs, plus extremes near `2^62`;
* 20,000 random class lists, about half of them exact covers made by residue splitting, where
  `array`, `crt`, `literal` and a brute-force oracle must agree;
* modulus 1, modulus 0 and negative moduli;
* file-name parsing.

To check that the tests can catch a broken verifier, R3 made 5 deliberate source mutations in a
scratch copy: sum `!=` changed to `>`, the duplicate-modulus check disabled, an off-by-one in the
CRT bound, an off-by-one in the hit count, and the N3 predicate disabled. The test suite catches
all 5.

## Commands used for the R3 review (2026-09-24, HEAD 624155e, 4× Xeon 2.8 GHz, 1 thread)

```sh
# (a) all 622 base certificates (0.18 s total)
$V --min-modulus 3 --path-check --family-check results/P05/base/P/*.json
$V --min-modulus 2 --path-check --family-check results/P05/base/N3/*.json
$V --min-modulus 2 --path-check --family-check results/P05/base/M3/*.json
# (b) construct CLI output (JSON lines; treated as untrusted data)
python3 -m src.p05.construct --range 17 30000 > P.jsonl                # 4.6 s, 29,984 lines, 57.8 MB
$V --jsonl --min-modulus 3 --family-check P.jsonl                       # 20 s
python3 -m src.p05.construct --range 41 30000 --family N3 > N3.jsonl
$V --jsonl --min-modulus 2 --family-check --expect-family N3 N3.jsonl
python3 -m src.p05.construct --range 109 30000 --family M3 > M3.jsonl
$V --jsonl --min-modulus 3 --family-check --expect-family M3 M3.jsonl
# clean-room builder: --out DIR writes range_LO_HI.jsonl, n3_41_HI.jsonl, big.jsonl, mutants.jsonl
python3 tests/p05/cleanroom_construct.py --lo 17 --hi 30000 --out CR --cver /tmp/p05c
# (c) large n
python3 -m src.p05.construct --n 100000000 > big.json && $V --min-modulus 3 --family-check --expect-n 100000000 big.json
```

## R3 results

Every stream below was also checked for its n sequence: each requested n appears exactly once,
in order.

| input | options | certificates | ACCEPT | REJECT |
|---|---|---|---|---|
| `results/P05/base/P/*` | min-mod 3, path, family | 315 | 315 | 0 |
| `results/P05/base/N3/*` | min-mod 2, path, family | 65 | 65 | 0 |
| `results/P05/base/M3/*` | min-mod 2, path, family (also min-mod 3) | 242 | 242 | 0 |
| (H): the 351 files N3 41–81, M3 109–326, P 17–108 (all present) | as above, plus `--expect-family`, `--require-normalized` | 351 | 351 | 0 |
| construct `--range 17 30000` (prefer=base) | min-mod 3, family P | 29,984 | 29,984 | 0 |
| same stream, family field removed, `--expect-family M3` | min-mod 2 | 29,984 | 29,902 | 82 = exactly n ∈ [17,97] ∪ {108} |
| construct N3 41–30000 / M3 109–30000 (prefer=base) | family N3 / M3 | 29,960 / 29,892 | all | 0 |
| construct P / N3 / M3 with `--prefer recursion` | same | 29,984 / 29,960 / 29,892 | all | 0 |
| clean-room `range_17_30000.jsonl` | min-mod 3, `--expect-family P` | 29,984 | 29,984 | 0 |
| same, `--expect-family M3` | min-mod 2 | 29,984 | 29,892 | 92 = exactly n ∈ [17,108] (the proof's fixed rule) |
| clean-room `n3_41_30000.jsonl` | min-mod 2, `--expect-family N3` | 29,960 | 29,960 | 0 |
| clean-room `big.jsonl` (n from 1e5 to 1e7) | min-mod 3, `--expect-family M3` | 203 | 203 | 0 |
| clean-room `mutants.jsonl` | min-mod 3 | 32 | 0 | 32 |
| construct `--n` 1e6 / 1e7 / 1e8 | family P, and M3 with the field stripped; `array+crt`, and `crt` alone | 3 | 3 (k = 281 / 363 / 464) | 0 |
| construct `--n` 1e6 / 1e7 / 1e8 with `--family M3 --prefer recursion`, and `--family N3` | expect-family | 6 | 6 | 0 |
| construct `--n`, 181 values: 120 seeded-random in [3e4, 1e7], `3^k`±1 (k = 10..16), `2^k`±1 (k = 15..26), 1e8±1, and others, both prefer modes | `--expect-family M3`, min-mod 3 | 362 | 362 | 0 |
| R3 mutants of the 351 (H) files: drop a class, residue +1, modulus +1, residue +m, n±1, duplicate modulus, swapped residues | against a Python brute-force oracle | 2,808 | 768 | 2,040, with 2,808/2,808 agreeing with the oracle |

Other checks:

* No residue outside `[1, m]` appears in any of the 622 base files or in any generated cover
  that was accepted.
* All 622 base files have the keys `{n, family, classes, min_hits=2, note}`.
* The file SHA-256 of every base file equals `cert_sha256` in the last SAT entry of
  `results/P05/ledger.jsonl` (622/622).
