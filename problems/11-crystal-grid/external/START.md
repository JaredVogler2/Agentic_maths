# External review of the all-period crystal result

**28 December 2026 UTC · Draft for comment.** Start with [the paper](../crystal.pdf). The main question is whether the claimed uniform gap holds on every commensurate period of this particular discrete SrTiO₃ model. Section 8 proposes a stability corollary. The broader [working notes](../MANUSCRIPT.md) include separate results on continuous local stability and restricted placements. Those are outside this review.

## Reproduce the evidence

Extract the ZIP, enter its sole directory and keep the inputs unchanged. Use Linux, Bash, coreutils, diff, Python with assertions, NumPy, python-flint, a C++17 compiler and GMP development headers. The test environment used Python 3.12.14, NumPy 2.3.5, python-flint 0.9.0, GCC 14.2 and GMP 6.3.0. To create a fresh Python environment, install the dependencies before going offline.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install numpy==2.3.5 python-flint==0.9.0
sha256sum -c SHA256SUMS
JOBS=3 bash external/replay.sh
```

Use JOBS=1 to limit memory. The replay checks archived logs and stops at the first discrepancy. Expect 33 overlapping interval corrections for each table, 20 tiles with 581 terminal subtiles for the full determinant and a final success message. Report differences with platform and package versions. The separate floating-point audit may be sensitive to the math library. The interval verification supplies the sign proof.

For a partial check, `bash external/replay.sh --core` stops after local counts, equations, block and contact tests. It omits the continuous-frequency checks. The optional coefficient search uses SciPy and Clarabel and is unnecessary for verification. Earlier links in supplementary notes refer to the public repository.

Rebuild the paper with pdfLaTeX (TeX Live 2025 in the test environment). From the packet root run

```sh
mkdir -p build
export SOURCE_DATE_EPOCH=1798416000 FORCE_SOURCE_DATE=1 TZ=UTC
for pass in 1 2 3; do
  pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build crystal.tex
done
```

## Questions for reviewers

1. Do the zero mode, normalization and hard exclusions match the stated periodic model for oblique periods and repeated images?
2. Can a feasible neighborhood violate the local inequalities or change a multiplicity in the folded pair accounting?
3. Do the direct primitive equations, analytic tail bounds and zero constraints suffice for the determinant sign everywhere, including tile boundaries? Which code or proof step needs more justification?
4. Can the block charge or local perturbation cancellation fail at a small period or across a boundary?
5. Which earlier results imply or substantially overlap this statement? Please identify any conditions that differ.

The [fillable report](REPORT.pdf) is optional. Save a separate copy with a section, input or minimal counterexample for any concern. AI-assisted internal checking shares assumptions across programs. Independent human assessment, authorship and priority review remain open. No submission is implied.
