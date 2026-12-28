"""Check the research snapshot and optionally bundle the verified bytes."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problems", type=Path, default=HERE.parent,
                        help="problems directory at the recorded revision")
    parser.add_argument("--bundle", type=Path, help="create a new ZIP after verification")
    args = parser.parse_args()
    root = args.problems.resolve(strict=True)
    manifest = (HERE / "manifest.json").read_bytes()
    record = json.loads(manifest)
    files = {}
    errors = []
    for row in record["files"]:
        name = row["path"]
        path = root / name
        if (Path(name).is_absolute() or name != Path(name).as_posix()
                or ".." in Path(name).parts or "\\" in name
                or path.resolve() != path or name in files
                or path.parts[len(root.parts):][:1] == ("records",)):
            raise SystemExit(f"Unsafe or duplicate file name: {name}")
        try:
            data = path.read_bytes()
        except OSError as exc:
            errors.append(f"{name}: {exc}")
            continue
        if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
            errors.append(f"Changed: {name}")
        files[name] = data
    if errors:
        raise SystemExit("\n".join(errors))
    if len(files) != record["count"] or not files:
        raise SystemExit("Wrong number of files")
    print(f"Matched {len(files)} files for {record['commit']}")
    if args.bundle:
        files["records/manifest.json"] = manifest
        for name in ("README.md", "RELATED_WORK.md", "verify.py", "review.sh",
                     "review_packets.py", "reviewer_forms.py", "EXTERNAL.md"):
            files["records/" + name] = (HERE / name).read_bytes()
        for name in ("README.md", "index.json", "PORTFOLIO.md", "TEMPLATE.md"):
            files[name] = (HERE.parent / name).read_bytes()
        with ZipFile(args.bundle, "x") as archive:
            for name, data in sorted(files.items()):
                info = ZipInfo("problems/" + name, (2026, 12, 28, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
                archive.writestr(info, data)
        print(f"Wrote {args.bundle}")


if __name__ == "__main__":
    main()
