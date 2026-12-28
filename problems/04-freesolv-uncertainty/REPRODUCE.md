# Reproduce the pilot for freesolv uncertainty estimates

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com
curl -fsSL "$base/MobleyLab/FreeSolv/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt" -o "$d/database.txt"
python3 scripts/freesolv.py "$d/database.txt" > "$d/free.txt"
diff -u results/freesolv.txt "$d/free.txt"
```

The input digest is checked. The alternate sigma of 0.60 kcal/mol is the mode of the exact-note subset. These scenarios test dependence on annotation rules. Neither is a recommendation to rewrite the data. The weighted mean uses weights 1/(experimental uncertainty² + calculated uncertainty²) as a diagnostic only.

## Pivotal record and exact boundary · 28 December 2026

Use the same directory and pinned v0.52 file as above. The paired calculations use only experimental inverse variance. The [pivotal record calculation](PIVOT.md) reads both source files directly and verifies the input digests before searching.

```bash
set -euo pipefail
curl -fsSL "https://raw.githubusercontent.com/MobleyLab/FreeSolv/3bc2ce8c728201d81434d0f85a10e7c77979d73c/database.txt" -o "$d/v031.txt"
python3 -B scripts/weight_extremes.py "$d/v031.txt" "$d/database.txt" | diff -u results/weight_extremes.txt -
python3 -B scripts/pivot.py "$d/v031.txt" "$d/database.txt" | diff -u results/pivot.txt -
```
