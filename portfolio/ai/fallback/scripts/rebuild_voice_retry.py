"""Compare offline failure histograms to the public pinned benchmark summaries.

Read-only optional network check. Does not request audio, conversations or other
trajectories. No downloaded code is run. The script retains no downloaded files.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from json import loads
from pathlib import Path
from urllib.request import urlopen

DATA = Path(__file__).resolve().parents[1] / "evidence"
MODELS = {
    "G": ("gemini-live-1", "gemini-live-1"),
    "O": ("gpt-live-1.2", "gpt-live-aji-alpha"),
    "A": ("Ava Zero", "avartha"),
    "P": ("phonic-1.1", "phonic-1.1"),
}
REV = "9826b62bc1ef4d00e70339c0d84a083d7e35ec79"
REPO = "sierra-research/tau2-bench"
LANG = ("en", "es", "hi", "ko", "pt", "zh")
DOM = ("airline", "retail", "telecom")


def read_sources(ledger, directory=None):
    assert ledger["repo"] == REPO and ledger["commit"] == REV
    base = "https://raw.githubusercontent.com/" + REPO + "/" + REV + "/"
    keep = {"manifest.json", "frame.json"}
    for arm, slug in ledger["models"].items():
        for kind in ("submission", "metadata"):
            name = f"{arm}_{kind}.json"
            path = f"web/leaderboard/public/submissions/{slug}/benchmark-{kind}.json"
            assert ledger["sources"][name]["path"] == path
            keep.add(name)

    def read(name):
        item = ledger["sources"][name]
        size = item["size"]
        assert 0 < size < 1_000_000 and Path(name).name == name
        if directory:
            raw = (directory / name).read_bytes()
        else:
            with urlopen(base + item["path"], timeout=60) as response:
                raw = response.read(size + 1)
        if len(raw) != size or sha256(raw).hexdigest() != item["sha256"]:
            raise ValueError("Checksum mismatch for " + name)
        if name not in keep:
            return name, None
        obj = loads(raw)
        if name.endswith("_metadata.json"):
            fields = ("schema_version", "submission_date", "model_name", "agent_model", "evidence")
            obj = {k: obj[k] for k in fields}
        return name, obj

    with ThreadPoolExecutor(3) as executor:
        return dict(executor.map(read, ledger["sources"]))


def cell(row):
    return row["language"], row["domain"]


def keyed(rows):
    out = {cell(row): row for row in rows}
    assert len(out) == len(rows) == 18
    return out


def check_score(summary, n, successes):
    assert summary["complete"] is True
    assert summary["expected_trials"] == summary["scored_trials"] == n
    for field in ("error_trials", "unscored_trials", "missing_trials"):
        assert summary[field] == 0
    for field in ("score", "observed_score"):
        assert abs(successes / n - summary[field]) < 1e-12


def build(ledger, documents):
    official = documents["frame.json"]
    assert official["mode"] == "voice" and official["benchmark_version"] == "voice-v2"
    assert official["revision"] == "regional-release-data-v16"
    cells = keyed(official["cells"])
    assert set(cells) == {(l, d) for l in LANG for d in DOM}
    full = documents["manifest.json"]["voice_v2_submissions"]
    assert len(full) == 8 and set(ledger["models"]) == set(MODELS)
    assert sorted(full, key=lambda x: x[-10:], reverse=True)[:4] == [
        ledger["models"][arm] for arm in "GOPA"]
    by_arm, fingerprints = {}, set()
    for arm, (name, model) in MODELS.items():
        md = documents[arm + "_metadata.json"]
        assert md["schema_version"] == "benchmark-metadata-v1"
        assert md["model_name"] == name and md["agent_model"] == model
        assert md["submission_date"] == ledger["models"][arm][-10:]
        assert md["evidence"] == "matrix"
        s = documents[arm + "_submission.json"]
        assert s["schema_version"] == "benchmark-submission-v1"
        if s["selection"] is not None:
            assert s["selection"]["cells"] == s["frame"]["cells"] and s["requested"] == s["summary"]
        else:
            assert s["requested"] is None
        assert s["frame"] == documents["G_submission.json"]["frame"]
        assert s["frame"]["trials"] == [0] and s["frame"]["mode"] == "voice"
        summary = s["summary"]
        assert summary["frame_revision"] == s["frame"]["revision"] == official["revision"]
        assert summary["benchmark_version"] == s["frame"]["benchmark_version"] == "voice-v2"
        fingerprints.add(summary["condition_fingerprint"])
        template, totals = (keyed(row["cells"]) for row in (s["frame"], summary))
        trials = defaultdict(dict)
        for row in s["trials"]:
            assert row["trial"] == 0 and row["condition_fingerprint"] == summary["condition_fingerprint"]
            assert row["status"] == "scored" and row["reward"] in (0, 1)
            key = cell(row)
            assert row["binding_revision"] == cells[key]["binding_revision"]
            uid = row["canonical_task_id"]
            assert uid not in trials[key]
            trials[key][uid] = int(row["reward"] == 0)
        assert template.keys() == totals.keys() == trials.keys() == cells.keys()
        for key, group in trials.items():
            assert template[key]["binding_revision"] == cells[key]["binding_revision"]
            assert len(group) == 50 and group.keys() == set(template[key]["canonical_task_ids"])
            assert group.keys() == trials["en", key[1]].keys()
            check_score(totals[key], 50, 50 - sum(group.values()))
        check_score(summary, 900, 900 - sum(sum(g.values()) for g in trials.values()))
        by_arm[arm] = trials
    assert len(fingerprints) == 4

    def vector(d, task):
        return tuple(sum(by_arm[a][lang, d][task] << i for i, a in enumerate("GOAP")) for lang in LANG)

    out = {}
    for d in DOM:
        hist = Counter(vector(d, task) for task in by_arm["G"]["en", d])
        out[d] = [[hist[v], *v] for v in sorted(hist)]
    return out


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the data checks execute")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="inputs named by the voice_retry_sources.json keys")
    args = parser.parse_args()
    ledger = loads((DATA / "voice_retry_sources.json").read_text())
    result = build(ledger, read_sources(ledger, args.archive_dir))
    assert result == loads((DATA / "voice_retry.json").read_text())
    print("PASS", len(ledger["sources"]), "source checksums, four aligned 900-row frames, 3,600 binary rewards")


if __name__ == "__main__":
    main()
