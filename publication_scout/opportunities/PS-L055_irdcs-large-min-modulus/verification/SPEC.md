# PS-L055 verification specification: Theorem M

Status: written 2026-10-03 for the level-9 clean-checkout package (brief Part C, steps C4–C6). Gate:
`bash publication_scout/opportunities/PS-L055_irdcs-large-min-modulus/verification/verify_publication.sh`.
CI: `.github/workflows/ps-l055-publication.yml`.

## 1. The claim

Source: `research/P05_MPS1_CONSTRUCTION_2026-10-02.md`, frozen at commit `aa1ff33`. The file is unchanged
between `aa1ff33` and the commit this package was built on, and its hash is in `manifest.sha256`.

**Definition (IRDCS, as in the frozen statement and in MPS 2009 / WCNT 006:13).** An *incongruent restricted
disjoint covering system* of the interval [1, n] is a finite set of congruence classes a (mod m) such that:

* (D1, *incongruent*) the moduli are pairwise distinct integers m ≥ 2;
* (D2, *disjoint covering*) every integer x with 1 ≤ x ≤ n satisfies exactly one of the congruences;
* (D3, *restricted*) every congruence is satisfied by at least two integers of [1, n].

The class a (mod m) is identified with its trace {x ∈ [1, n] : x ≡ a (mod m)}. The **minimum modulus** of the
system is the least m that occurs.

IRDCS here means *incongruent restricted disjoint*, not "irredundant distinct" (see
`literature/STATEMENT_FIDELITY_2026-10-03.md`). Irredundancy is not part of the definition. We still check it as
(D4): every class contains an integer of [1, n] that no other class contains. D4 follows from D2 and D3, because the
classes are disjoint and non-empty.

**Theorem M.** Let t ≥ 5 with gcd(t, 6) = 1, and h = (t − 1)/2. There is an IRDCS of [1, 45t] in which every class
has 2 or 3 points and the moduli are exactly the integers in [12t − h, 31t + h]. In particular its minimum modulus is
(23t + 1)/2 = 12t − h.

**Corollary (second part of MPS 2009 open problem (1)).** The minimum modulus of an IRDCS can be arbitrarily large.

(Wording note, review 2026-10-03: the frozen document labels this "Corollary (MPS open problem (1))" and adds the
ratio n/(minimum modulus) = 90t/(23t + 1) < 90/23 and a comparison with Theorem LB. The words "second part of"
follow `literature/STATEMENT_FIDELITY_2026-10-03.md`; problem (1) also asks about odd moduli, which Theorem M does not
address. The ratio identity is checked by `audit_thresholds.py` [F]; Theorem LB is outside this gate.)

The claim is parametric in t, so no finite computation proves it. The proof is the written argument (Lemmas 1–5
and the plan). The computations below check the object the proof describes, for a finite range of t, directly from
the definitions. They also check every finite hypothesis of the proof (the plan inequalities), and they check that
the proof's lemmas hold for every parameter pair their hypotheses allow, not only for the pairs the plan uses.

## 2. What is computationally checked

| id | property | where |
|---|---|---|
| D1 | moduli distinct, all ≥ 2 | `check_definition.py` |
| D2 | every x ∈ [1, n] covered exactly once (multiplicity array; sum of class sizes = n) | `check_definition.py` |
| D3 | every class has ≥ 2 points in [1, n] | `check_definition.py` |
| D4 | irredundancy: every class has a point of multiplicity 1 | `check_definition.py` |
| C0 | n = 45t | `check_definition.py` |
| C1 | every class has 2 or 3 points | `check_definition.py` |
| C2 | sorted moduli = [12t − h, 31t + h] exactly (so 12t − h − 1 and 31t + h + 1 are absent) | `check_definition.py` |
| C3 | minimum modulus = (23t + 1)/2, and ≥ the claimed bound | `check_definition.py` |
| C4 | 20t classes | `check_definition.py` |
| C5 | each progression the construction lists is the whole trace of its congruence (Fact 0) | `check_definition.py` |
| C6 | each coarse object fills I(c) = [ct − h, ct + h]; lo/hi closed forms = definition of o_j | `check_definition.py` |
| P  | the plan inequalities of Lemmas 1–5 (with slack), blocks used once, coarse differences = 12..31 | `audit_thresholds.py` [A] |
| L  | Lemmas 1, 2, 3 for every parameter pair their hypotheses allow (K = 45, 8 values of t); Lemma 5 for 100 values of t | `audit_thresholds.py` [B], [C] |
| B  | smallest admissible t; inadmissible t (3 ∣ t, t even) rejected; off-by-one plan perturbations rejected | `audit_thresholds.py` [D], [E] |
| X  | cross-implementations agree (C checker, independent reconstruction, original generator, committed certificates) | `crosscheck.py`, `reconstruct_check.py` |
| N  | mutated objects rejected for the expected clause | `negative_controls_gate.py` |

**How the object is obtained.** `check_definition.py` re-implements the construction from the written statement
(Notation, Lemmas 1–3, the thirds pattern, Lemma 5 and the plan table). It imports no project search, generator or
verification code. The committed certificates (`results/P05/mps1_construction/certs_explicit/`, written by the
project generator) are checked as data (`--certs`); each class entry [first, m] must have integers 1 ≤ first ≤ m
(first = least point), and the stated `min_modulus` must equal the recomputed one. The certificates freshly written by the original generator
`explicit_k45.py` are checked in the same way. In both cases the checker also requires each certificate to equal the
object it built itself, as a set of congruences.

**Ranges (chosen so the gate runs in about 5 minutes on a 2-core GitHub runner).**
* Base range: every admissible t with 5 ≤ t ≤ 4000 (1332 objects, 119,939,940 covered points).
* Stress tests beyond the base range: t = 10007, 20011, 50003, 100001, 100003. They cover both residues mod 6, and
  the largest has n = 4,500,135.
* C checker: every admissible t ≤ 301 plus t = 10007 and 100003 (102 objects).
* Generator comparison: every admissible t ≤ 301 plus t = 1001 and 2003 (102 certificates).
* Independent reconstruction (`reconstruct_2026-10-03/reconstruct_check.py`): every admissible t ≤ 2000.

Earlier runs, outside this gate: every admissible t ≤ 10000, plus t = 100001 and 100003, by the reconstruction
(`reconstruct_2026-10-03/full_run_t5_10000.log`).

## 3. Pseudocode of the definition-level checker (mirrored by `check_definition.py`)

```
build_object(t):                                   # from research/P05_MPS1_CONSTRUCTION_2026-10-02.md
  K = 45; h = (t-1)/2; n = K t; N = n + 1; P(b, o) = b t + 1 + o
  for (X, Y) in Z_PAIRS, j in [0, t):  emit pair {P(X, j), P(Y, (2j+1) mod t)}        coarse c = Y - X
  for (X, Y) in W_PAIRS, j in [0, t):  X' = K-1-Y, Y' = K-1-X
                                       emit pair {N - P(Y', (2j+1) mod t), N - P(X', j)}   c = Y - X
  for (S, D) in TRIPLES, j in [0, t):  d = D t - h + j; s = P(S, 2j mod t)
                                       emit triple {s-d, s, s+d}                       c = D
  s0, e0 = min, max of the windows S + D
  o_j = (2j mod t) + j - h;  lo = {o_j + t : o_j < 0};  hi = {o_j - t : o_j >= t}
  (a1, a3) = (h, t+h+1) if t = 1 mod 6 else (h+1, t+h)
  sigma reverses each of [0,a1), [a1,t), [t,a3), [a3,2t)
  B = ([0,t) \ lo) u (hi + t)
  for x in [0, 2t): y = sigma(x)
     if y in B: emit pair {P(X0, 0) + x, P(s0 - 1, 0) + y}                             c = s0 - 1 - X0
     else:      emit pair {P(X0, 0) + x, P(e0, 0) + y}                                 c = e0 - X0
  return n, objects

to_congruence(points): p = sorted(points); m = p[1] - p[0]; a = p[0] mod m (a := m if 0); return (a, m)

trace(a, m, n) = [first, first + m, ...] ∩ [1, n] with first = a mod m (first := m if 0)

check_irdcs(n, congruences):
  mult[1..n] = 0; seen = {}
  for (a, m) in congruences:
     require m >= 2 and m not in seen                                       # D1
     seen += {m}
     T = trace(a, m, n);  require |T| >= 2                                  # D3
     for x in T: mult[x] += 1
  require mult[x] == 1 for every x in [1, n] and sum |T| == n               # D2
  for (a, m): require some x in trace(a, m, n) with mult[x] == 1            # D4

check_theorem_m(t, n, congruences, objects):
  require n == 45 t                                                         # C0
  require every |trace| in {2, 3}                                           # C1
  require sorted moduli == [12t - h, ..., 31t + h]                          # C2
  require 2 * min modulus == 23 t + 1 and min modulus >= claimed bound      # C3
  require #classes == 20 t                                                  # C4
  require sorted(points of each object) == trace(its congruence)            # C5
  require moduli of each coarse object == [c t - h, c t + h]; lo/hi closed forms hold   # C6

main: for every admissible t in the range: build, check_irdcs, check_theorem_m;
      print the number of objects checked; exit 1 if any failure OR zero objects were checked.
```

## 4. Negative controls (`negative_controls_gate.py`)

At t ∈ {5, 7, 11, 13, 25, 49, 97}, the checker must reject each mutation, and the rejecting clause must be one of
those listed:
* drop a class (every class at t = 5, 7; 25 sampled otherwise) → D2;
* give one class another class's modulus → D1;
* shift a residue by +1 → D2/D3; swap two classes' residues → D2/D3;
* replace the minimum-modulus class (a, m₀) by (a, m₀ − 1) → D1/D2/D3/C2/C3;
* claim the bound (23t + 1)/2 + 1 → C3. The exact bound (23t + 1)/2 must be accepted (positive control);
* split a 2-point class into two 1-point classes with fresh moduli > n → D3;
* add an empty class → D3. With D3 switched off (test-only flag), the same input → D4, which exercises the D4 code
  path;
* add a class with an unused modulus → D2; read the same congruences on [1, n − 1] and on [1, n + 1] → D2/D3;
  modulus 1 → D1;
* claims-only controls (added in review 2026-10-03, because the D-clauses always fire first on a mutated system):
  `check_theorem_m_claims` is called with the true IRDCS statistics and one falsified claim-level input: object
  checked as t + 2 → C0; a 4-point class in the size statistics → C1; maximum modulus → 31t + h + 1 and minimum
  modulus → 12t − h − 1 → C2; a listed pair shifted off its full class → C5; one class moved to coarse difference
  c + 1 → C6. C4 and the equality part of C3 are implied by C2 and cannot fire alone.
The gate requires every one of D1–D4, C0–C3, C5, C6 to appear among the rejecting clauses.
The unmutated objects must be accepted. `crosscheck.py` applies dropped-class, duplicated-modulus,
shifted-residue, extra-class and wrong-n mutations to the C checker, which must print FAIL for each.

## 5. Provenance and caveats

* The construction, the proof, every checker in this folder, the C checker and the reconstruction were all written
  by instances of the same model family. They are **AI-written algorithmic cross-checks, not independent human
  verification**. The evidence is correlated.
* The C checker (`red_team/replication_2026-10-03/irdcs_check.c`) knows nothing about Theorem M: it checks D1–D3
  from "C m a" lines. The reconstruction (`reconstruct_2026-10-03/reconstruct_check.py`) was written from the
  research document only. `explicit_k45.py` is the original generator, which is the object under test.
* The hypothesis t ≥ 5 is not sharp: t = 1 also gives an IRDCS of [1, 45] with moduli 12..31. This is recorded as
  informational and is outside the claim.
* Human gates remain: expert review, a bibliographic check of the published DM version, and the Lean formalisation
  of Lemmas 1–5.
