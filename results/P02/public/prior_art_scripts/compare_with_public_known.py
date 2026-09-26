#!/usr/bin/env python3
"""Compare the prior-art verifier's parse with src/p02/public_known.py, set by set.

ratio_check.py, zen_check.py and union_check.py are the prior-art verifier's scripts of 2026-09-26
(research/P02_ORDER4_PRIOR_ART_2026-09-25.md, section 3), copied here unchanged; their SHA-256 are
recorded in comparison.json.  They read ratio.html and zen_sext.txt from the current directory
(and union_check.py reads zen_check.py from it), so public_known.prior_art_comparison runs them in
a temporary directory with the local source copies of ../sources/ (see ../sources/SOURCES.md),
keeps their stdout, re-runs their parsing code to get their sets, and compares key by key.
`python3 -m src.p02.public_known build` does the same and writes comparison.json.

    python3 results/P02/public/prior_art_scripts/compare_with_public_known.py   # repository root
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
from src.p02 import public_known as P  # noqa: E402


def main() -> int:
    rep = P.prior_art_comparison(P.read_records("almost_septuple"), P.read_records("sextuple_rathbun"),
                                 HERE, HERE.parent / P.SOURCES_SUBDIR)
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
