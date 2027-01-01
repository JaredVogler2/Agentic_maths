"""Verify the 2026 transfer panel from the public Sierra release."""
import argparse
from pathlib import Path
import json

from inputs import BANKING, summarize
from release import collect

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="directory holding files named in current_sources.json")
    parser.add_argument("--include-excluded", action="store_true", help="also audit two files with missing rewards")
    args = parser.parse_args()
    panels = collect(args.archive_dir, args.include_excluded)
    assert set(panels) == {"A", "C"}
    derived = summarize(panels["A"], panels["C"], keep_labels=False)
    assert derived == json.loads(BANKING.read_text(encoding="ascii"))
    print("PASS. Anonymous 2026 billing-independent count profiles agree.")
