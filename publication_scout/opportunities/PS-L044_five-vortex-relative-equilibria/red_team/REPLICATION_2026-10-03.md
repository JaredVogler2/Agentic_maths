# PS-L044 red-team replication, 2026-10-03 (run claude/jolly-faraday-ajtslt)

Role: blind replicator and red team (brief §9.4). I did not open or import any code file under `work/` or
`verification/`. The only input from the discovery agent was the text of its report. All verification here was done
by one model family (Claude), the same family as the discovery agent, so the agreement is **correlated evidence**.

## Overall verdict

The report **REPLICATES** on every checked claim. I found no missed configuration and no bug. For N = 5:

- there are 5 classes;
- the pentagon and the centred square are the only stable ones;
- E−, E+ and the collinear class are unstable, with Morse indices 1, 2 and 3.

I found two small wording issues and one gap in scope; none of them changes a result (see "Red-team findings").
Completeness of the list is still **not** proved by me. Like the report, it rests on Wang's exact proof
(arXiv:2610.00358), which I did not re-run. My global Euler-characteristic count agrees with the list.

## Method (differs from the discovery agent's)

| Step | Discovery agent (as reported) | This replication |
|---|---|---|
| Search | multistart Newton, 4000 starts | (A) gradient flow (L-BFGS) of the unconstrained invariant function F = H + (N(N−1)/4)·log I_c, giving minima; (B) eigenvector following that targets a prescribed Morse index k = 1…2N−4 from random starts, giving saddles of index k |
| Existence certificate | python-flint, Krawczyk on (∇U + μJx, y_g − c), multiplier formulation | **mpmath.iv** at 200 bits, Krawczyk on a square 9×9 system. The y-equation of the gauged vortex is **dropped**, which is justified by the angular-momentum identity Σ(x_i R_iy − y_i R_ix) ≡ 0 (checked symbolically). There is no multiplier. |
| Morse index | bordered Hessian, exact congruence plus Gershgorin, index = (#positive − 4) | Hessian of the scale-invariant F on R^10. Its kernel contains the 4 symmetry generators. The inertia of S = Eᵀ·HessF(box)·E is computed with a fixed exact 10×6 matrix E and an interval LDLᵀ (Sylvester). If S is nonsingular, then rank HessF = 6 exactly (non-degenerate modulo symmetry). |
| Stability | Morse index plus Roberts 2013/2018; float eigenvalues | (i) the certified Morse index; (ii) **direct certificates** that do not depend on Roberts: Krawczyk enclosures of real positive eigenvalues of A = J·Hess(H+I), with A an interval matrix (instability); certified positive-definiteness of Hess(H+I) on the complement of the rotation generator, so the conserved L = H + I is a Lyapunov function modulo rotation (stability) |
| Global check | none reported | Poincaré–Hopf/Morse count on the shape space M_{0,N+1} |

Normalisation: Σ_{j≠i} 1/(z_i − z_j) = 2·conj(z_i), the same as the report's. This forces Σz = 0 and I = N(N−1)/4. Δ := Π_{i<j} r_ij².

## Results for N = 5

**Search** (`search_N5_output.txt`): 8000 starts gave 5000 converged runs and exactly 5 classes.
- Gradient flow, 2000 starts: pentagon 1583, centred square 417. No other local minimum was found.
- Eigenvector following targeting index 1, 2 and 3 (1000 starts each): every run converged. Index 1 always gave E−, index 2 always gave E+, and index 3 always gave the collinear class.
- Targeting index 4, 5 and 6 (1000 starts each): **0 of 3000 converged**. No critical point of index ≥ 4 was seen.

This is not a completeness proof.

**Certification** (`certify_N5_output.txt`): Krawczyk passed for 5 of 5 classes at box radius 1e-30. The x_0 enclosure is ≥ 1.0 in every box, so dropping the equation is legitimate. The 5 Δ enclosures are pairwise disjoint, so these are 5 distinct classes.

| Class | Δ enclosure | Exact or quoted value | Certified index (pos, neg) | Hess(H+I) mod rotation | Certified real eigenvalues > 0 of J·Hess(H+I) | Symmetry (rotations + reflections) |
|---|---|---|---|---|---|---|
| Regular pentagon | 3125.0 ± 1e-25 | 5⁵ ✓ | 0 (6,0) | PD (9,0), so stable | none (float spectrum: ±2i double, ±√3 i double, plus a 0 Jordan block) | 5 + 5 |
| Centred square | 2384.185791015625 ± 7e-26 | 5¹⁰/2¹² ✓ | 0 (6,0); smallest pivot 0.2111 | PD (9,0), so stable | none (float: ±2i, ±1.9596i, ±0.8944i ×2) | 4 + 4 |
| E− | 2347.838167527395739014 ± 8e-26 | quoted 2347.838167527… ✓ | 1 (5,1) | (8,1) | 1.19774405399512 ± 1e-20 | 1 + 1 |
| E+ | 801.559584831220712016 ± 3e-26 | quoted 801.559584831… ✓ | 2 (4,2) | (7,2) | 4.13468500324973, 2.73161444714672 (± 1e-20) | 1 + 1 |
| Collinear | 82.3974609375 ± 3e-27 | 84375/1024 ✓; the x-coordinates equal the zeros of H₅/√2 | 3 (3,3) | (6,3) | 7.74596669241483 (=√60), 5.65685424949238 (=√32), 3.46410161513775 (=√12) | 2 + 2 |

- The float max Re values (1.20, 4.13, 7.75) agree exactly with the report's numbers in my normalisation, the linearisation J·Hess(H + I).
- The number of certified real eigenvalue pairs equals the Morse index for all five classes. This fits Roberts 2018 (see below).

**Self-checks** (`selfcheck_output.txt`; it prints "CHECKED: 1 identity + 1 translation identity, 5 Delta values, 5 symmetry groups, 1 Euler count"):
- **Euler count:** Σ (−1)^index × (number of labelled points in the shape space) = 24 + 30 − 60 − 120 + 120 = **−6**, which equals χ(M_{0,6}) = −3!.
  - Here H is proper and bounded below on M_{0,6}, because H → +∞ at collisions on the I-sphere, so Poincaré–Hopf applies.
  - A missing non-degenerate class could therefore only hide inside a combination contributing 0, such as an asymmetric index-1/index-2 pair. The count does not rule that out.
- **Morse inequalities:** with b = (1, 9, 26, 24), from P(t) = (1+2t)(1+3t)(1+4t) (UNVERIFIED_FROM_MEMORY: Arnold's Poincaré polynomial Π(1+kt) for F_n(ℂ), divided by (1+t)), both the weak and the strong inequalities hold. The critical counts by index are (54, 120, 120, 60).
- **Controls:**
  - N = 3: equilateral index 0, collinear index 1, χ check −1 ✓.
  - N = 4: square index 0 and collinear index 2 certified. The centred triangle has float shape-Hessian eigenvalues (0, 0, 4, 4) in my sign convention. This is degenerate, and is the negative of the report's (−4, −4, 0, 0) for U = −(H + I), so the two agree.

## Verdict per claim

| # | Claim in the report | Verdict |
|---|---|---|
| 1 | All 5 classes are genuine and non-degenerate (Krawczyk at radius 1e-30) | **REPLICATED** with an independent reduction and interval library |
| 2 | Δ values: 3125, 5¹⁰/2¹², 2347.838167527…, 801.559584831…, 84375/1024; the enclosures are pairwise disjoint | **REPLICATED** (the exact values lie inside my enclosures; the decimals agree) |
| 3 | Morse indices 0, 0, 1, 2, 3 | **REPLICATED** (certified, different reduction) |
| 4 | Stable: pentagon and centred square only; E−, E+ and collinear unstable | **REPLICATED** for the 5 listed classes, by direct certificates that do not use Roberts's theorems: Lyapunov stability modulo rotation for the two minima, and a real positive eigenvalue (spectral, hence nonlinear, instability) for the other three. Completeness is still taken from Wang. |
| 5 | Float max Re: 1.20, 4.13, 7.75 | **REPLICATED** (1.1977, 4.1347, 7.7460) |
| 6 | 5 classes up to rotation and relabelling, and still 5 with reflection, since every class has a mirror-symmetric representative | **REPLICATED**. Each class has at least one reflection symmetry, so each mirror image is equivalent under rotation and relabelling. The two non-classical classes, E− and E+, have symmetry group exactly {id, one reflection}: they have no C2 rotation, so a reflection pair cannot hide there. |
| 7 | Float multistart reproduces exactly 5 classes | **REPLICATED** by different search methods (8000 starts). The hit-count proportions differ, as expected for different methods. |
| 8 | Roberts 2018: Morse index = number of real eigenvalue pairs (it was UNVERIFIED_FROM_MEMORY in the report) | **REPLICATED / now verified.** The arXiv:1709.01242 abstract (ARMA 228 (2018) 209–236) states it for positive circulations. Independently, my certified count of real pairs equals the index in all 5 cases. |
| 9 | Roberts 2013: linear stability ⇔ non-degenerate minimum, and linear stability implies nonlinear stability | **Abstract verified** (arXiv:1301.6194, SIADS 12 (2013) 1114–1134). It is not needed for the 5 listed classes, given the direct certificates in row 4. |
| 10 | N = 4 centred triangle is degenerate | **REPLICATED (float only)**. Shape-Hessian eigenvalues 0, 0, 4, 4. |
| 11 | Completeness (exactly 5 classes) | **NOT_CHECKED** rigorously. Wang's script was not re-run by me. The Euler count and the targeted-index search are consistent with it. |
| 12 | The result "fits both readings" of Kim's "stable" | **REPLICATED with a wording caveat** (see below) |

## Kim, Remark 1.5 (read myself from arXiv:2609.15090v2 HTML; extract saved as `replication/kim_2609.15090v2_extracted.txt`)

Kim's wording: "It is natural to expect that the two configurations that Mayer found on five magnets are the only stable configurations in the five-vortex system."
- He cites Kurakin–Yudovich for the stability of the pentagon.
- He cites Cabral–Schmidt for the n-gon + centre family: "the square with a center configuration is a stable relative equilibrium".
- He writes that the other relative equilibria, "such as collinear configurations, … are expected to be unstable saddle points."

In the N = 4 theorem, "stable" is used for the minimiser of W on the constrained space, as against the saddles. My reading is that Kim means dynamical (Lyapunov) stability of the relative equilibrium modulo rotation, as in the cited papers, and identifies it with "local minimiser of W at fixed centre and impulse, versus saddle". For non-degenerate critical points these notions coincide (Roberts 2013, plus the direct certificates above). Every N = 5 class is non-degenerate, so the stability notion is effectively the same, and the claim answers Remark 1.5 as posed (given Wang's completeness).

Caveats:
- **(a)** The report says the result fits "his N = 4 sense of a minimiser of W on Z". This holds for *local* minimisers only.
  - The centred square is a local, not a global, minimiser: Δ = 2384.19 < 3125, so H is larger.
  - Under a "global minimiser" reading only the pentagon would qualify. That would contradict Kim's own statement that the centred square is stable, so the local reading is the right one. The report should say "local minimiser".
- **(b)** Kim's statement ranges over O'Neil's *stationary configurations* (complex ω), not only relative equilibria. The report does not address this.
  - The gap closes in two lines for identical vortices. Σż_i = 0 fixes the centre c. Then ż_i = ω(z_i − c), and Σ_i (z_i − c)·Σ_j 1/(z_i − z_j) = N(N−1)/2 gives conj(ω)·I = (Γ/2πi)·N(N−1)/2.
  - So ω is purely imaginary and nonzero: every stationary configuration is a rigidly rotating relative equilibrium. This is my own derivation from Kim's Definition 1.3 and the Kirchhoff equations, and has not been checked against O'Neil.

## Red-team findings (bugs and missed configurations)

1. **No missed N = 5 configuration found.**
   - Targeted index searches at every index 0–6 found nothing new.
   - Index ≥ 4 never converged (0 of 3000).
   - Collinear: exactly one class, equal to the Hermite zeros. There are no other collinear relative equilibria, since Stieltjes gives a unique collinear configuration up to relabelling (UNVERIFIED_FROM_MEMORY; consistent with the search).
2. **Rotation zero mode:** handled correctly in both implementations.
   - Mine certifies exact rank 6 of HessF, with a 4-dimensional symmetry kernel.
   - Mine shows Hess(H+I) is non-degenerate on the complement of the rotation generator for all 5 classes (inertia (9,0), (9,0), (8,1), (7,2), (6,3)).
   - The double eigenvalues of the pentagon and centred square (from the D5 and D4 symmetry) are not a problem for the LDLᵀ inertia method.
3. **Reflection pairs and counting:** no issue (row 6). Labelled-point counts per class: 24, 30, 120, 120, 60.
4. **Minor wording:**
   - The report says "Float max Re of linearised eigenvalues … pentagon 0". In fact the linearisation has a nilpotent Jordan block from rotation/scaling, which floats show as ±2e-8. "0 up to the symmetry Jordan block" would be more precise.
   - The "local minimiser" point is caveat (a) above.
5. **Scope gap (not a bug):** the reduction from stationary configurations to relative equilibria (caveat (b) above).

## Extra (not asked; float search plus interval certificates; not a completeness claim): N = 6

| Item | Result |
|---|---|
| Search (`search_N6_output.txt`) | 3400 starts, 8 classes |
| Certification (`certify_N6_output.txt`) | Krawczyk 8/8; Δ enclosures pairwise disjoint |
| Certified Morse indices | 0, 0, 1, 2, 2, 3, 3, 4 |
| Stable (certified PD modulo rotation) | regular pentagon + centre (Δ ≈ 1368418.41, D5) and regular hexagon (Δ ≈ 1326043.28, D6) only |
| Euler count | 144 + 120 − 720 + 360 + 720 − 240 − 720 + 360 = 24 = χ(M_{0,7}) = 4! ✓ |
| Index ≥ 5 | never converged (0 of 1200) |

- One N = 6 class (index 3, D3 symmetry) has a double real eigenvalue. My simple-eigenvalue Krawczyk certifies only 1 of its 3 real pairs.
- I did not check mirror versus C2 symmetry for the N = 6 classes with a group of order 2.
- These numbers have not been compared with Faugère–Svartz 2012 (not accessed).

## Files (all under `red_team/replication/`)

- **Code:**
  - `core.py`: model, F, gradients, Hessians, symmetry tools.
  - `search.py`: gradient flow plus index-targeted eigenvector following.
  - `certify.py`: mpmath.iv Krawczyk, interval-LDLᵀ inertia, real-eigenpair Krawczyk.
  - `selfcheck.py`: symbolic identity, exact values, symmetry and mirror test, Euler and Morse counts.
- **Outputs:**
  - `search_N{3,4,5,6}.json`, `search_N5_output.txt`, `search_N6_output.txt`.
  - `certify_N{3,4,5,6}.json` and `certify_N{3,4,5,6}_output.txt`.
  - `selfcheck_output.txt`.
- **Source:** `kim_2609.15090v2_extracted.txt` (text extracted from the arXiv HTML).
- **Reproduce:** `cd red_team/replication`, then:
  - `python3 search.py 5 2000 1000 7` (about 35 s on 2 cores);
  - `python3 certify.py 5`;
  - `python3 selfcheck.py`;
  - optionally `python3 search.py 6 1000 300 11 && python3 certify.py 6` before the self-check.

## Sources

- arXiv:2609.15090v2 (Kim; HTML read, Remark 1.5 and Theorem 1.4).
- arXiv:2610.00358 (Wang; abstract only).
- arXiv:1301.6194 (Roberts 2013; abstract).
- arXiv:1709.01242 (Roberts 2018; abstract).
- Not accessed: Faugère–Svartz 2012, O'Neil 1987, Kurakin–Yudovich, Cabral–Schmidt.
