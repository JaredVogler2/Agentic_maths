# F05 second certificate: Bernstein-basis positivity (2026-10-03)

Reproduce: `python3 f05_bernstein.py` (Python 3 standard library only, exact `fractions.Fraction`; about 5 s, one core).
Output: `f05_bernstein.out`. sha256: script `fc1e20ae…0006`, output `3354db0d…2c58`, `../cert_N7_A.json` `41a3fe97…b9b8`.

## What it does
It shares no code with `red_team/redteam_minN_2026-10-03/` (interval subdivision) or `../f05_sympy_2026-10-03/`. It
does not use SymPy. It has its own bivariate polynomial arithmetic over Q.

0. **Rational outer box.** LO = 29289/100000 and HI = 38197/100000. Exact squaring proves LO <= 1-1/sqrt2
   ((1-LO)^2 >= 1/2) and HI >= (3-sqrt5)/2 ((3-2HI)^2 <= 5).
1. **GPTA.** E[GPTA,o](a,b) is computed for all 35 value-orders of {a^4,b^3} from Malinovsky 2020 Def. 1:
   - test the first pair;
   - if the pair is positive, test the unit with the smaller p (on a tie, the choice does not matter);
   - if that unit is defective, the partner returns to the FRONT with its prior p;
   - if that unit is good, the partner is defective by deduction;
   - a lone unit is tested alone.

   Cross-check at (3/10,3/8): a separate numeric recursion was run on all 5040 unit permutations. Each value equals
   its value-order polynomial, and the minimum is GPTA* = 33135893/5120000 (the F01 value).
2. **E_tree from the tree definition.** All 2^7 = 128 defect patterns are walked through `cert_N7_A.json`, counting
   tests and weighting each pattern by its probability as a polynomial. The same walk checks two things on every
   path: Sobel-Groll nested legality of every test, and that the leaf classifies all 7 units correctly. Both hold
   for 128/128 patterns. E_tree equals the polynomial stated in F05 exactly, and E_tree(3/10,3/8) = 33126821/5120000
   (the F01 value).
3. **Q_o.** Q_o = (E_o - E_tree)/(b-a) - a^2 b(1-a) is computed by exact synthetic division in b, with the remainder
   required to be identically 0. The division is exact for 35/35 orders.
4. **Bernstein certificate.** Each Q_o is mapped from the box [LO,HI]^2 to [0,1]^2, and its tensor Bernstein
   coefficients of degree (deg_a, deg_b) are computed exactly. If all coefficients are > 0, then Q_o > 0 on the box.
   The code bisects a box when a coefficient is <= 0, but that was never needed.

## Results
- Q_o is identically 0 for exactly 2 orders: **LHLHLLH** and **HLLHLLH**.
- For the other **33/33** orders, every Bernstein coefficient on the single box [LO,HI]^2 is strictly positive. This
  took 33 boxes in total, with no subdivision.
- **Certified domain:** the whole square [29289/100000, 38197/100000]^2. It contains the closed region
  1-1/sqrt2 <= a, b <= (3-sqrt5)/2, so it covers the F05 triangle a < b and also a >= b.
- For every order, the smallest Bernstein coefficient equals Q_o at a corner of the box, so it is the exact minimum
  of Q_o on the box.
- The overall minimum over the 33 orders is about 0.0557 (orders LHLLHLH and HLLLHLH, at a = b = HI).

Conclusion: for every value-order o, E_o - E_tree = (b-a)(a^2 b(1-a) + Q_o) with Q_o >= 0 on the box. Because the
tree is a legal nested procedure, OPT_nested <= E_tree, so GPTA* - OPT_nested >= a^2 b(1-a)(b-a) for
1-1/sqrt2 <= a < b <= (3-sqrt5)/2.

## Negative controls (10/10 rejected)
1. Q_LLHLLHH - 3/10 is rejected: there is a corner with a nonpositive value, -0.01416 at (LO,HI).
2. Q_o - (grid minimum + 1/100) is rejected for 33/33 orders.
3. Q_o - 10^-6 is rejected for both identity orders.
4. A wrong E_tree with 3ab replaced by 4ab is not divisible by (b-a) for 35/35 orders.
5. The wrong E_tree E_tree + (b-a) fails certification for 29/35 orders.
6. E_tree with a and b swapped fails certification for 35/35 orders. It is still divisible, because all costs agree
   at a = b.
7. Two mutated trees are flagged as illegal or misclassifying (32/128 patterns legal).
8. A wrong GPTA rule (testing the larger-p unit) breaks the LHLHLLH identity.

## Caveats
- **Correction for FINDING.md.** The F05 text said "> 0.28 on a 61 x 61 grid" for the 33 orders. Its own
  `f05_sympy_check.out` shows a grid minimum of 0.056 (LHLLHLH/HLLLHLH), and this run gives an exact box minimum of
  about 0.0557. The bound still holds; only that number in the text was wrong.
- **Correlated evidence.** This certificate, the interval proof and the SymPy check were all written by agents of the
  same model family and rest on the same reading of Def. 1 (the returned unit goes to the front). Each was derived
  from the written definition, but they are not independent in the sense a human check would be.
- **SymPy not installed.** SymPy is not installed in this environment, so `region_proof.py` and `f05_sympy_check.py`
  were not re-run here.
