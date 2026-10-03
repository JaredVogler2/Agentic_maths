# PS-L062 verification specification: F01 and F05

Status: written 2026-10-03 for the level-9 clean-checkout package (brief Part C, steps C4–C6). Gate:
`bash publication_scout/opportunities/PS-L062_group-testing-malinovsky-conj2/verification/verify_publication.sh`.
CI: `.github/workflows/ps-l062-publication.yml`.

## 1. Definitions

**Model.** There are N units. Unit i is defective with probability p_i and good with probability q_i = 1 − p_i,
independently. A *group test* of a set T of units is positive if and only if T contains at least one defective unit.
A procedure must classify every unit. Its cost is the expected number of tests.

**Nested procedures (Sobel–Groll class; Malinovsky 2020, arXiv:1805.01345v3, p.3).** At any time each unclassified
unit is either in the *binomial set* B (nothing is known about it) or in the *contaminated set* D (D is known to
contain at least one defective unit). D is empty at the start. A procedure is nested if every test T satisfies:

* if D is empty, T is a nonempty subset of B. If T is negative, its units are good. If T is positive, D := T.
* if D is nonempty, T is a nonempty **proper** subset of D. If T is negative, its units are good and D := D \ T.
  If T is positive, the units of D \ T go back to B (their information is dropped) and D := T.
* whenever |D| = 1, that unit is defective (it is classified and D becomes empty).

The procedure stops when every unit is classified. A certificate is a binary decision tree whose internal nodes
carry a test (a list of unit indices) and whose children are `neg`/`pos` (`null` = stop). Every leaf must be
reached by at most one defect vector, and that vector's classification must be correct.

**GPTA with a fixed order (Malinovsky 2020, Def. 1, p.9).** Fix an initial order u_1, …, u_N of the units.
Repeat on the remaining order:

* if one unit remains, test it alone;
* otherwise test the first two units, u and v, as a group. If the test is negative, both are good. If it is
  positive, test alone the unit w of the pair with the larger probability of being good (larger q). If w is good,
  the other unit o is defective by deduction. If w is defective, o is returned to the **front** of the remaining
  order (its posterior equals its prior p_o, because nothing about o has been learned).

When q_u = q_v the two choices are equivalent: the checker evaluates both and requires equal values. GPTA* is the
minimum of E[GPTA] over all N! initial orders. This is the literal fixed-order reading. Other readings are discussed in
`red_team/STATEMENT_FIDELITY_2026-10-03.md` and are outside this gate.

**Conjecture 2 (Malinovsky 2020, p.12, quoted in `STATUS.md`).** For all N and all p_i in
[1 − 1/√2, (3 − √5)/2], GPTA* equals the minimum expected cost over all nested procedures.

## 2. Claims checked

**F01.** N = 7, p = (3/10, 3/10, 3/10, 3/10, 3/8, 3/8, 3/8); all p_i lie in [1 − 1/√2, (3 − √5)/2].
The tree in `cert_N7_A.json` is a legal nested procedure with E[tree] = 33126821/5120000. GPTA* over all
5040 orders = 33135893/5120000 (attained by 288 orders, value-orders LHLHLLH and HLLHLLH). The gap is
567/320000 > 0, so Conjecture 2 fails under the literal reading. A separate check (multiset DP) gives
OPT_nested = E[tree].

**F05.** N = 7, p = (a, a, a, a, b, b, b), 1 − 1/√2 ≤ a < b ≤ (3 − √5)/2:
GPTA*(p) − OPT_nested(p) ≥ a² b (1 − a)(b − a) > 0. Proof outline: OPT_nested ≤ E_tree(a, b), because the tree is
legal for every p. For each of the 35 value-orders o, E[GPTA, o] − E_tree = (b − a)(a² b(1 − a) + Q_o). The
certificates show that Q_o ≡ 0 for LHLHLLH and HLLHLLH, and Q_o > 0 on the box
[29289/100000, 38197/100000]², which contains the true range (proved by exact squaring), for the other 33 orders.
The red team (`red_team/F05_second_cert_redteam_2026-10-03.md`) did not refute F05, so the gate covers both F01 and F05.

## 3. Pseudocode of the definition-level checker (`check_definition.py`, standard library, exact Fractions)

```
check_claim(cert):
  p = cert.p as Fractions; require p == (3/10)^4 (3/8)^3                              # the F01 point
  for each p_i: require (1-p_i)^2 <= 1/2 and 3-2p_i > 0 and (3-2p_i)^2 >= 5           # closed range, exact
  E_tree = 0; leaves = {}
  for x in {0,1}^7:                                                                    # 128 defect vectors
     status = [B]*7; node = root; tests = 0; path = []
     loop:
        if node is null: require no unit in B or D; break
        require some unit unclassified; T = node.test; require T nonempty, distinct, in range
        require no unit of T classified
        D = units with status D
        if D nonempty: require T proper subset of D else: require T subset of B
        tests += 1; positive = any x_i for i in T; path += positive
        if positive: units of D\T -> B; units of T -> D   else: units of T -> G
        if exactly one unit has status D: it -> X (defective)
        node = node.pos if positive else node.neg
     require status_i == X  <=>  x_i == 1 for all i
     require path not already in leaves; leaves[path] = x
     E_tree += Pr(x) * tests
  require sum Pr(x) == 1
  f(seq): exact GPTA expectation for the remaining order seq                           # memoised
     f(()) = 0; f((u,)) = 1
     f((u,v)+R) = 1 + q_u q_v f(R) + (1 - q_u q_v)
                  + p_w f((o,)+R) + q_w p_o f(R)      w = larger-q unit of {u,v}, o = the other
  for every order in permutations(0..6) (5040) and tie-break in {0,1}: E[order] = f(order); require tie-independence
  require E constant on each of the 35 value-orders
  for one order per value-order: require sum_x Pr(x) * simulate_GPTA(order, x) == E[order]   # 35 x 128
  GPTA* = min E; require claimed_value == E_tree
  require GPTA* - E_tree > 0
  require (E_tree, GPTA*, gap, #argmin orders) == (33126821/5120000, 33135893/5120000, 567/320000, 288)
  print every count; exit 0 only on PASS
```

Negative controls (`check_definition.py --negative-controls`, 14 rejections and 1 acceptance required): re-test of the
whole contaminated set → NESTED; subtree cut → UNCLASSIFIED; root branches swapped → RETEST; test mixing D and B
units → NESTED; an extra test after full classification → EXTRA_TEST; empty test → BAD_TEST; units 0 and 4
relabelled in the tree → CLAIMED (value changes); claimed value off by 1/5120000 → CLAIMED; p = 2/5 → RANGE;
p = 29289/100000 (just below 1 − 1/√2) → RANGE; another point presented as F01 → POINT; the N = 6 control
certificate → NO_VIOLATION; GPTA with the returned unit sent to the back changes GPTA* (to 33212123/5120000);
GPTA testing the smaller-q unit changes GPTA* (to 33506873/5120000). The unmutated certificate must be accepted.

## 4. Gate stages (`verify_publication.sh`)

| stage | content | approximate time (1 core) |
|---|---|---|
| 0 | python ≥ 3.8 (exact version in CI), SymPy 1.14.0 and mpmath 1.3.0 required (the run fails if they are missing), environment JSON | 1 s |
| 1 | `sha256sum --strict -c manifest.sha256`; 20 files; the list equals the claim's artifact list written in the gate | <1 s |
| 2 | `check_definition.py` (F01 from the definitions), with the JSON counts asserted | <1 s |
| 3 | `verify_counterexample.py` (implementation B, simulation; must reproduce `verify_cert_N7_A.out`), `opt_multiset.py` (implementation C; OPT = E[tree]) | 3 s |
| 4 | negative controls (above); legacy `negative_controls.py` in a scratch copy (44/44, must reproduce its `.out`, regenerated N = 6 certificate byte-identical) | 15 s |
| 5 | F05 interval-subdivision proof `region_proof.py` (SymPy; 33 orders certified + 2 identities; reproduces `out/region_proof.out`) | 1 s |
| 6 | F05 Bernstein certificate `f05_bernstein.py` (stdlib; 33/33, 10/10 controls) and `f05_sympy_check.py` (64050 grid checks); both reproduce their committed logs | 12 s |
| 7 | F05 red-team re-check `redteam_f05.py` (70000 exact spot evaluations); reproduces its log; manifest re-checked after all stages | 165 s |
| 8–9 | evidence JSON in `$PS_L062_EVIDENCE_DIR`; `PS_L062_PUBLICATION_VERIFY_PASS` printed last | – |

The committed logs are compared after dropping wall-clock lines (`runtime …`, `time …`). The two expression lines
printed by `symbolic_gap.py` are missing from `region_proof.out`, so that log is compared as a suffix.

## 5. Provenance and caveats

* All code here (both claim derivations, every certificate, both red-team checks, this checker) was written by
  agents of one model family. All of it shares the literal fixed-order reading of Def. 1 (the returned unit goes to
  the front). Agreement between these checks is **correlated evidence, not independent human verification**.
* `check_definition.py` imports no project code. Its GPTA recursion uses the same mathematical method as
  `red_team/replication_2026-10-03/replicate.py` and `f05_sympy_check.py`. Its per-vector simulation and its tree
  walk use the same method as `verify_counterexample.py`. They are re-implementations, not new methods.
* The F01 / F05 `FINDING.md` texts are not in the manifest, so that they can still be edited (F05's "> 0.28"
  correction is pending in other documents). The frozen claim values are fixed in `check_definition.py` and in this
  SPEC.
* Human gates remain: reading the published IEEE TIT 2026 / ASMBI 2020 bodies, a MathSciNet check, and expert
  confirmation of the fixed-order reading.
