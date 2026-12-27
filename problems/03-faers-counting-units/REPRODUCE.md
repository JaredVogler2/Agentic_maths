# Reproduce the pilot for counting units in faers studies

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com
curl -fsSL "$base/JaredVogler2/Agentic_maths/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/work/A1_pilot/extracted_signals.csv" -o "$d/signals.csv"
python3 scripts/margins.py "$d/signals.csv" > "$d/margins.txt"
diff -u results/margins.txt "$d/margins.txt"
```

For a positive unadjusted 2×2 table let the first row be a,b and the second c,d. Set D = a+b, R = ad/(bc), P = (a/D)/(c/(c+d)). Substitution gives P = R − (R−1)a/D. For these rows R > P > 1 throughout each rounding rectangle. D = a(R−1)/(R−P) decreases in R and increases in P. Round the lower endpoint up and the upper endpoint down, then intersect across the five rows per paper. The script also checks both endpoints and adjacent excluded integers by substitution. Compatibility is necessary only. It does not guarantee a common integer table, establish the unit of analysis or test drug safety. The wider tolerance is a sensitivity check on archived extracted values.
