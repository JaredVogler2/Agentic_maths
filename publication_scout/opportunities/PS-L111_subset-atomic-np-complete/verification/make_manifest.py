#!/usr/bin/env python3
"""Generate or verify the frozen PS-L111 SHA-256 review-package manifest."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]
LIST = HERE.with_name("manifest_files.txt")
MANIFEST = HERE.with_name("manifest.sha256")


def paths() -> list[Path]:
    out: list[Path] = []
    for raw in LIST.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        p = ROOT / s
        if not p.is_file():
            raise SystemExit(f"missing manifest file: {s}")
        out.append(p)
    return out


def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rendered() -> str:
    rows = []
    for p in paths():
        rel = p.relative_to(ROOT).as_posix()
        rows.append(f"{digest(p)}  {rel}")
    return "\n".join(rows) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    current = rendered()
    if args.check:
        if not MANIFEST.is_file():
            raise SystemExit("manifest.sha256 is missing; freeze the package first")
        expected = MANIFEST.read_text(encoding="utf-8")
        if expected != current:
            raise SystemExit("manifest mismatch: package has drifted")
        print("PS-L111 manifest PASS")
    else:
        MANIFEST.write_text(current, encoding="utf-8")
        print(f"wrote {MANIFEST.relative_to(ROOT)} with {len(paths())} files")


if __name__ == "__main__":
    main()
