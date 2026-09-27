#!/usr/bin/env python3
"""Adversarial controls for the publication manifest and literal checker."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("h351", ROOT / "scripts/p05/check_h351.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


class PublicationGate(unittest.TestCase):
    def test_missing_duplicate_and_wrong_manifest_entries(self):
        rows = (ROOT / h.MANIFEST).read_text().splitlines()
        h.manifest_rows("\n".join(rows))
        for mutant in [rows[:-1], rows + [rows[0]], rows[:-1] + [rows[-2]]]:
            with self.assertRaises(ValueError):
                h.manifest_rows("\n".join(mutant))
        with self.assertRaises(ValueError):
            h.manifest_rows("\n".join(rows).replace("/P/n0017.json", "/P/n0011.json"))

    def test_certificate_corruption(self):
        good = json.loads((ROOT / "results/P05/base/P/n0017.json").read_bytes())
        h.check_certificate(json.dumps(good), "P", 17)
        mutants = []
        for action in ("drop", "duplicate", "residue", "boolean", "family", "n"):
            d = json.loads(json.dumps(good))
            if action == "drop": d["classes"].pop()
            if action == "duplicate": d["classes"].append(d["classes"][0])
            if action == "residue": d["classes"][0][0] += 1
            if action == "boolean": d["classes"][0][0] = True
            if action == "family": d["family"] = "N3"
            if action == "n": d["n"] = 18
            mutants.append(json.dumps(d))
        mutants.append(json.dumps(good)[:-1] + ',"n":17}')
        # Each mutant below violates exactly one guard (type, normalisation, header or JSON hygiene).
        text = json.dumps(good)
        a0, m0 = good["classes"][0]
        for bad_pair in ([a0 + 0.0, m0], [a0, float(m0)], [a0 - m0, m0], [a0 + m0, m0]):
            d = json.loads(text); d["classes"][0] = bad_pair; mutants.append(json.dumps(d))
        for extra in ([1, 1], [0, 0], [1, 0]):
            d = json.loads(text); d["classes"].append(extra); mutants.append(json.dumps(d))
        d = json.loads(text); d["n"] = True; mutants.append(json.dumps(d))
        d = json.loads(text); d["min_hits"] = 1; mutants.append(json.dumps(d))
        mutants.append(text.replace('"classes":', '"classes": [[1, 1]], "classes":', 1))
        mutants.append(text.replace(str(m0) + "]", "NaN]", 1))
        for raw in mutants:
            with self.assertRaises(ValueError):
                h.check_certificate(raw, "P", 17)

    def test_family_predicates(self):
        n3 = (ROOT / "results/P05/base/N3/n0041.json").read_bytes()
        m3 = (ROOT / "results/P05/base/M3/n0109.json").read_bytes()
        h.check_certificate(n3, "N3", 41)
        h.check_certificate(m3, "M3", 109)
        # Metadata consistent with the requested family, so only the modulus predicate can reject these.
        for raw, fam, n in ((n3, "M3", 41), (m3, "N3", 109)):
            d = json.loads(raw); d["family"] = fam
            with self.assertRaisesRegex(ValueError, "family predicate"):
                h.check_certificate(json.dumps(d), fam, n)
        with self.assertRaisesRegex(ValueError, "wrong family metadata"):
            h.check_certificate(n3, "M3", 41)

    def test_whole_tree_hash_and_identity(self):
        h.verify()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "results/P05/base", root / "results/P05/base")
            shutil.copytree(ROOT / "results/P05/verification", root / "results/P05/verification")
            h.verify(root)
            cert = root / "results/P05/base/M3/n0200.json"
            original = cert.read_bytes()
            cert.write_bytes(original + b"\n")          # same content, different bytes: the hash must catch it
            with self.assertRaises(ValueError):
                h.verify(root)
            cert.write_bytes(original)
            manifest = root / h.MANIFEST
            rows = manifest.read_text().splitlines()
            rows[0] = ("0" if rows[0][0] != "0" else "1") + rows[0][1:]
            manifest.write_text("\n".join(rows) + "\n")
            with self.assertRaises(ValueError):
                h.verify(root)                          # not the frozen manifest
            with self.assertRaises(ValueError):
                h.verify(root, pinned=False)            # and the flipped digest no longer matches the file


if __name__ == "__main__":
    unittest.main(verbosity=2)
