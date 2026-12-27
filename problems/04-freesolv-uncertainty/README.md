# FreeSolv uncertainty estimates

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Computational chemistry** · Computational follow-up · 27 December 2026

## Research question

How sensitive are hydration-energy comparisons to uncertainty provenance? [FreeSolv](https://scispace.com/papers/freesolv-a-database-of-experimental-and-calculated-hydration-f2z0kn89zl?utm_source=chatgpt&utm_medium=tool) and its [update](https://scispace.com/papers/approaches-for-calculating-solvation-free-energies-and-2jftdr0p2l?utm_source=chatgpt&utm_medium=tool) document the dataset. The narrow issue is how an automated evaluator interprets a recurring note.

**Current result.** Ranking flipped with weighting across 640 compounds.

## Next test

Verify the remaining 105 nonmodal uncertainties against the four source groups, then repeat with an independent model family.

## Progress log

### 2026-12-27 — Release history and paired sensitivity

The [v0.31 archive](https://github.com/MobleyLab/FreeSolv/blob/3bc2ce8c728201d81434d0f85a10e7c77979d73c/database.txt) already contains the same experimental values, uncertainties, reference fields and notes for all 642 current IDs. All 107 exact-note cases with uncertainty other than 0.60 fall into four experimental reference fields. SAMPL4_Guthrie contributes 34, [2012](https://doi.org/10.1007/s10822-012-9568-8) contributes 28, [2010](https://doi.org/10.1007/s10822-010-9350-8) contributes 24 and [jp806724u](https://doi.org/10.1021/jp806724u) contributes 21.

The [maintainers’ change history](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/README.md#L118) explicitly preserves 0.76 and 0.38 kcal/mol for mobley_6195751 and mobley_6688723. Both carry the default-only note. This rules out blindly replacing every such value. The other 105 still need record-level confirmation.

We compared the two releases’ GAFF calculations on 640 IDs with identical SMILES. We excluded two changed strings and one legacy-only ID. This comparison uses mean absolute error (MAE) and identical weights for both releases. The earlier single-release signed-error diagnostic also included calculated uncertainty.

| Weight rule | MAE v0.31 | MAE v0.52 | Change | Central 95% source bootstrap range for change |
|---|---:|---:|---:|---:|
| Equal | 1.141 | 1.116 | −0.025 | −0.067 to +0.162 |
| Recorded experimental inverse variance | 1.083 | 1.139 | +0.056 | −0.023 to +0.107 |
| Exact notes reset to 0.60 except the two documented values, then inverse variance | 1.189 | 1.272 | +0.084 | −0.068 to +0.531 |

All values are kcal/mol. **The direction flips between equal and precision weighting.** For weights equal to experimental precision raised to a power, one crossing occurs near 0.2784. The note substitutions alone kept the precision-weighted ordering. All 5,000-draw paired bootstrap ranges cover zero. The 28 distinct reference strings are crude proxies for shared sources, and one contains 422 of 640 compounds. Withhold any claim that either release performs better.

[History and sensitivity script](scripts/freesolv_history.py) · [All scenarios, leave-one-source-out ranges and crossing](results/freesolv_history.txt)

Use Python 3.12 with assertions enabled. Run from this problem folder. Both inputs are digest checked.

```bash
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/MobleyLab/FreeSolv
curl -fsSL "$base/3bc2ce8c728201d81434d0f85a10e7c77979d73c/database.txt" -o "$d/v031.txt"
curl -fsSL "$base/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt" -o "$d/database.txt"
python3 scripts/freesolv_history.py "$d/v031.txt" "$d/database.txt" > "$d/check.txt"
diff -u results/freesolv_history.txt "$d/check.txt"
```

Next, resolve the remaining 105 records against their original tables and repeat with a distinct prediction method. These are two releases of one calculation family.

### 2026-12-27 · Initial pilot

In [v0.52](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt), 538 of 642 rows carry exactly the same default-only note yet contain 39 distinct experimental uncertainties. Of these, 431 use 0.60 kcal/mol. The inverse-variance-weighted signed error of GAFF minus experiment is **+0.176** as recorded, **+0.117** if those 538 uncertainties are set to 0.60, and **+0.262** if that substitution covers all 583 notes containing “default”. [Results](results/freesolv.txt)

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [freesolv.py](scripts/freesolv.py)
- Saved outputs — [freesolv.txt](results/freesolv.txt)
