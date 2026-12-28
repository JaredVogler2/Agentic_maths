# Review guide for the five-look manuscript

[Paper](calendars.pdf) · [LaTeX](calendars.tex) · [External review](external/START.md) · [Source audit](SOURCES.md)

**28 December 2026 UTC.** This is an unsigned research draft for specialist review. It contains no participant data and has no clinical approval. No journal submission has been made.

## What to check

The linear program with normalization and two error constraints admits an optimum with at most three pure policies. The paper's claim concerns necessity. For four specified problems **every** optimum needs the three listed calendars even if decisions may use ordered responses and additional randomness. Simpler arguments about maximum sample size do not establish this claim. In fact an order-dependent rule at one look already attains the minimum feasible cap in each example.

1. Read Sections 2–4 for the class of procedures and the supporting plane. Verify that both multipliers are positive. Recompute from integer cutoffs and times. Rounding the near-collinear error pairs in Table 2 can materially change the weights.
2. Read Section 5 with both search programs. Check the direction of the adaptive lower bounds, the treatment of shorter calendars and the strict inequalities at every reachable decision. The second scan uses the same model and dual target. It changes the enumeration and arithmetic, so shared conceptual errors remain possible.
3. Test the distinction in Section 6 between deterministic cumulative cutoffs and unrestricted deterministic rules. A cutoff design rejects on an intersection of count conditions. Splitting a tied count by permutation order falls outside this class.
4. Recompute the edge probabilities in Section 7 from the exact triangle. The radius gives a guarantee for **all** pairs inside a centered open square. A two-calendar optimum occurs at a boundary point. The result makes no assertion about the full region beyond that square or about which schedules replace these outside the triangle.
5. Compare Section 9 and Table 4 with the [supplement and code audit](SOURCES.md). Confirm the run settings with the source authors before attributing any gap to their optimizer. Review prior work on random mixtures of stopping rules, randomized group sequential designs and constrained sequential testing before making a priority claim.

6. [Section 8 and proof supplement](REFEREE_CHECK.md) quantify the penalty for omitting an optimal calendar. Check the direction of the changed supporting planes, the upper bound on savings in the new search, and the equality cases. Distinguish the least omission cost from the unknown two-calendar optimum. Section 9 covers the deterministic comparisons.

## Reproduce the calculations

Use Bash from this directory, Python 3.10 or later with assertions enabled, a C++17 compiler supporting unsigned 128-bit intermediates, and GNU diff. The checks require no external data or packages. The review build used Python 3.12.14 and GCC 14.2.0.

```bash
set -euo pipefail
out=$(mktemp -d)
python3 -B scripts/mixture.py | diff -u results/mixture.txt -
g++ -std=c++17 -O3 scripts/mixture_scan.cpp -o "$out/scan"
python3 -B scripts/mixture.py --scan | "$out/scan" | diff -u results/mixture_scan.txt -
python3 -B scripts/calendar_checks.py | diff -u results/calendar_checks.txt -
```

A successful replay produces no differences. Exact arithmetic determines all comparisons in the first and third programs. Their floating point conversions are for display. The full scan uses downward integer rounding and retains all three possible optimizers per case. The first program checks those twelve equality cases exactly.

| Manuscript | Reproduction inputs and expected outputs |
|---|---|
| Tables 1–2 and Figure 1 | [Integer cutoffs in mixture.py](scripts/mixture.py), [fractions and error checks](results/mixture.txt) |
| Section 5 | [Second search](scripts/mixture_scan.cpp), [48,674,094 calendar evaluations](results/mixture_scan.txt) counting repeats across caps |
| Sections 6–8, Table 3, Figure 2 and Table 4 | [Conditional recursion](scripts/calendar_checks.py), [boundary probabilities, exact radii and benchmark checks](results/calendar_checks.txt) |

The post-check imports the same calendar inputs and supporting-plane parameters. It independently evaluates the twelve schedules by computing conditional rejection and expected additional size one observation at a time, then solves the barycentric equations again. It also evaluates four deterministic comparisons. In its output the lexicographic null probabilities round to 0.100000000000. The exact inequalities are checked before printing.

### New omission calculation

The [new supplement](REFEREE_CHECK.md) gives the proof, rational witnesses and commands for a standalone checker, a second exact implementation and an unpruned scan. To include these in one run use `bash external/replay.sh` from the study root. The [standalone script](scripts/referee.py) reads the printed calendar table from the TeX source, so retain that source alongside the programs.

## Build and inspect the PDF

The single LaTeX file contains the bibliography and both vector figures. The reference environment used pdfTeX 1.40.26 from TeX Live 2025/dev on Debian with Latin Modern, microtype, AMS, geometry, booktabs, fancyhdr, TikZ, caption and hyperref. The preview commands use Poppler.

```bash
set -euo pipefail
out=$(mktemp -d)
export SOURCE_DATE_EPOCH=1798416000 FORCE_SOURCE_DATE=1
for pass in 1 2 3; do
  pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode \
    -output-directory="$out" calendars.tex >"$out/pass-$pass.log"
done
pdfinfo "$out/calendars.pdf"
pdftoppm -png -scale-to 980 "$out/calendars.pdf" "$out/page"
cmp calendars.pdf "$out/calendars.pdf"
```

Two clean builds produced identical eleven-page PDFs in the reference environment. Different TeX and font releases can change the bytes. The shell-escape warning from epstopdf is harmless here. There are no external figures to convert. Inspect the tables on pages 2, 3, 8, 9 and 10 and the plots on pages 4 and 8. Check that the URL and the repository revision in the first-page note identify the earlier public work.

## Human decisions before release to a journal

AI agents performed the mathematical and computational work, checked selected sources and wrote the manuscript. The [earlier public result](https://github.com/JaredVogler2/Agentic_maths/tree/93a06e166844e082f0ec5bef73dcc66ae2c2430f/problems/09-five-stage-designs) should be disclosed to any prospective journal. A qualified human reviewer should independently validate the mathematics and implementation. Accountable authors must establish authorship, contributions, competing interests, funding, repository terms, journal fit and the required AI disclosure before submission. The guarantees are unconditional over a preassigned draw. Every displayed component violates an individual limit. Adopting the procedure for clinical use would raise separate questions about error control conditional on the assigned calendar.
