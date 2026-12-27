# Certified separation on five periodic SrTiO₃ grids

[Problem](README.md) · [Energy specification](PROOF.md) · [Packing proof](LOCAL_PACKING.md) · [Periodicity proof](PERIOD.md) · [Independent replay](results/alternate.txt)

**Computational theorem for review · 27 December 2026.** Use the fixed interaction parameters and hard exclusions in the energy specification. For r = 2, 3, 4, 5, 6 place b = r³ formula units on distinct points of a periodic cubic grid of side 4r, with step 0.975 Å. The arrangement with Sr at residue 000 modulo four, Ti at 222 and O at 022, 202, 220 is the unique energy minimizer up to translations and permutations of identical ions. Every other arrangement has an energy at least the indicated amount above the reference.

| Side | Ions | Earlier guaranteed gap or unresolved bracket (eV) | Certified gap greater than (eV) | Certificate |
|---:|---:|---|---:|---|
| 8 | 40 | > 0.35902 | [0.69625](results/bound2.txt) | [JSON](results/local2.json) |
| 12 | 135 | Improvement below 1.797 | [0.20714](results/bound3.txt) | [JSON](results/local3.json) |
| 16 | 320 | Improvement below 8.866 | [0.13502](results/bound4.txt) | [JSON](results/local4.json) |
| 20 | 625 | Previously untested here | [0.06751](results/bound5.txt) | [JSON](results/local5.json) |
| 24 | 1,080 | Previously untested here | [0.03388](results/bound6.txt) | [JSON](results/local6.json) |

These are lower bounds per whole periodic cell. Neither the exact first excitation nor a trend in physical excitation energies follows. In particular, this does not resolve continuous crystal structure prediction, other force fields, other densities or unbounded cell sizes. No symmetry restriction on the candidate positions was imposed.

## Why the lower bound holds

Use the [pair counts, equality constraints and nonnegative Fourier forms](PROOF.md) with the new grid side. All allowed counts obey the same orbit caps. Let M be the count of [off-support pairs](GAP.md), m = 4b−2, P the left side of the [new packing inequality](LOCAL_PACKING.md), and S the same-species pair count summed across the class (0,0,4). Write q for the size of that class, K = 2q and f = K/(2b²−m). For any nontranslate each of these quantities is nonpositive.

    m − M
    P − 6b
    S − 5bq + K + f(m − M)

The third follows from the [periodicity dichotomy](PERIOD.md). Either an incomplete residue class forces missing four-step neighbors, or every residue is full or empty and an off-support residue pair costs b² counts. The packing argument independently checks 65,994 possible oxygen neighborhoods. It limits the number of titanium centers that may charge the same close oxygen pair.

Add the three rows to the energy with nonnegative certificate weights named penalty, packing and boundary. The result is a lower bound on energy. Subtract the listed nonnegative rank-one Fourier forms, apply the equality weights, and minimize each residual coefficient over its count interval. The constant term from these three rows is

    (penalty + boundary·f)m − packing·6b − boundary·(5bq−K).

In particular the off-support adjustment must include both the penalty and the fraction of the boundary weight. The positive result depends on the final interval check. The numerical search reported AlmostSolved on the larger instances. Its objective and stopping tolerances play no role in the bound.

## Two implementations

The [160-bit verifier](scripts/verify_local.py) uses αL = 4, analytic counts from the five residues and sign-averaged Fourier kernels. It uses [the earlier tail estimates](AUDIT.md) and compensates for the Ewald constant. The [144-bit implementation](scripts/alternate.py) uses αL = 3.2, explicitly constructs every reference ion, counts their pairs, averages over displacement orbits and sums both Ewald cubes to index 10. Its [base error bounds](PROOF.md) continue to apply because increasing L with αL fixed decreases the omitted terms. Every omitted real image is beyond the Buckingham cutoff. Both scripts parse decimal inputs directly into balls. They share the model, the lemmas, the multiplier files and Arb arithmetic. They agree on all five conservative bounds. Independent specialist replication is still needed.

## Reproduction

From the problem directory, use Python 3.12 with python-flint 0.9.0 and assertions enabled. The proof checks need no solver or network connection. The two verification paths deliberately use different printed precision.

```bash
set -euo pipefail
python3 scripts/local_packing.py | diff -u results/local_packing.txt -
for r in 2 3 4 5 6
do
  python3 scripts/verify_local.py "results/local$r.json" | diff -u "results/bound$r.txt" -
done
for r in 2 3 4 5 6
do
  python3 scripts/alternate.py "results/local$r.json"
done | diff -u results/alternate.txt -
```

Optional multiplier regeneration uses the [search program](scripts/search_local.py) with the dependencies listed in [the earlier audit](AUDIT.md). The larger fits take considerably more memory. Logs are saved as fit2.txt through fit6.txt in results. A different solver build may produce different valid certificates.

```bash
set -eu
w=../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/work
d=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
for r in 2 3 4 5 6
do
  python3 scripts/search_local.py "$w/A1_exhaustive_P1_g4" "$r" "$d/local$r.json"
  python3 scripts/verify_local.py "$d/local$r.json"
done
```

The next mathematical question is whether one can give a lower bound uniform in r, or exhibit a sequence of cheaper defects. The five finite certificates alone do not answer it.
