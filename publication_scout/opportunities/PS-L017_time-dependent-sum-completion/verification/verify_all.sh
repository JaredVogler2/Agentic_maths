#!/usr/bin/env bash
# One-command re-check of PS-L017 artifacts (exact arithmetic). Run from anywhere; needs python3 and gcc.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
echo "== manifest"; (cd "$ROOT" && sha256sum -c verification/manifest.sha256)
echo "== build venum"; gcc -O2 -Wall -o "$ROOT/work/A1_exact_enum/venum" "$ROOT/work/A1_exact_enum/venum.c" -lm
echo "== C on S1 examples (must equal committed examples_out.txt)"
"$ROOT/work/A1_exact_enum/venum" < "$ROOT/work/A1_exact_enum/examples.txt" | diff - "$ROOT/work/A1_exact_enum/examples_out.txt" && echo "C examples: 5/5 identical"
echo "== Python definition-level examples"; (cd "$HERE" && python3 verify_examples.py | tail -2)
echo "== Lemma L1 identities"; (cd "$HERE" && python3 lemma_L1_check.py 2026)
echo "== local optima of cyclic-shift descent"; (cd "$HERE" && python3 check_local_opt.py | tail -3)
echo "== P4 (independent Python, small run)"; (cd "$HERE" && python3 check_P4.py 7 60 11)
echo "== C vs Python cross-check (small run)"; (cd "$ROOT/work/A1_exact_enum" && python3 crosscheck.py 5 40 4 8 int99 && python3 crosscheck.py 6 20 10 13 rat)
echo "== regular-family table re-derivation (Python up to N=18)"; (cd "$ROOT/work/A2_structure" && ln -sf ../A1_exact_enum/venum venum && python3 regular_table.py 18 | tail -1)
