#!/usr/bin/env python3
"""Definition-level finite lemma checker. Standard library only; no search imports."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RANGES = {"N3": (41, 81), "M3": (109, 326), "P": (17, 108)}
MANIFEST = "results/P05/verification/H351_manifest.sha256"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def expected_paths():
    return {f"results/P05/base/{f}/n{n:04d}.json": (f, n)
            for f, (lo, hi) in RANGES.items() for n in range(lo, hi + 1)}


def manifest_rows(text):
    rows = []
    for line in text.splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  (results/P05/base/(?:N3|M3|P)/n[0-9]{4}\.json)", line)
        require(m is not None, "malformed manifest row")
        rows.append(m.groups())
    paths = [p for _, p in rows]
    require(len(paths) == 351 and len(set(paths)) == 351, "need 351 distinct paths")
    require(set(paths) == set(expected_paths()), "manifest differs from required H351 set")
    return rows


def check_certificate(raw, family, n):
    data = json.loads(raw, object_pairs_hook=unique_keys)
    require(type(data) is dict, "certificate must be an object")
    require(type(data.get("n")) is int and data["n"] == n, "wrong n")
    require(data.get("family") == family, "wrong family metadata")
    require(type(data.get("min_hits")) is int and data["min_hits"] == 2, "wrong min_hits")
    classes = data.get("classes")
    require(type(classes) is list and bool(classes), "empty/invalid class list")
    moduli, coverage = set(), [0] * n
    for pair in classes:
        require(type(pair) is list and len(pair) == 2, "class must be an integer pair")
        a, m = pair
        require(type(a) is int and type(m) is int, "noninteger residue/modulus")
        require(m >= 2 and 1 <= a <= m, "unnormalized/invalid class")
        require(m not in moduli, "repeated modulus")
        moduli.add(m)
        require(m >= 3 if family == "P" else (m % 3 != 0 if family == "N3" else m % 3 == 0),
                "family predicate failed")
        hits = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                coverage[x - 1] += 1
                hits += 1
        require(hits >= 2, "fewer than two hits")
    require(all(c == 1 for c in coverage), "interval is not an exact partition")


def verify(root=ROOT):
    rows = manifest_rows((root / MANIFEST).read_text())
    expected, counts = expected_paths(), dict.fromkeys(RANGES, 0)
    for digest, path in rows:
        raw = (root / path).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == digest, f"hash mismatch: {path}")
        family, n = expected[path]
        check_certificate(raw, family, n)
        counts[family] += 1
    return {"status": "H351_EXACT_PASS", "files": len(rows), "counts": counts,
            "manifest_sha256": hashlib.sha256((root / MANIFEST).read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    result = verify()
    if args.json:
        args.json.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
