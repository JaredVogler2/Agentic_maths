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
