# Energy separation and larger-cell bounds

[Progress log](README.md#progress-log) · [Base model](PROOF.md) · [Counting lemma](GAP.md) · [Interval verifier](scripts/independent.py)

**Internal proof audit, 27 December 2026.** For a periodic grid of side 4r with spacing 0.975 Å, write b = r³. Place 3b O, b Sr and b Ti on distinct sites without symmetry restrictions. All model constants, hard exclusions and the summation convention are as in the base model. Energies and gaps here refer to a whole cell.

| Grid | Reference energy in eV, approximate | Conservative lower bound for any nontranslate in eV | Implication |
|---|---:|---:|---|
| [8³](results/verified2.txt) | −1267.35732967 | −1266.99830710 | Unique minimum up to translation and indistinguishable atoms. Gap exceeds 0.35902 eV. |
| [12³](results/verified3.txt) | −4277.33098763 | −4279.12780198 | Possible improvement below 1.797 eV |
| [16³](results/verified4.txt) | −10138.85863733 | −10147.72369273 | Possible improvement below 8.866 eV |

The last two intervals contain the reference energy. A negative lower bound for the gap supplies no lower-energy configuration. Actual continuous crystals, other interactions and other lattice spacings are outside the claim.

## Independent checks and failure modes

A [direct calculation](scripts/direct_energy.py) sums the primitive five-ion cell and the archived forty-ion cell with spherical cutoffs, three values of α and two radii pairs. It computes structure factors using fourth roots of unity. All [twelve values](results/direct_energy.txt) reproduce the reference to within 10⁻⁹ eV. This numerical check concerns the reference only.

The [new verifier](scripts/independent.py) uses 160-bit ball arithmetic, a different splitting parameter, different truncation domains, and analytic counts from the five basis residues. It averages over the signs of each frequency coordinate separately and over all six axis permutations. It shares the Fourier-positivity argument, physical constants and Arb library with the original certificate.

The [sharp counting lemma](GAP.md) replaces the old requirement of one off-support pair by M ≥ 4b−2. On the 8³ grid this raises the [original certificate's separation](results/recheck.txt) to more than 0.029999 eV. Adding the count constraint to the numerical search gives [a second certificate](results/gap.json) with [a verified gap](results/independent.txt) over 0.35338 eV. A subsequent conic search with the packing inequality below gives the table. The first conic attempt without packing gave numerical gap estimates of −2.1313 and −9.9949 eV for 12³ and 16³. Those failed attempts motivated the additional constraint.

## Local packing inequality

Around each Ti count O at squared grid distances 3, 4, 5 with weights 3/2, 1, 1 respectively. There are 38 possible offsets. Any subset with mutual squared distances at least 8 has weight at most 6. The verifier computes the maximum exactly by taking each possible first offset, removing incompatible later options and recursing on the rest. This finite search uses integer half-units and includes the empty set.

Actual O pairs may be closer. The O–O exclusion forbids squared distances at most 4. Seven cannot be a sum of three integer squares, since squares modulo eight are 0, 1 or 4. Thus any conflicting pair is at squared distance 5 or 6. Remove one O per conflict, losing at most 3/2 per pair. For these two distances a pair has at most 2 or 8 possible Ti centers, respectively. The checker enumerates the common offsets for every such difference. No additional periodic lift contributes, since every coordinate difference between offsets is at most 4 in absolute value and a conflict has minimum-image coordinates of absolute value at most 2 on grids of side at least 8.

Write Xᵢⱼ(s) for the sum of the [pair-count variables](PROOF.md) with squared distance s. Summing over Ti centers and halving the ordered O–O counts gives the inequality

    1.5 X_OTi(3) + X_OTi(4) + X_OTi(5) − 1.5 X_OO(5) − 6 X_OO(6) ≤ 6b.

For each nontranslate, subtract λ times the excess M−(4b−2) from its energy and add w times the left side minus 6b. Both adjustments are nonpositive for nonnegative λ and w. Apply the original equality weights, nonnegative Fourier rank-one rows and coordinate bounds to the resulting coefficients. This gives a lower bound without requiring the search program's optimality. All exported multipliers are treated as decimal inputs. The checker verifies their signs. The recorded lower endpoint can be rounded down to obtain a weaker guaranteed bound.

## Kernel conventions and errors

The verifier uses αL = 4 and the original weights were fitted with αL = 3.2. The added constant 9π/(256L) per unit Coulomb kernel accounts for the omitted zero mode using 1/3.2² − 1/4². Any common kernel offset contributes zero to total energy by neutrality. The search multipliers need only pass the verifier.

For direct image shells of maximum index m ≥ 5, the minimum distance is at least L(m−½). Each omitted erfc term is bounded by exp(−16(m−½)²)/(L(m−½)). For reciprocal shells m ≥ 14, the corresponding bound is exp(−π²m²/16)/(πLm²). Each shell has 24m²+2 points. The first omitted direct and reciprocal shell totals are below 10⁻¹³⁰ and 10⁻⁴⁶, respectively, and each successive ratio is below ½. The added radius 10⁻³⁹ per kernel encloses both tails. All Buckingham terms inside 10 Å are included. Distance exclusions and the cutoff are tested by integer comparisons.

## Reproduce

From this folder with Python 3.12 and python-flint 0.9.0, use the following. Only the archive comparison requires the parent project. The direct calculation can also run without its optional argument.

```bash
set -euo pipefail
w=../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/work
ref="$w/A3_highs_orbit_ip/result_SrTiO3_2_G195_g8.json"
python3 scripts/direct_energy.py "$ref" | diff -u results/direct_energy.txt -
python3 scripts/independent.py results/dual.json | diff -u results/recheck.txt -
python3 scripts/independent.py results/gap.json | diff -u results/independent.txt -
for r in 2 3 4
do
  python3 scripts/independent.py "results/cell$r.json" | diff -u "results/verified$r.txt" -
done
```

To regenerate candidate multipliers, add Clarabel 0.11.1, NumPy 2.3.5 and SciPy 1.17.0. Small implementation differences can change the multipliers. Check any new output by the interval program. Use the same shell variables.

```bash
d=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 scripts/search_gap.py "$w/A1_exhaustive_P1_g4" "$ref" "$d/gap.json"
python3 scripts/independent.py "$d/gap.json"
for r in 2 3 4
do
  python3 scripts/search_cells.py "$w/A1_exhaustive_P1_g4" "$r" "$d/cell$r.json"
  python3 scripts/independent.py "$d/cell$r.json"
done
```

[Linear search trace](results/gap.txt) · [Conic search](scripts/search_cells.py) · [8³ multipliers](results/cell2.json) · [12³ multipliers](results/cell3.json) · [16³ multipliers](results/cell4.json)

The most useful next test is to separate the larger-cell relaxations with additional valid neighborhood constraints or find an actual feasible placement beating the repeated reference. Independent review should check the exclusions against the intended external benchmark before comparing results.
