# PS-L023 blind independent replication (2026-10-03), Node.js + BigInt exact rationals

Inputs read: deep_dive.md section 1; "## Claim" sections of F01, F02, F04, F07. No code in work/, verification/ or red_team/
was read. Table 1 parameters were taken from S1 (hal-03824928 author version, downloaded from hal.science, inspected as
full text via pdftotext, Table 1 on p. 6). The model/DP was derived from the quoted model text in deep_dive.md section 1:
  Wu(k) = [mu_u R(k) + k1 g1 Wu(k-e1) + k2 g2 Wu(k-e2)] / (mu_u + k1 g1 + k2 g2),  Wu(0) = 0,
  R(m) = max_{u: m_u >= 1} [w_u + Wu(m - e_u)],  R(0) = 0,  Delta(m) = [w1 + W1(m-e1)] - [w2 + W2(m-e2)].
Ties broken toward SP1 (irrelevant for values). All arithmetic exact (BigInt numerator/denominator, gcd-reduced).

Files: q.js (rationals + DP), table1.js (F01a), f04.js (F04), f07.js (F07), f02.js (F02 slice); *_output.txt / *.json are results.
Caveat: the replicator is the same model family as the original agents (correlated evidence), and recovered the
argument conventions of L(n; ., .) and psi from the claim text by matching small cases (F07 item 4: psi(n-1) taken as the
product over i = 0..n-1, which agrees exactly; the i = 1..n-1 reading was not tested). It is the only reading consistent with item 1 at g1 = g2.

## Results (all exact; verdict AGREES on every check, 0 disagreements)
- F01(a) Table 1, box 40x40 (4,800 Delta values): C1 margins 340507/10^8, 108361/10^8, 122811/(2.5*10^7) exact match;
  C2 margins 7.396e-4, 7.667e-3, 3.526e-3 match; first violating states (1,3),(2,2),(3,1) [Delta(1,3) = -2.7817e-4];
  (1,3),(1,4),(2,3) [-8.2923e-4]; g1>g2: exactly 2 of 1600 states, (10,1),(11,1) [-7.9544e-6]. table1_N40_output.txt.
- F04: 600 random rational parameter sets (2 seeds), n = 1..100: 60,000 checks; B_DP(n) = w1 - w2 L(n) exactly 60,000/60,000;
  Delta(1,n) <= B(n) 60,000/60,000 (never tight). C1 false in 385 sets; n* <= 100 in 333; Delta(1,n*) < 0 in 333/333.
  L closed form = recursion 100/100. 17 C1-true sets have some B(n) < 0; all 17 have C2 false (not a claim violation).
- F07 (200 sets, n <= 80, g1 = g2 random): edge B identity 6,964/6,964, edge A identity 7,175/7,175 (checked up to and
  including the first edge violation; beyond it the identities never hold, 0/9,036 and 0/8,825, as the claim's
  qualifier implies); Q(n) between a/b and (a+1)/(b+1) 16,000/16,000; (b+1)M(n) <= max(b/a,(b+1)/(a+1)) 16,000/16,000;
  edge B with (C) true: 0 violations in 6,800 states. Item 4 (g1 != g2, 200 sets): 6,435/6,435.
- F02 slice: same generator gives 3,090 distinct points; every 10th point (309), reduced domain [0..30]^2 U
  {min<=2, max<=300}: 611,820 Delta values; 157 (C)-true points, 0 violations; 4 ties, all only at (1,1), tie iff C2
  tight (0 mismatches); 152 (C)-false points: 150 violate in domain (all first on an edge), 137 C2-false all first at (1,1),
  2 without violation in the reduced domain (consistent with F02's statement that some boundary points violate far out).
