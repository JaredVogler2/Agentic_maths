# Red team: F05 and its second (Bernstein) certificate, 2026-10-03

**Verdict: SURVIVES.** I started from the stance that F05 is false and found no defect that affects the theorem. Every
check below is exact rational arithmetic and ran in new code that shares nothing with `f05_bernstein.py`,
`region_proof.py` or `f05_sympy_check.py`.

**Correlated-evidence caveat.** This red team, the Bernstein certificate, the interval proof and the SymPy check all
come from agents of the same model family. They also share one reading of Def. 1 (the returned unit goes to the
front), although I re-read that reading in the primary text myself (see (b)). Treat their agreement as correlated
evidence. A human check is still needed.

Files:
- Script: `red_team/F05_second_cert_redteam_2026-10-03/redteam_f05.py` (sha256 172cb076…65eb)
- Log: `red_team/F05_second_cert_redteam_2026-10-03/redteam_f05.out` (sha256 b534da23…820f)
- Run: Python standard library, 1 core, about 163 s.

Inputs I audited:
- `f05_bernstein.py`: fc1e20ae…0006, which matches the README.
- `f05_bernstein.out`: 3354db0d…2c58.
- `cert_N7_A.json`: 41a3fe97…b9b8.

## (a) Certified domain vs the true parameter range
- I re-proved both endpoint inequalities by exact squaring: LO = 29289/100000 <= 1-1/sqrt2 and HI = 38197/100000 >= (3-sqrt5)/2.
- The Bernstein box [LO,HI]^2 therefore contains the closed square [1-1/sqrt2,(3-sqrt5)/2]^2, endpoints included.
- The claim needs a < b. The GPTA polynomial assumes "L is the unit with the larger q", which holds exactly when a < b. At a = b every E_o - E_tree is 0. For a > b the polynomials do not describe GPTA, but nothing in the claim uses that region, so certifying Q_o > 0 there is harmless extra.
- The final step is: Q_o >= 0, so E_o - E_tree >= a^2 b(1-a)(b-a) > 0 for a < b. This needs only a, b in (0,1) and a < b. The strict inequality holds because a, b > 0 and a < 1.
- No boundary or irrational-endpoint gap found.

## (b) GPTA against Malinovsky 2020 Def. 1, read literally
I re-downloaded arXiv:1805.01345v3. Its sha256 (3581c329…86b2) matches `literature/pdf_SHA256SUMS`. I read Def. 1 and Result 2 on pp. 7-9 and Conjecture 2 on p. 12. Def. 1 says:
- There is a fixed initial order.
- Test the pair {u1,u2}. If the pair is negative, go on to the next pair, "unless only one unit is left, in which case we test that unit".
- If the pair is positive, test the unit with the larger q, i.e. the smaller p. If that unit is good, the other is defective by deduction. If it is defective, then "units u_j2, u3, ..., un remain to be tested". So the returned unit goes to the front.
- Conjecture 2 compares against all nested procedures and minimises "with respect to all possible testing orders". So GPTA* = min over orders, which is what the certificate uses.

The certificate's `gpta_poly` matches this rule for rule. Odd N and a lone returned unit both give one individual test.

My own check simulates GPTA directly on all 2^7 defect vectors, with no recursion formula:
- **Three random unit orders at (31/100, 36/100):**
  - LLHLHHL: 319430209913/48828125000
  - HLHLLHL: 2549949529429/390625000000
  - LLHHLHL: 319430209913/48828125000

  All three equal the certificate's `gpta_poly` values exactly.
- **All 5040 unit orders at (3/10, 3/8):** GPTA* = 33135893/5120000, and there are 35 distinct value-orders. I re-simulated 200 random permutations and each equals its value-order cost.
- **Return-to-back variant (control):** this non-literal variant gives GPTA* = 33212123/5120000, so the reading matters numerically. Under this variant the instance is also above E_tree, so it is still a violation, but F05 is not stated for it.

## (c) Is E_tree the cost of a legal nested procedure?
I wrote a recursive walker from the Sobel-Groll and Malinovsky v3 p. 3 definition:
- If D is empty, the test T must be a subset of B.
- If D is nonempty, T must be a proper subset of D.
- If T is positive, D becomes T and D\T goes back to B (Result 1).
- If T is negative, D becomes D\T.
- A D of size 1 is classified defective.
- At each leaf, B and D must both be empty.

I also added a check that does not depend on these rules: every leaf must be reached by exactly one defect vector, so the tree really identifies every unit.

Results for `cert_N7_A.json`:
- 127 test nodes.
- 128/128 patterns are legal and leaf-consistent.
- E_tree equals the polynomial stated in F05, and E_tree(3/10,3/8) = 33126821/5120000.

So OPT_nested <= E_tree is justified.

## (d) Code audit of the Bernstein certificate
I read every function and found no bug:
- **`to_unit_box`:** the binomial expansion of (a0 + da*s)^i is correct.
- **`bernstein_coeffs`:** it uses b_k = sum_{i<=k} C(k,i)/C(n,i) c_i in each variable, which is the correct power-to-Bernstein conversion.
- **Degrees:** it uses the full degrees (deg_a, deg_b). There is no degree elevation, and none is needed.
- **Division:** the synthetic division is by (b - a) with root b = a. The recurrence c_{j-1} = d_j + a*c_j is correct, and the remainder must be identically 0. The sign is right: E_o - E_tree = (b-a)·quotient.
- **Certifier:** a box counts as certified only when every coefficient is > 0.

Independent re-derivation:
- I rebuilt Q_o from my simulation counts, divided by long division, and confirmed each quotient by multiplying it back.
- Divisibility holds for 35/35 orders. Q_o is identically 0 only for HLLHLLH and LHLHLLH.
- I computed the Bernstein coefficients by a different formula, the monomial blossom b_k = sum_r C(i,r)C(n-i,k-r)/C(n,k)·hi^r lo^(i-r). I checked the result by evaluating the Bernstein form against the power form at 3 random points per order.
- All coefficients are > 0 for 33/33 orders. The smallest minimum coefficient is 0.0557264 (HLLLHLH and LHLLHLH), which matches the certificate.

Minor, non-blocking points:
- The certificate's negative control (b) is trivially rejected because the shifted grid minimum is a corner.
- The FINDING's original "> 0.28" grid claim was wrong. The certifying agent already corrected it to about 0.0557, and I confirm 0.0557.

## (e) Exact spot checks
I took 2000 rational points with a < b, each inside the true interval by exact membership test:
- 1980 are uniform with denominator 10^7 on [0.29290, 0.38196].
- 20 are near-boundary or near-diagonal. Endpoint points are the tightest k/10^12 inside the irrational endpoints. Near-diagonal points have b - a down to 10^-12.

At each point I evaluated all 35 orders by direct pattern sums from the simulated test counts, which do not use the polynomials:
- 70000 (point, order) evaluations.
- Each one equals (b-a)(Q_o + a^2b(1-a)), with 0 failures.
- Q_o > 0 at every point for all 33 non-identity orders.
- The minimum over points of (GPTA* - E_tree)/(a^2 b(1-a)(b-a)) is exactly 1, which is the identity orders, as claimed.

## Negative controls (5/5 rejected)
1. The return-to-back GPTA variant changes GPTA*.
2. An illegal tree, with a B-unit tested while D is nonempty, is rejected.
3. A tree with one test deleted is rejected.
4. Q_LHLLHLH - 1/10 goes nonpositive at some sample point.
5. The doubled bound 2a^2b(1-a)(b-a) is violated.

## Open issues
- Everything here is same-model-family, so the evidence is correlated, and a human check is still needed.
- F05 holds only under the literal fixed-order reading of Def. 1, which I read in v3 myself. The published ASMBI and IEEE bodies were not read (see STATEMENT_FIDELITY).
- STATUS.md and the manuscript may still quote "> 0.28" or say "needs a second certificate". I did not edit them because they are outside my folder.
- SymPy is not installed, so `region_proof.py` and `f05_sympy_check.py` were not re-run.
