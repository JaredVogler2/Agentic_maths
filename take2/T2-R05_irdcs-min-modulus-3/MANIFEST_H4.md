# T2-R05: the pinned finite hypothesis (H4) of S11

take2 ID: T2-R05 (= repository P05, MathOverflow 462981 Q2). Written 2026-09-26 (about 11:40-11:50 UTC) by the take2
publication-workflow agent. This closes finding **F2** of `REFEREE_2026-09-26.md` (S11 depended on an unpinned finite
hypothesis larger than (H)) and records the header fix of finding **F4** (`certs_m4_v2/`).

**Label of the finite statement pinned here:** `VERIFIED_FINITE_RESULT`. Every file was checked from the definition by
several independent programs (§5). All of them were written by instances of the same LLM family, so the independence
is in the code, not in the author.

## 1. What (H4) is

**S11** (take2, `PROOF_DRAFT`): for n >= 1, an IRDCS of length n with every modulus >= 4 exists iff n >= 17. The
"if" direction for n >= 17 is conditional on the finite hypothesis (H4):

> **(H4)** Each of the following 459 files contains a valid IRDCS of the stated length whose moduli satisfy the stated
> predicate:
>
> | part | lengths | files | predicate on every modulus m | used for |
> |---|---|---|---|---|
> | N3 bases | 41 <= a <= 81 | `results/P05/base/N3/n0041.json` ... `n0081.json` (41) | 3 does not divide m | Theorem A (N3 induction) |
> | M3 bases | 109 <= n <= 326 | `results/P05/base/M3/n0109.json` ... `n0326.json` (218) | 3 divides m | Theorem B (M3 induction) |
> | direct | 17 <= n <= 216 | for each n exactly one file (200): `results/P05/base/P/nNNNN.json` if the stored P certificate has minimum modulus >= 4 (192 files), otherwise `take2/T2-R05_irdcs-min-modulus-3/cert_m4/nNNNN.json` (8 files: n = 20, 22, 37, 79, 98, 104, 133, 190) | m >= 4 | S11 for 17 <= n <= 216 |

For n >= 217 the proof uses Lemma E (both lanes mod 2 lifted: an M3 cover on the odd lane of length ceil(n/2) >= 109 and
an N3 cover on the even lane of length floor(n/2) >= 108), so it needs only the N3 and M3 bases.

**Relation to (H)** (the 351-file hypothesis of the repository's Main Theorem, `research/P05_PROOF.md` §5):
* inside (H): N3 41..81 (41), M3 109..326 (218) and the 86 P files of 17..108 whose minimum modulus is >= 4 — 345 files;
* outside (H): the 106 P files of 109..216 other than n = 133, 190, and the 8 `cert_m4` files — **114 files**;
* in (H) but not in (H4): P 17..108 at n = 20, 22, 37, 79, 98, 104 (their minimum modulus is 3; S11 uses the `cert_m4`
  file instead).

Not needed by S11: `P/n0011.json` (S11 concerns n >= 17), M3/98..107, N3/82..100, M3/327..340, any non-existence result.
The selection rule for the direct certificates was recomputed from the files on 2026-09-26: exactly
n = 20, 22, 37, 79, 98, 104, 133, 190 have a stored P certificate with minimum modulus < 4. The minimum moduli of the 200
direct certificates range from 4 to 35.

## 2. The manifest hash (pinned)

**(H4) manifest SHA-256: `b714ca56249e5a09366edb92cfc5ebdd08528b5498a3c19665119ba1e1c596eb`** (459 files)

Recomputed on 2026-09-26 at 11:42 UTC from the files on disk, by two routes:
* `h4_manifest.py` (standard library; also re-checks every file from the definition): **MATCH**. The lines it builds are
  byte-identical to the referee's `referee_2026-09-26/H4_manifest_lines.txt`;
* the coreutils one-liner below: **MATCH**, with byte-identical lines.

### Exact hashing convention (so that anyone can reproduce it)

1. For each file, compute the SHA-256 of its **raw bytes** as stored (no JSON re-serialisation, no newline
   normalisation). Write it as 64 lower-case hex digits.
2. Form one line per file: `<label>/nNNNN.json:<hex>` followed by a single LF (`\n`, byte 0x0A). The last line also ends
   with LF. There are no spaces, no header and no blank lines, and the text is ASCII.
   * `<label>` is `N3`, `M3` or `P` for files in `results/P05/base/<label>/`, and `cert_m4` for files in
     `take2/T2-R05_irdcs-min-modulus-3/cert_m4/`.
   * `NNNN` is the length, zero-padded to four digits.
3. Put the lines in this order: N3 for a = 41, 42, ..., 81; then M3 for n = 109, ..., 326; then the direct certificate
   (P or cert_m4, as in §1) for n = 17, 18, ..., 216.
4. The manifest hash is the SHA-256 of the concatenation of the 459 lines (36,109 bytes of text).

Note: the line text is exactly the content of `referee_2026-09-26/H4_manifest_lines.txt`, so `sha256sum` of that file
must print the manifest hash; that file is the reference copy of the 459 lines.

The same convention reproduces the two older manifests (checked by `h4_manifest.py` on 2026-09-26):
* (H), 351 files, order N3 41..81, M3 109..326, P 17..108: `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`
  (**MATCH** with `research/P05_PROOF.md` §11.2);
* the divisible-by-3 statement, 269 files, order **N3 41..81, M3 98..107, M3 109..326**:
  `a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664` (**MATCH** with `research/P05_M3_THEOREM.md`; the
  other order, with M3 98..107 last, gives a different hash, so the order must be stated with the hash).

### Reproduction

From the repository root:

```sh
python3 take2/T2-R05_irdcs-min-modulus-3/h4_manifest.py      # prints the three manifests + checks every file; log: h4_manifest.log
```

or, with coreutils only (the `cert_m4/` test below is equivalent to the minimum-modulus rule of §1 because `cert_m4/`
holds exactly the 8 exceptional lengths; `h4_manifest.py` applies the rule itself):

```sh
B=results/P05/base; T=take2/T2-R05_irdcs-min-modulus-3
{ for a in $(seq 41 81);   do f=$(printf 'N3/n%04d.json' $a); echo "$f:$(sha256sum < $B/$f | cut -d' ' -f1)"; done
  for n in $(seq 109 326); do f=$(printf 'M3/n%04d.json' $n); echo "$f:$(sha256sum < $B/$f | cut -d' ' -f1)"; done
  for n in $(seq 17 216);  do g=$(printf 'n%04d.json' $n)
    if [ -e $T/cert_m4/$g ]; then echo "cert_m4/$g:$(sha256sum < $T/cert_m4/$g | cut -d' ' -f1)"
    else echo "P/$g:$(sha256sum < $B/P/$g | cut -d' ' -f1)"; fi; done; } | sha256sum
# expected: b714ca56249e5a09366edb92cfc5ebdd08528b5498a3c19665119ba1e1c596eb
```

## 3. What "valid" means for each file (the finite statement pinned by the hash)

For a file with length n (from its name) and class list C:
1. the JSON header has `n` equal to the length in the file name and `min_hits` = 2;
2. every class is a pair of integers (a, m) with m >= 2 and 1 <= a <= m;
3. the moduli are pairwise distinct;
4. the predicate of §1 holds for every modulus (N3: 3 does not divide m; M3: 3 divides m; direct: m >= 4);
5. every x in [1, n] satisfies exactly one congruence x = a (mod m) of C;
6. every class contains at least two integers of [1, n].

Condition 4 matters. Lemma E and the 3-adic separation of the M3 step need the N3/M3 predicates, and S11 needs m >= 4
for the direct certificates. The repository's C and Python verifiers check only a minimum modulus, so the family
predicates were checked by the other programs listed in §5.

## 4. `certs_m4_v2/`: header-fixed copies of the 8 `cert_m4` files (finding F4)

The 8 files in `cert_m4/` say `"family": "P"` (predicate m >= 3), so a header-driven checker verifies only m >= 3, and
they did not record solver provenance. `certs_m4_v2/nNNNN.json` (written by `h4_manifest.py --write-v2`) are copies with:
* the **same class list, in the same order** (checked by `h4_manifest.py`);
* `"family": "P"` kept, because the repository's Rust verifier accepts only `P`, `N3`, `M3` in that field;
* new keys `"family_label": "P4"`, `"family_label_meaning"` (every modulus >= 4) and `"min_modulus": 4`;
* `"provenance"`: OR-Tools CP-SAT (Python API), feasibility model with no objective; one Boolean per class (a, m) with
  4 <= m <= n - 1, 1 <= a <= m, a + m <= n; ExactlyOne per x; AtMostOne per modulus. Parameters: `num_workers` = 1,
  `max_time_in_seconds` = 20, `random_seed` not set (the CP-SAT default). Script: `t2r05_min_modulus4_pilot.py`
  (function `cpsat_m4`); first run 2026-09-26 about 06:50 UTC (`AUDIT.md` §4 R12). The status "OPTIMAL" is only CP-SAT's
  status for a solved model without objective, and the minimum moduli are incidental (finding F6). The original file's
  SHA-256 is also recorded;
* `"checks"` and `"note"` fields pointing back to the original file and its checks.

The originals in `cert_m4/` are **unchanged** (they are the files pinned by the (H4) hash above).

**Provenance re-run** (`certs_m4_v2/cpsat_rerun_2026-09-26.log`, 2026-09-26 11:40 UTC, Python 3.11.15, OR-Tools
9.15.6755, the pilot's `cpsat_m4` imported unchanged, same parameters): for all 8 lengths CP-SAT returned status OPTIMAL
and a class list **identical** to the stored certificate. Wall times: 6.24, 0.01, 0.02, 0.12, 0.21, 0.19, 0.47 and 16.92 s
for n = 20, 22, 37, 79, 98, 104, 133 and 190. The first figure includes the one-off solver start-up. With one worker
CP-SAT is deterministic for a fixed version and parameter set, so this strongly suggests, but does not prove, that the
original run used the same version.

**Verifier re-run on the copies** (`certs_m4_v2/verifier_runs_2026-09-26.log`): all 8 are accepted by
`verifiers/p05_verify.c`, `verifiers/p05_verify.py` and `verifiers/p05_verify_rs --path-check --family-check
--require-normalized`, all with `--min-modulus 4 --min-hits 2`. As a negative control, the Rust verifier with
`--min-modulus 5` rejects exactly n = 20 and n = 98, the two files whose minimum modulus is 4.

**Manifest with the copies, (H4-v2).** This is (H4) with the 8 `cert_m4/...` lines replaced by `certs_m4_v2/...` lines
(same convention, label `certs_m4_v2`, root `take2/T2-R05_irdcs-min-modulus-3/certs_m4_v2/`):
**`aaaf3d0a9411779458cac596efbb43599887671414b2bf92542805586ecba516`**. Per-file SHA-256 of the copies:

| file | SHA-256 |
|---|---|
| `certs_m4_v2/n0020.json` | `5c8728cfe48e3bf47bbc0cec558c912d17c4e933a4476396d024001a35516574` |
| `certs_m4_v2/n0022.json` | `6c8bf94cdace484755d027ccf426701822832311f819c2daa04719e0d0bb3422` |
| `certs_m4_v2/n0037.json` | `a5d3d43863e01c350ed6f0b065207ffcfa36aafa1a669c1a02823085589ea06b` |
| `certs_m4_v2/n0079.json` | `4b8705f47f9eec51a51f01a1b6851143c495e2fd8542e9661585cbf69d97c032` |
| `certs_m4_v2/n0098.json` | `2489cfc6c41c6454bcaa11f3bd83b1796466bd438833fac6c9865ec0056edf0f` |
| `certs_m4_v2/n0104.json` | `1e4932f4b0c913f3282671c8b3dccb90d43e8d9cbffe5a4aef729cd98c392fe8` |
| `certs_m4_v2/n0133.json` | `4999b4d318c6df9463860eb8188aaf6accd36191717404ef8ab0260f04ca7b15` |
| `certs_m4_v2/n0190.json` | `565b5611700c24a055d4552c13f47bd2db0c6a1e7d18e1d7c86537a8b0764dcf` |

**Which manifest to cite.** Both manifests pin the same mathematical hypothesis, because the class lists are identical;
only the file headers differ. The referee verified (H4) = `b714ca56...96eb`, and that remains the reference. A
certificate archive built from the v2 copies should quote (H4-v2) = `aaaf3d0a...a516` and say that it differs from (H4)
only in the 8 headers. Any later edit of any byte of these files changes the hashes, and the files must then be
re-checked.

## 5. Checks of the (H4) files (all 2026-09-26)

| # | who / program | what | result |
|---|---|---|---|
| 1 | referee, `referee_2026-09-26/referee_check.py` (two checkers: stepping and literal numpy) | all 630 certificate files in their families (C3) and the S11 route for every n in [17, 5000], which uses exactly the 459 files (C11) | all accepted; manifest `b714ca56...` computed |
| 2 | take2 audit, repository verifiers C/Python/Rust with `--min-modulus 4` | the 8 `cert_m4` files (`AUDIT.md` §4 R12) | all accepted |
| 3 | orchestrator, `independent_check/s11_check.py` | a stored certificate with m >= 4 for every n in [17, 217] | all accepted |
| 4 | this agent, `h4_manifest.py` (strict JSON; stepping plus arithmetic hit counts) | all 459 files of (H4), plus P 17..108, M3 98..107 and the 8 v2 copies | all valid; the three manifests MATCH (§2) |
| 5 | this agent, repository verifiers C/Python/Rust | the 8 `certs_m4_v2` copies | all accepted (§4) |

## 6. Run log of this step (single core; about 25 s of solver CPU and under 1 s of checking)

| time (UTC) | run | parameters | outcome |
|---|---|---|---|
| 11:40 | CP-SAT re-run of the `cert_m4` model (scratch driver importing `t2r05_min_modulus4_pilot.cpsat_m4`), `timeout 400` | n in {20, 22, 37, 79, 98, 104, 133, 190}; 1 worker, 20 s limit each, default seed; OR-Tools 9.15.6755 | 8/8 OPTIMAL, 8/8 identical to stored; 24.2 s in total |
| 11:42 | `h4_manifest.py` (check only), then `h4_manifest.py --write-v2` | none | all files valid; (H) / 269-file / (H4) MATCH; v2 written; (H4-v2) = `aaaf3d0a...a516` |
| 11:43 | coreutils manifest one-liner (§2) | none | `b714ca56...96eb`, lines byte-identical to the referee's file |
| 11:44 | repository verifiers on `certs_m4_v2/` | see `certs_m4_v2/verifier_runs_2026-09-26.log` | 8/8 ACCEPT by C, Python and Rust at `--min-modulus 4`; the negative control behaves as expected |

No background process was left running. Nothing outside `take2/T2-R05_irdcs-min-modulus-3/` was modified: the builds
went to the session scratchpad, and Python bytecode writing was disabled for the repository verifier.
