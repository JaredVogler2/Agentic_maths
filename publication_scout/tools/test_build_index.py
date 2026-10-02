#!/usr/bin/env python3
"""Tests for build_index.py (standard library only): python3 publication_scout/tools/test_build_index.py"""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_index  # noqa: E402

CARD = {
    "id": "PS-L001", "slug": "demo-question", "title": "Demo question", "field": "Scheduling", "tracks": ["P"],
    "status": "active", "portfolio_role": "primary", "ladder_level": 3, "label": "EXPERIMENTAL_SIGNAL",
    "created": "2026-10-03", "updated": "2026-10-04", "origin": "lead", "next_gate": "reproduce baseline",
    "canonical_paths": [], "findings": [],
}


class BuildIndexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        (self.root / "opportunities").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name="PS-L001_demo-question", files=("README.md", "STATUS.md", "LOG.md"), **changes):
        folder = self.root / "opportunities" / name
        folder.mkdir()
        card = dict(CARD, **changes)
        (folder / "opportunity.json").write_text(json.dumps(card))
        for f in files:
            (folder / f).write_text("x\n")
        return folder

    def add_finding(self, folder, fid="F01", slug="first-result", listed=True, with_file=True):
        d = folder / "findings" / f"{fid}_{slug}"
        d.mkdir(parents=True)
        if with_file:
            (d / "FINDING.md").write_text("x\n")
        if listed:
            card = json.loads((folder / "opportunity.json").read_text())
            card["findings"].append({"id": fid, "slug": slug, "title": "A result", "label": "VERIFIED_FINITE_RESULT",
                                     "date": "2026-10-04"})
            (folder / "opportunity.json").write_text(json.dumps(card))

    def run_main(self, *extra):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = build_index.main(["--root", str(self.root), *extra])
        return code, err.getvalue()

    def assertProblem(self, fragment, *extra):
        code, err = self.run_main(*extra)
        self.assertEqual(code, 1, err)
        self.assertIn(fragment, err)

    def test_empty_tree_is_valid_and_check_passes_after_write(self):
        self.assertEqual(self.run_main()[0], 0)
        self.assertIn("No opportunity folders yet.", (self.root / "INDEX.md").read_text())
        self.assertEqual(json.loads((self.root / "index.json").read_text()), [])
        self.assertEqual(self.run_main("--check")[0], 0)

    def test_valid_opportunity_with_finding(self):
        folder = self.make()
        self.add_finding(folder)
        self.assertEqual(self.run_main()[0], 0)
        md = (self.root / "INDEX.md").read_text()
        self.assertIn("[PS-L001](opportunities/PS-L001_demo-question/README.md)", md)
        self.assertIn("findings/F01_first-result/FINDING.md", md)
        data = json.loads((self.root / "index.json").read_text())
        self.assertEqual(data[0]["folder"], "opportunities/PS-L001_demo-question")
        self.assertEqual(self.run_main("--check")[0], 0)

    def test_check_detects_stale_index(self):
        self.make()
        self.assertEqual(self.run_main()[0], 0)
        (self.root / "INDEX.md").write_text("edited by hand\n")
        self.assertProblem("INDEX.md is stale", "--check")

    def test_check_detects_new_folder_not_indexed(self):
        self.assertEqual(self.run_main()[0], 0)
        self.make()
        self.assertProblem("stale", "--check")

    def test_check_mode_does_not_write(self):
        self.make()
        self.run_main("--check")
        self.assertFalse((self.root / "INDEX.md").exists())

    def test_bad_folder_name(self):
        self.make(name="PS-L001_Demo_Question")
        self.assertProblem("folder name must be")

    def test_missing_required_file(self):
        self.make(files=("README.md", "STATUS.md"))
        self.assertProblem("missing LOG.md")

    def test_missing_card(self):
        (self.root / "opportunities" / "PS-L002_no-card").mkdir()
        self.assertProblem("missing opportunity.json")

    def test_id_and_slug_must_match_folder(self):
        self.make(id="PS-L009", slug="other")
        code, err = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("does not match the folder name", err)
        self.assertEqual(err.count("does not match the folder name"), 2)

    def test_invalid_fields(self):
        self.make(status="done", ladder_level=13, tracks=["P", "X"], label="lead", created="2026-13-01")
        code, err = self.run_main()
        self.assertEqual(code, 1)
        for fragment in ("status must be one of", "ladder_level must be between", "tracks must be",
                         "label must be", "created must be a YYYY-MM-DD"):
            self.assertIn(fragment, err)

    def test_boolean_is_not_a_level(self):
        self.make(ladder_level=True)
        self.assertProblem("ladder_level' must be an integer")

    def test_missing_key(self):
        folder = self.make()
        card = json.loads((folder / "opportunity.json").read_text())
        del card["next_gate"]
        (folder / "opportunity.json").write_text(json.dumps(card))
        self.assertProblem("missing key 'next_gate'")

    def test_unlisted_finding_folder(self):
        self.add_finding(self.make(), listed=False)
        self.assertProblem("is not listed in opportunity.json")

    def test_listed_finding_without_file(self):
        self.add_finding(self.make(), with_file=False)
        self.assertProblem("missing findings/F01_first-result/FINDING.md")

    def test_duplicate_ids_across_folders(self):
        self.make()
        self.make(name="PS-L001_second-copy", slug="second-copy")
        self.assertProblem("is also used by")

    def test_invalid_json(self):
        folder = self.make()
        (folder / "opportunity.json").write_text("{not json")
        self.assertProblem("invalid JSON")

    def test_invalid_input_writes_nothing(self):
        self.make(status="done")
        self.run_main()
        self.assertFalse((self.root / "INDEX.md").exists())


if __name__ == "__main__":
    unittest.main()
