#!/usr/bin/env python3
"""Build a claim-specific external review package from an allow-list manifest.

The packaging overlay may evolve after a theorem/result is frozen. To prevent
scientific drift, a manifest can specify a frozen_claim_commit and freeze_paths.
The builder then refuses export if any frozen path differs from that commit.

This tool does not create a GitHub repository or send email. It copies only
allow-listed paths, computes SHA-256 hashes, and emits package provenance.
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


def run_git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def looks_forbidden(rel: str) -> bool:
    low = rel.lower()
    return any(part in low for part in FORBIDDEN_PARTS)


def verify_frozen_paths(root: Path, frozen_commit: str, freeze_paths: list[str]) -> None:
    if not frozen_commit:
        return
    # Resolve the commit first so a typo cannot silently become an empty comparison.
    run_git(root, "rev-parse", "--verify", f"{frozen_commit}^{{commit}}")
    changed = []
    for path in freeze_paths:
        proc = subprocess.run(
            ["git", "-C", str(root), "diff", "--quiet", frozen_commit, "HEAD", "--", path]
        )
        if proc.returncode == 1:
            changed.append(path)
        elif proc.returncode != 0:
            raise SystemExit(f"git diff failed for frozen path: {path}")
    if changed:
        raise SystemExit(
            "Frozen claim material differs from "
            f"{frozen_commit}: " + ", ".join(changed)
        )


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

    actual = run_git(root, "rev-parse", "HEAD")
    requested = manifest.get("source_commit", "HEAD")
    if requested not in ("HEAD", "CURRENT", actual):
        resolved = run_git(root, "rev-parse", requested)
        if resolved != actual:
            raise SystemExit(
                f"Packaging checkout mismatch: manifest requested {requested} "
                f"({resolved}), checkout is {actual}."
            )

    frozen = manifest.get("frozen_claim_commit")
    freeze_paths = manifest.get("freeze_paths", [])
    verify_frozen_paths(root, frozen, freeze_paths)

    out = args.output.resolve()
    if out.exists():
        if not args.force:
            raise SystemExit(f"Output exists: {out}; use --force to replace")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    copied: list[Path] = []
    for item in manifest["include"]:
        copy_one(root, out, item["source"], item["dest"], copied)

    shutil.copy2(manifest_path, out / "REVIEW_PACKAGE_MANIFEST.json")
    copied.append(out / "REVIEW_PACKAGE_MANIFEST.json")

    provenance = {
        "opportunity_id": manifest["opportunity_id"],
        "package_version": manifest["package_version"],
        "source_repo": manifest["source_repo"],
        "packaging_commit": actual,
        "frozen_claim_commit": frozen,
        "theorem_artifact_commit": manifest.get("theorem_artifact_commit"),
        "freeze_paths_verified_unchanged": freeze_paths,
    }
    (out / "PACKAGE_PROVENANCE.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    copied.append(out / "PACKAGE_PROVENANCE.json")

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
    print(f"Packaging commit: {actual}")
    if frozen:
        print(f"Frozen claim commit: {frozen}")
    print(f"Version: {manifest['package_version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
