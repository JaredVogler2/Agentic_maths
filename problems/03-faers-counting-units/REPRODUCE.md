# Reproduce the counting-unit checks

[Problem](README.md) · [Sources](SOURCES.md)

## Labelled study and three-statistic inversion

Run from this folder using Python 3.12 with assertions enabled. The [Li and Zhao check](LABELLED_CHECK.md) works offline with the attributed numeric extract. The synthetic test is the first line of the Wang comparison log.

```bash
set -euo pipefail
python3 -B scripts/li_zhao.py | diff -u results/li_zhao.txt -
python3 -B scripts/check_labelled.py | diff -u results/check_labelled.txt -
python3 -B scripts/three_stats.py | diff -u <(head -n 1 results/three_stats.txt) -
```

For a fresh extraction and the full Wang comparison, download the public article XML files. The [source notes](SOURCES.md) give the hashes and flowchart transcriptions. The printed cells in these articles follow different precision conventions. For Li and Zhao the script uses the last printed place. For Wang it preserves the uniform half-widths in the original check.

```bash
set -euo pipefail
d=$(mktemp -d)
base=https://www.ebi.ac.uk/europepmc/webservices/rest
curl -fsSL "$base/PMC12331061/fullTextXML" -o "$d/li.xml"
curl -fsSL "$base/PMC11851071/fullTextXML" -o "$d/wang.xml"
python3 -B scripts/li_zhao.py --extract "$d/li.xml" | diff -u results/li_zhao.csv -
python3 -B scripts/three_stats.py "$d/wang.xml" | diff -u results/three_stats.txt -
```

## Original pilot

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
