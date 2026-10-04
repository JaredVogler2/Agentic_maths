#!/usr/bin/env python3
"""Build a claim-specific external review package from an allow-list manifest.

This tool deliberately does not create a GitHub repository or send email.
It copies only paths explicitly named in REVIEW_PACKAGE_MANIFEST.json from
the current checkout, computes SHA-256 hashes, and refuses obvious secrets.
Run it from the repository root at the frozen source commit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

FORBIDDEN_PARTS = (
    ".env", "secret", "secrets", "token", "password", "credential",
    "contact_ledger", "private_key", ".pem"
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def git_head(root: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()


def looks_forbidden(rel: str) -> bool:
    low = rel.lower()
    return any(part in low for part in FORBIDDEN_PARTS)


def copy_one(root: Path, out: Path, source: str, dest: str, copied: list[Path]) -> None:
    src = (root / source).resolve()
    try:
        src.relative_to(root.resolve())
    except ValueError:
        raise SystemExit(f"Refusing path outside repository: {source}")

    if not src.exists():
        raise SystemExit(f"Missing include path: {source}")
    if looks_forbidden(source) or looks_forbidden(dest):
        raise SystemExit(f"Refusing potentially sensitive path: {source} -> {dest}")

    dst = out / dest
    if src.is_dir():
        for child in sorted(p for p in src.rglob("*") if p.is_file()):
            rel = child.relative_to(src)
            child_dest = dst / rel
            if looks_forbidden(str(rel)):
                raise SystemExit(f"Refusing potentially sensitive nested path: {child}")
            child_dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(child, child_dest)
            copied.append(child_dest)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(dst)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    manifest_path = args.manifest.resolve()
    root = Path.cwd().resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    expected = manifest["source_commit"]
    actual = git_head(root)
    if expected != actual:
        raise SystemExit(
            f"Source commit mismatch: manifest requires {expected}, checkout is {actual}. "
            "Checkout the frozen commit before export."
        )

    out = args.output.resolve()
    if out.exists():
        if not args.force:
            raise SystemExit(f"Output exists: {out}; use --force to replace")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    copied: list[Path] = []
    for item in manifest["include"]:
        copy_one(root, out, item["source"], item["dest"], copied)

    # Copy the manifest itself so the package carries its provenance.
    shutil.copy2(manifest_path, out / "REVIEW_PACKAGE_MANIFEST.json")
    copied.append(out / "REVIEW_PACKAGE_MANIFEST.json")

    hashes = []
    for p in sorted(set(copied)):
        rel = p.relative_to(out).as_posix()
        hashes.append(f"{sha256(p)}  {rel}")
    (out / "PACKAGE_SHA256SUMS.txt").write_text("\n".join(hashes) + "\n", encoding="utf-8")

    required = manifest.get("required_root_files", [])
    missing = [name for name in required if not (out / name).exists()]
    if missing:
        raise SystemExit(f"Package built but required root files are missing: {missing}")

    print(f"Built {len(copied)} files at {out}")
    print(f"Source: {manifest['source_repo']}@{actual}")
    print(f"Version: {manifest['package_version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
