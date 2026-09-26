#!/usr/bin/env python3
"""Adversarial controls for the publication manifest and literal checker."""
import importlib.util
import json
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
        for raw in mutants:
            with self.assertRaises(ValueError):
                h.check_certificate(raw, "P", 17)


if __name__ == "__main__":
    unittest.main(verbosity=2)
