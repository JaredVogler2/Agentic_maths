# A certificate for every commensurate grid period

[Review manuscript](crystal.pdf) · [Stability](ROBUSTNESS.md) · [Model](MANUSCRIPT.md#2-model) · [Weights](results/global.json) · [Interval checker](scripts/verify_global.py) · [Integer checker](scripts/global_boxes.cpp) · [Review log](README.md)

**Computer-assisted proof for external review · 28 December 2026 UTC.** The ideal cubic SrTiO₃ array is the unique periodic minimum up to translation in the specified **discrete rigid-ion model**. Every nontranslate costs **more than 0.00495 eV per period cell**. The argument permits simultaneous movement of all ions and arbitrary finite period cells of the reference, including oblique ones. No bound is imposed on any dimension. The claim uses exact decimal parameters, the specified exclusion distances, the fixed grid and the stated conducting Ewald and Buckingham conventions. Global minimization over continuous positions or variable cell shapes is separate.

## 1. Statement and proof strategy

In grid units let Γ be any subgroup of finite index b in 4ℤ³. On ℤ³/Γ place b Sr, b Ti and 3b O as in [Section 2](MANUSCRIPT.md#2-model). The reference has Sr at 000, Ti at 222 and O at 022, 202 and 220 modulo four. A translate shifts all five residues by one vector. Let ΔE denote total energy increase over that reference per period cell. Count D shifts by four in the six signed coordinate directions that fail to reach the same species, summed over occupied sites and counting repeated endpoints with multiplicity. We show

- if D > 0 then ΔE > (0.00495/12) D eV,
- if D = 0 then every nontranslate has ΔE > 0.01 b eV.

Section 3 derives the uniform bound stated above and an extension to arbitrary period lattices of index 64b in ℤ³. Dividing the cell gap by b gives a gap per formula unit that need not be uniform. Larger bounds for some special cells remain useful.

The proof constructs a finite-range pair interaction V whose energy difference bounds the true difference from below. Three counting inequalities and sign tests give the bounds for V. The new ingredients are a 15-site inequality, displacements through maximum coordinate seven and a determinant test over the **entire** reciprocal cube. One set of weights covers all waves.

Use the [Fourier reduction](TUBES.md#1-from-placements-to-a-matrix-inequality), without restricting wave vectors to lines. For sorted nonnegative d let Yᵢⱼ(d) count pairs of species i,j at signed permutations of d, divided by the orbit size. Count all periodic lifts. For unlike species use the orientation i to j, so Yᵢⱼ = Yⱼᵢ. The energy of V is ½ ∑ Vᵢⱼ(d) Yᵢⱼ(d), summing both species indices. Its symbol V(q) uses the orbit average of cos(q·d) for each d. Denote the model symbol by H and set M = H − V in wave space. Species order is O, Sr, Ti.

For q ≠ 0 we prove M(q) positive semidefinite. At each nonzero primitive mode, meaning all coordinates are multiples of π/2, we also have M(q)A(q) = 0 where

    sᵢ = cos(2qᵢ),    f = s₁s₂s₃,    A(q) = (f(s₁+s₂+s₃), 1, f).

The reference amplitudes are bA there and zero at other nonzero modes. The populations fix the mode at the origin, so it cancels in every difference. Finite Fourier inversion now gives ΔE ≥ ΔE_V. This argument applies to every finite group of characters from Γ, regardless of cell shape.

## 2. A 15-site inequality

At every grid point take the center, the eight points (±1,±1,±1) and the six signed permutations of 002 relative to it. Retain oxygen and titanium labels and treat all other sites as blank. Assign six points to each titanium outside the center. For every pair of distinct sites add the entry below, listing the smaller shell first. Equal-shell rows are symmetric. Blank pairs and missing entries contribute zero. Both the radii and distances in the table are **squared**.

| Shells | Distance | OO | OTi | TiO | TiTi |
|---|---:|---:|---:|---:|---:|
| 0, 3 | 3 | 0 | −2 | 0 | 6 |
| 0, 4 | 4 | 0 | −6 | 0 | 0 |
| 3, 3 | 4 | 0 | −2 | −2 | 4 |
| 3, 3 | 12 | 0 | 0 | 0 | −6 |
| 3, 4 | 3 | 0 | −3 | −2 | 6 |
| 3, 4 | 11 | 5 | 4 | 1 | −4 |
| 4, 4 | 8 | 0 | 2 | 2 | 4 |
| 4, 4 | 16 | 0 | −6 | −6 | 0 |

**Local lemma.** The sum is nonnegative. The [integer enumeration](scripts/cluster_audit.py) visits each admissible ternary assignment exactly once, adding one site at a time. It only excludes oxygen pairs at squared separation less than five. This covers every feasible local pattern. Of [1,049,088 assignments](results/cluster_audit.txt), 624 give equality, including every translation of the reference.

Sum over all centers. The single-site terms give 84 b. For a fixed site pair, translation sums count oriented pairs at a fixed displacement. Grouping under signed permutations turns these counts into orbit averages. With T denoting Ti, the sum is

    F = 84 b + 2 ∑ xᵢⱼ(d) Yᵢⱼ(d) ≥ 0,

where the sum uses i ≤ j. The nonzero x are

| d | OO | OT | TT |
|---|---:|---:|---:|
| 002 | 0 | −42 | 24 |
| 004 | 0 | −18 | 0 |
| 022 | 0 | 24 | 24 |
| 111 | 0 | −68 | 96 |
| 113 | 60 | 60 | −48 |
| 222 | 0 | 0 | −12 |

For instance the OT terms at 002 come from six axial pairs with the center and the twelve edges of the cube with both assignments. They total −36 − 48 = −84, or 2x. The proof uses the infinite periodic lift. Coincidences modulo Γ impose further restrictions on local assignments. Equivalently replicate into a sufficiently large rectangular period and divide counts by the replication index.

## 3. Real-space bounds

The [weight file](results/global.json) has 120 rows in lexicographic order on sorted triples from 0 through 7. Its six columns are OO, OSr, OTi, SrSr, SrTi, TiTi. Correct the 33 designated entries by the [primitive kernel and slope equations](TUBES.md#5-enforcing-exact-zeros-and-checking-the-intervals). These define V exactly via the analytic symbol. Interval linear algebra bounds each correction by 4 × 10⁻⁹ in absolute value. The [direct Ewald calculation](scripts/primitive.py) now solves these equations with an exact rational inverse. The earlier axial reduction serves as an [independent comparison of the corrections](results/primitive.txt).

For sign checks subtract the nonnegative multiplier `cluster` times F/24 from the energy of V. Since F vanishes in the reference, the adjusted difference is a lower bound. Ignoring the constant, this subtracts `cluster` times x/(6m) from each matrix entry, where m is one for identical species and two otherwise. Also add the left sides of the [Ti neighborhood](LOCAL_PACKING.md) and [oxygen-centered](SLABS.md#2-a-second-packing-inequality) inequalities times half of their respective nonnegative multipliers `packing` and `corner`. Those left sides are maximized at the reference. The Ti neighborhood inequality extends to oblique or short periods by replication. Only the original corrected V enters the Fourier comparison.

The [sign checker](scripts/verify_tubes.py) compares adjusted coefficients with reference occupancy. An exclusion fixes a pair count at zero, including unlike pairs at coincident sites. The like-species zero-displacement term is fixed by composition. Every other Y lies between zero and the smaller species population. At a reference count of zero the adjusted coefficient is nonnegative. At a reference count equal to its upper bound the coefficient is negative. The only intermediate reference counts occur for OO when all coordinates are even with exactly two congruent to 2 modulo four. Those coefficients vanish exactly. The permitted additional zeros at maximum coordinate seven are all on displacements absent from the reference.

At 004 all three diagonal coefficients are strictly below −0.00495. The orbit contains six directions, so the adjusted difference is strictly above (0.00495/12) D when D > 0. When D = 0 every occupied residue of each species is complete. Translate Sr to 000. If Ti is outside 222, the folded SrTi coefficients give a contribution above 0.01 b. Otherwise the folded SrO coefficients give that bound for each off-support O residue still allowed by the exclusions. An oxygen of type 122 would be adjacent to Ti and is forbidden. The [folding rule](PLANES.md#short-range-inequalities) divides each grouped weight by the number of distinct signed residues in its class. Occupying only the specified residues forces the reference by composition.

### From broken shifts to a uniform gap

Call an axis active when its shift by four changes at least one species indicator. For each axis j the shift permutes sites in cycles of a common length dⱼ. It divides b since the shift belongs to the group 4ℤ³/Γ. A species affected on that axis cannot have exactly one partially occupied cycle, since its population is a multiple of dⱼ. Each partial cycle contributes at least two failed signed shifts. Thus an active axis contributes at least four to D.

If all axes are active then D ≥ 12. If only one or two axes are active, the indicators are invariant along an inactive axis. The [three-plane certificate](PLANES.md) then gives ΔE > (0.173/12) D for D ≥ 4. Combining these cases and the D = 0 result proves the uniform strict bound of 0.00495 eV.

### Other periods at the same density

Let Γ now have index 64b in ℤ³ with b integral but Γ not contained in 4ℤ³. Compare to b times the primitive reference energy. Lift to Γ′ = Γ ∩ 4ℤ³. Pair counts, D and energies scale by the index [Γ : Γ′]. For the conducting Ewald convention this follows directly by period replication. The direct sum repeats and structure factors on new characters vanish unless the character descends to the old group. Surviving amplitudes scale by the replication index and the reciprocal prefactor by its inverse.

Consequently the D-dependent bounds apply per original cell. For a given axis, if dⱼ divides b use the preceding cycle argument. Otherwise both Sr and Ti have at least one partial cycle each, still giving four failures. A reference translate cannot have period Γ since its Sr array has period lattice exactly 4ℤ³. Hence every such placement exceeds the reference energy at equal density by more than 0.00495 eV per original cell.

## 4. Controlling the whole reciprocal cube

By sign changes and permutations it suffices to test [0,π]³ up to coordinate permutation. On each axis divide the interval into four equal parts. This leaves 20 tiles. Each has a unique corner at which all coordinates are multiples of π/2. Let

    r = qᵀq,     P(q) = r det M(q).

We prove P strictly positive except at nonzero primitive corners. Every tile with its distinguished corner removed is connected. The real symmetric M is continuous there. Its determinant cannot vanish, so no individual eigenvalue can change sign. At one interior node of each tile the [interval computation](scripts/verify_global.py) verifies all three leading principal minors positive. Hence M is positive definite throughout that punctured tile. Taking limits gives positive semidefiniteness at the nonzero primitive corners. No statement at the pole is needed.

### Analytic bounds

As in the [plane proof](PLANES.md#2-analytic-functions-to-certify), r uses the bilinear square even for complex arguments. At dimensionless Ewald split 0.55 write

    M = G + E ZZᵀ/r,    E = (4πK/h) exp(−r/1.21),    Z = (−2,2,4).

G contains every term except the central reciprocal term. At most one column of this rank-one term survives determinant expansion. Thus P extends analytically across r = 0 wherever G is analytic.

Use three products of Bernstein ellipses on each tile. Choose one coordinate with parameter 7 and the other two with parameter 2. For parameter ρ the absolute imaginary part is at most π(ρ−1/ρ)/16 and the real part extends at most π(ρ+1/ρ−2)/16 beyond its interval. These bounds are 1.35 and 1.02 on the chosen axis, 0.30 and 0.10 on each other axis. Thus |r| < 50 and |E| < 1,200.

1. For the truncated direct sum, including the self constant, Buckingham terms and −V, take absolute orbit coefficients times exp(1.35 d₃ + 0.30(d₁+d₂)) for sorted d. This dominates the three complex cosines for any choice of long axis. The checker sums the budget through maximum component 25 and obtains less than 900,000 per entry. At maximum component m ≥ 26 the omitted direct part per entry is bounded by 16 · 15 (24m²+2) exp(−0.3025m²+2m)/m. Twice the first term is less than one. The successive ratios are below 1/2.
2. A noncentral reciprocal lift of maximum index m ≥ 1 has squared length whose real part exceeds ((2m−1)π−1.02)²−2.01 > 2. Indeed the sum of squared imaginary parts is below 2.01. The first shell costs at most 26 · 200 · 16/2 per entry. For m ≥ 2 put the same lower bound on the real part into both exponential and denominator, with 24m²+2 lifts. Twice the m = 2 bound is below one, with successive ratios below 1/2.
3. This proves normal convergence and |Gᵢⱼ| < 10⁶. With C = 10⁶ the rank-one expansion gives |P| ≤ 6·50 C³ + 18·1200·16 C² < 10²¹ on each product.

For real nodal evaluations the exterior direct bound omits the factor exp(2m). Retain reciprocal indices through maximum component two, skipping terms of squared length greater than 210. The skipped internal terms cost at most 125·200 exp(−210/1.21)/210 before charge multiplication. For m ≥ 3 use (24m²+2)·200 exp(−u/1.21)/u with u = ((2m−1)π)². The total omitted scalar error, doubling each first exterior term, is less than 10⁻⁶⁵. The checker uses this enclosure before multiplying by charges. All interpolation nodes are interior.

### Interpolation including exact zeros

Orient the three unit coordinates u,v,w so the unique primitive corner occurs at (0,0,0). Interpolate P in each coordinate at the N = 48 shifted roots of the Chebyshev polynomial T_N. Write Q for the resulting tensor polynomial. On the product with parameter 7 on the first axis, the Chebyshev coefficient at indices i,j,k has magnitude at most

    8 · 10²¹ · 7⁻ⁱ · 2⁻ʲ · 2⁻ᵏ.

This follows by Laurent expansion on the three circles and combining opposite powers, as in the [two-variable argument](PLANES.md#3-tensor-interpolation-and-the-kernel-corners). Use the permuted parameter products as needed for the other axes.

At these roots a mode of degree at least N aliases to zero or a signed mode of degree below N. By the shifted Markov inequality, the difference of original and aliased tensor products and each derivative through order two is bounded by 8 max(i,j,k)⁴ on the unit tile. In the tail i = N+l bound the fourth power by N⁴ exp(4(l+j+k)/N). The geometric sum factor is (1−a/7)⁻¹(1−a/2)⁻² < 6 with a = exp(4/N). Counting all three tails gives the following bound for the interpolation error and each such derivative.

    3 · 8 · 8 · 6 · 10²¹ N⁴ / 7ᴺ < ε = 10⁻⁷.

On the tile containing the pole use the lower polynomial Q − ε. On all 19 other tiles P and its first derivatives vanish at the primitive corner. Indeed M has the prescribed nonzero kernel vector A, so its adjugate is proportional to AAᵀ, possibly zero. The six slope equations impose AᵀM′A = 0 when differentiating a coordinate at π/2. The derivatives at 0 and π vanish by reflection and periodicity. All permutations follow by symmetry. Thus Taylor's formula for P − Q bounds P below by

    Q(u,v,w) − Q(0) − (u,v,w)·∇Q(0) − 2ε(u²+v²+w²).

The second-order error costs at most ε(u+v+w)²/2, covered by this subtraction. The checker inverts the one-dimensional Bernstein collocation matrix with 320-bit Arb intervals and applies the inverse on each axis. For n = N−1, the degree-n coefficients of u and u² at index i are i/n and i(i−1)/(n(n−1)). This gives the displayed subtraction in coefficient space. The constant coefficient and the three adjacent first coefficients are exactly zero.

### Integer positivity test

Multiply every lower coefficient by 10⁹ and take the floor of its lower endpoint. This operation can only decrease the scaled polynomial since Bernstein basis functions are nonnegative. The [C++ checker](scripts/global_boxes.cpp) uses de Casteljau subdivision at one half, cycling the axes. Each integer average rounds down. Every resulting child polynomial is therefore a lower bound on the corresponding parent restriction. Optional doubling on the corner path is a positive rescaling, preserving the positivity implication.

On a box away from the distinguished zero every coefficient must be positive or the checker subdivides. At the zero it checks the four exact zeros again and takes bounds on the Hessian throughout the box. In local unit coordinates and with a common factor n removed, each diagonal is bounded below by (n−1) times the smallest pure forward second difference in its direction. Off-diagonal ranges are n times the extrema of the mixed differences. The checker tests all eight symmetric matrices with the lower diagonals and endpoint choices for the off-diagonal intervals. If each passes Sylvester's criterion, convexity and diagonal monotonicity give positive definite Hessians throughout. Integration twice along each ray from the zero proves strict positivity elsewhere.

Every input integer is strictly between −2⁶⁰ and 2⁶⁰. Midpoints and second differences fit signed 64-bit arithmetic, with each doubling checked before use. Hessian products use GMP integers. An uncertified leaf at depth 66 raises an error. The [completed replay](results/global.txt) used **581 terminal boxes** and reached depth 27 at most. No numerical optimization assumption enters this proof.

## 5. Reproduction and independent tests

From this directory use Bash, Python 3.12 with assertions enabled, python-flint 0.9.0, a C++17 compiler and GMP with development headers. The last check additionally uses NumPy 2.3.5. Passing 3 to the global checker runs three workers on Linux. Omit the number for a serial run. The first two commands below the environment setup check the local neighborhoods, and the next two recheck the older packing and three-plane results used here.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
python3 -B scripts/cluster_audit.py | diff -u results/cluster_audit.txt -
python3 -B scripts/check_slabs.py
python3 -B scripts/local_packing.py | diff -u results/local_packing.txt -
python3 -B scripts/verify_planes.py results/planes.json | diff -u results/planes.txt -
g++ -O3 -std=c++17 scripts/global_boxes.cpp -o "$d/boxes" -lgmpxx -lgmp
python3 -B scripts/verify_global.py results/global.json "$d/boxes" 3 | diff -u results/global.txt -
python3 -B scripts/field_audit.py results/global.json | diff -u results/field_audit.txt -
```

The [separate numerical calculation](scripts/field_audit.py) uses signed lifts, direct phase evaluation and a different Ewald split. The [results](results/field_audit.txt) cover all 20,824 nonzero frequency representatives of a 96³ cell, four challenge points and 4,096 random frequencies. This checks the analytic implementation at samples. The proof of positivity between them relies on the interval bounds. A second internal reader independently enumerated the local configurations using bit masks and reproduced all 581 leaf counts and depths from the rounded lower coefficients using array arithmetic. These checks still share inputs. Human specialist review and external confirmation are pending.

### How the certificate was found

The 15-site inequality was selected by seeking linear combinations of shell and pair counts that are nonnegative on every allowed local assignment, tight at the reference and violated by a relaxed set of pair counts. Its final rational form is verified independently by the enumeration above. The comparison search enlarged the displacement set and refined frequency samples near small residual eigenvalues. An earlier candidate passed the coarse tests but failed on tile (0,1,1) near (0,0.481π,0.481π). Adding three diagonal points and refitting removed the failure.

For an optional refit, [651 angular triples](results/global_nodes.txt) in radians record the final solver input. Some boundary values are rounded slightly above π and are harmless in the exploratory cosine sum. The search uses SciPy 1.17.0 and Clarabel 0.11.1 with the other dependencies above. Clarabel reported `AlmostSolved`. A local refit reproduced the file byte for byte. Other platforms can yield different candidates. Any replacement must pass the interval checker.

```bash
python3 -B scripts/search_global.py results/global_nodes.txt "$d/refit.json"
python3 -B scripts/verify_global.py "$d/refit.json" "$d/boxes" 3
```

The proof leaves the sharp energy gap, changes of potential parameters, continuous global optimization and physical validation open. No priority claim is made.
