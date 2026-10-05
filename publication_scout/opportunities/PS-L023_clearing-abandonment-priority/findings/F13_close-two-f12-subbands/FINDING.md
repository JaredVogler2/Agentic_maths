# F13 — Two recurrence certificates shrink both F12 open bands

Opportunity: PS-L023 · Date found: 2026-10-05 · Label: `PROOF_DRAFT` · Track: P

## Claim

Assume the common-lifetime case γ1=γ2=γ and conditions (C).  On the strip `n1 <= 2`, F12 already proves
sufficiency outside two bands.  The same F12 recurrence now closes two nontrivial subregions *inside* those bands:

1. **Low-service subregion of O-A:** `mu2 < mu1 <= gamma/2`.
2. **High-product subregion of O-B:** `mu2 + gamma < mu1 < mu2 + 2 gamma` and
   `mu1 (mu1 - mu2 - gamma) >= 2 gamma^2`.

Equivalently, after normalising γ=1 and writing `a=mu1/gamma`, `b=mu2/gamma`,
`c1=(b+1)/(a+1)`, the threshold satisfies
`T(2,n) < c1` for every `n>=1` in either region.  Hence SP1 is optimal from every initial state with
`n1<=2` there.

This is a **partial closure**, not a proof of the full common-lifetime conjecture.

## Proof

F12 derives, for `Z_n = B(2,n)-c1 L(2)`,
`
(n+a+1)(n+b+1) kappa(n-1) Z_n
 = (n-1)(n+b+1) kappa(n) Z_{n-1} + sigma_1(n),
`
where `kappa` is quadratic and
`sigma_1(n) = -2(a-b) N1(n)/((a+1)^2(b+1)(b+2))`.
Also
`
Z_1 = -2(a-b)/((a+1)^2(a+2)(b+2)) < 0
`
whenever `a>b`.  Therefore it is enough to prove `kappa(n)>0` for all `n>=1` and
`N1(n)>=0` for all `n>=2`.

### A*.  0 < b < a <= 1/2

Write
`a=1/(2+s)`, `b=1/((2+s)(1+u))`, with `s>=0`, `u>0`.
The exact symbolic expansion of `kappa(1)` has 24 monomials and **no negative coefficient**
(denominator `(s+2)^5(u+1)^3`), so `kappa(1)>0`.

F12 gives
`kappa(0)=ab(a+1)(b+1)(a-b-1)<0` and leading coefficient
`A2=(a-1)(a(a-b-1)-2)>0`.
Thus the first forward difference is positive,
`kappa(1)-kappa(0)>0`; because `kappa` is a convex quadratic, all later forward differences are larger.
Hence `kappa(n)>0` for every `n>=1`.

Under the same substitution and `n=k+2`, the numerator of `N1` has 192 monomials and no negative coefficient
(denominator `(s+2)^7(u+1)^5`).  Hence `N1(n)>=0` for every `n>=2`.
The recurrence is therefore
`Z_n = positive * Z_{n-1} + nonpositive`; since `Z_1<0`, induction gives `Z_n<0`.

### B*.  b+1 < a < b+2 and a(a-b-1) >= 2

Put `d=a-b-1 in (0,1)`, `q=ad-2>=0`, and parameterise `d=1/(1+s)`.
Then
`a=(q+2)(s+1)` and
`b=(q+2)(s+1)-1-1/(s+1)>0`.

For `kappa(n)=A2 n^2+A1 n+A0`:
- `A0=ab(a+1)(b+1)d>0`;
- `A2=q(qs+q+2s+1)>=0`;
- the exact expansion of `A1` has 11 monomials and no negative coefficient.

Thus `kappa(n)>0` for all `n>=0`.
With `n=k+2`, the numerator of `N1` has 223 monomials and no negative coefficient
(denominator `(s+1)^4`), so again the recurrence preserves strict negativity from `Z_1<0`.

Restoring dimensions, `a(a-b-1)>=2` is exactly
`mu1(mu1-mu2-gamma)>=2 gamma^2`.

## Verification

Reproducible checker:
`work/A7_close_subbands_2026-10-05/verify_subbands.py`.

The symbolic certificates report:
- A*: `kappa(1)` 24 terms, 0 negative; `N1(k+2)` 192 terms, 0 negative.
- B*: `A1` 11 terms, 0 negative; `N1(k+2)` 223 terms, 0 negative; exact `A2=q(qs+q+2s+1)`.

A second, direct exact-rational evaluator computes `B(2,n)` from the signed Beta-mixture formula rather than
from the affine recurrence.  It found no violation of `B(2,n)<c1 L(2)` in:
- 40 seeded A* parameter sets x 400 states = 16,000 exact states;
- 40 seeded B* parameter sets x 400 states = 16,000 exact states;
- five boundary-adjacent A* sets x 1,200 states = 6,000 exact states;
- five boundary-adjacent B* sets x 1,200 states = 6,000 exact states.

Total new direct exact checks: **44,000 states; 0 failures**.
The existing F12 recurrence and its agreement with a separately written optimal DP remain dependencies.

## What remains open

Combining F12 and F13 leaves, on `n1<=2`:
- residual O-A: `mu2 < mu1 < gamma` with `mu1 > gamma/2`;
- residual O-B: `mu2+gamma < mu1 < mu2+2gamma` with
  `mu1(mu1-mu2-gamma) < 2 gamma^2`.

The natural next attack is to derive a transition invariant or sharper upper bound for the remaining sign-change
windows, rather than extending brute-force grids.

## Novelty / competition note

A bounded 2026-10-05 web recheck on the exact Chen-Gayon-Lemaire title, strict-priority/abandonment keywords, and
the Argon-Ziya-Righter lineage surfaced the original Operations Research paper and no later paper resolving these
common-lifetime subregions.  This is not a substitute for the outstanding specialist forward-citation audit and
the unread Jacobson sources.

## Evidence status

`PROOF_DRAFT`.  The algebra is exact and independently stress-tested, but F13 has not yet had an uncorrelated
hostile proof review.  No ladder promotion is claimed.
