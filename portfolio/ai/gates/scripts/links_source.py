"""Optional verified regeneration of the small December order histograms.

Reuse rebuild_voice for the source hashes, frame, quality-rule and task checks.
No quality simulation ID is joined to a trial. The output retains no ID or text.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

if __package__:
    from . import rebuild_voice as source
else:
    import rebuild_voice as source

HERE = Path(__file__).resolve().parents[1] / "evidence"
LEDGER = "caddd5ff86d4de376ee93205e7c2a0d1bc1818872017192009bdf71f5cf1f164"
CUTS = ["0", "3/28", "1/8", "4/25", "5/26", "1/4", "7/15", "1"]


def build(directory=None):
    raw = (source.DATA / "voice_sources.json").read_bytes()
    assert sha256(raw).hexdigest() == LEDGER
    ledger = json.loads(raw)
    assert ledger["repo"] == source.REPO and ledger["commit"] == source.REV

    def read(key):
        meta = ledger["sources"][key]
        if directory:
            data = (directory / key).read_bytes()
        else:
            url = ("https://raw.githubusercontent.com/" + source.REPO + "/"
                   + source.REV + "/" + meta["path"])
            with urlopen(url, timeout=60) as response:
                data = response.read(meta["size"] + 1)
        assert len(data) == meta["size"] and sha256(data).hexdigest() == meta["sha256"]
        return json.loads(data)

    arms = ("g_new", "o_new")
    docs = {k + s: read(k + s) for k in arms for s in ("_submission.json", "_quality.json")}
    paired = source.paired_trials(docs)
    summaries = json.loads((source.DATA / "voice.json").read_text())
    assert paired == json.loads((source.DATA / "voice_pairs.json").read_text())
    assert source.FLAGS == ("nonresponse", "interruption", "selectivity", "monologue", "tool_misuse")
    calls = [source.keyed(docs[k + "_quality.json"]["cells"]) for k in arms]
    for i, k in enumerate(arms):
        quality, submission = (docs[k + s] for s in ("_quality.json", "_submission.json"))
        assert quality["schema_version"] == "benchmark-quality-v1"
        assert submission["schema_version"] == "benchmark-submission-v1"
        assert quality["interaction_version"] == "voice-v2-interaction-call-v1"
        assert quality["experience_version"] == "voice-v2-experience-call-v2"
        assert quality["frame_revision"] == submission["frame"]["revision"] == "regional-release-data-v16"
        assert submission["frame"] == docs["g_new_submission.json"]["frame"]
        frame = source.keyed(submission["frame"]["cells"])
        assert frame.keys() == calls[i].keys() == paired.keys()
        seen = set()
        for key, counts in paired.items():
            rows = [row for row in submission["trials"] if source.cell(row) == key]
            assert len(rows) == sum(counts) == 50
            assert all(row["binding_revision"] == frame[key]["binding_revision"] for row in rows)
            assert {row["canonical_task_id"] for row in rows} == set(frame[key]["canonical_task_ids"])
            hist = source.quality_histogram(calls[i][key], seen)
            assert summaries[k][key] == [counts[0] + counts[i + 1], 50, *hist]
        assert len(seen) == 900

    def rate(row):
        if row["experience"] == "unscored":
            return None
        return Fraction(row["experience_issues"], row["experience_utterances"])

    levels = {Fraction(c) for c in CUTS}
    for arm in calls:
        for item in arm.values():
            for row in item["calls"]:
                z = rate(row)
                if z is not None:
                    levels.add(z)
    ids = {f: i for i, f in enumerate(sorted(levels))}
    cuts = {s: ids[Fraction(s)] for s in CUTS}

    def entry(row):
        mask = "".join({0: "0", 1: "1", None: "?"}[row["flags"][k]] for k in source.FLAGS)
        return mask, ids.get(rate(row), -1)

    cells = []
    for key in sorted(paired):
        out = [key, paired[key]]
        for arm in calls:
            hist = Counter(entry(row) for row in arm[key]["calls"])
            assert sum(hist.values()) == 50
            out.append([[mask, rank, n] for (mask, rank), n in sorted(hist.items())])
        cells.append(out)
    return {"revision": source.REV, "cuts": cuts, "cells": cells}


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path)
    args = parser.parse_args()
    panel = build(args.archive_dir)
    assert panel == json.loads((HERE / "links_panel.json").read_text())
    print("PASS source hashes and frame, 900 paired task outcomes and 1,800 anonymous quality rows")


if __name__ == "__main__":
    main()
