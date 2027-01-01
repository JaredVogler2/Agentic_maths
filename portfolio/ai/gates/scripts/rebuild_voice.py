"""Verify the pinned public summaries and regenerate anonymous cell histograms in memory.

No audio, traces, S3 data, prompts or judge transcripts are requested. No downloaded
Python module is imported. Code and schema files are pinned for provenance only.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from hashlib import sha256
from json import loads
from pathlib import Path
from urllib.request import urlopen

DATA = Path(__file__).resolve().parents[1] / "evidence"
STATES = ("pass", "fail", "unscored")
FLAGS = ("nonresponse", "interruption", "selectivity", "monologue", "tool_misuse")
MODELS = {
    "g_new": ("gemini-live-1", "gemini-live-1"),
    "o_new": ("gpt-live-1.2", "gpt-live-aji-alpha"),
    "g_old": ("gemini-3.8-live-extended-thinking", "gemini-3.8-live-extended-thinking"),
    "o_old": ("gpt-live-1", "gpt-live-1"),
}
REV = "9826b62bc1ef4d00e70339c0d84a083d7e35ec79"
REPO = "sierra-research/tau2-bench"


def read_sources(ledger, directory=None):
    assert ledger["repo"] == REPO and ledger["commit"] == REV
    base = "https://raw.githubusercontent.com/" + REPO + "/" + REV + "/"
    keep = {"manifest.json", "frame.json"}
    for arm, slug in ledger["models"].items():
        for kind in ("quality", "submission", "metadata"):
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
            raise ValueError("Source checksum mismatch for " + name)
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
    return row["language"] + "/" + row["domain"]


def keyed(rows):
    out = {cell(row): row for row in rows}
    assert len(out) == len(rows) == 18
    return out


def verify_summary(summary, size, scored, score):
    assert summary["complete"] is True and summary["expected_trials"] == size
    assert summary["scored_trials"] == scored and summary["error_trials"] == size - scored
    assert summary["unscored_trials"] == summary["missing_trials"] == 0
    for key in ("score", "observed_score"):
        assert abs(float(score) - summary[key]) < 1e-12


def quality_histogram(item, seen):
    """Recompute both outcome labels from summary flags and counts."""
    tab = [0] * 9
    utterances, unscored = Counter(), Counter()
    calls = item["calls"]
    # Keep only count distributions for the two extremal flag assignments
    # and marginal totals for the five leave-one-component-out rules.
    faults = [[0] * 6 for _ in range(2)]
    omissions = [[0] * 4 for _ in FLAGS]
    for call in calls:
        uid = call["simulation_id"]
        assert uid and uid not in seen and "canonical_task_id" not in call
        seen.add(uid)
        assert set(call["flags"]) == set(FLAGS)
        flags = Counter(call["flags"].values())
        assert flags.keys() <= {0, 1, None}
        i = "fail" if flags[1] >= 2 else "pass" if flags[1] + flags[None] < 2 else "unscored"
        faults[0][flags[1]] += 1
        faults[1][flags[1] + flags[None]] += 1
        for h, flag in enumerate(FLAGS):
            value = call["flags"][flag]
            others = [v for k, v in call["flags"].items() if k != flag]
            omissions[h][0] += int(value == 1)
            omissions[h][1] += int(value is None)
            omissions[h][2] += int(sum(z != 0 for z in others) < 2)
            omissions[h][3] += int(sum(z == 1 for z in others) < 2)
        u, issues = call["experience_utterances"], call["experience_issues"]
        assert type(u) is int and u >= 0
        assert issues is None or (type(issues) is int and 0 <= issues <= u)
        e = "unscored" if not u or issues is None else "pass" if 4 * issues <= u else "fail"
        assert i == call["interaction"] and e == call["experience"]
        tab[3 * STATES.index(i) + STATES.index(e)] += 1
        utterances[u] += 1
        unscored[u] += int(e == "unscored")
    for key in ("interaction", "experience"):
        counts = Counter(call[key] for call in calls)
        assert item[key] == dict(passed=counts["pass"], failed=counts["fail"],
                                 unscored=counts["unscored"], excluded=0)
    for flag in FLAGS:
        f = Counter(call["flags"][flag] for call in calls)
        assert item["interaction_components"][flag] == dict(known=f[1] + f[0], flagged=f[1])
    hist = [[u, utterances[u], unscored[u]] for u in sorted(utterances)]
    return tab, hist, faults, omissions


def build(ledger, documents):
    official = documents["frame.json"]
    assert official["mode"] == "voice" and official["benchmark_version"] == "voice-v2"
    assert official["revision"] == "regional-release-data-v16"
    frame_cells = keyed(official["cells"])
    assert set(frame_cells) == {f"{lang}/{domain}" for lang in ("en", "es", "hi", "ko", "pt", "zh")
                                for domain in ("airline", "retail", "telecom")}
    full = documents["manifest.json"]["voice_v2_submissions"]
    assert len(full) == 8 and set(ledger["models"].values()) <= set(full)
    assert sorted(full, key=lambda x: x[-10:], reverse=True)[:2] == [
        ledger["models"][arm] for arm in ("g_new", "o_new")]
    arms, fingerprints = {}, set()
    for arm, (name, model) in MODELS.items():
        md = documents[arm + "_metadata.json"]
        assert md["schema_version"] == "benchmark-metadata-v1"
        assert md["model_name"] == name and md["agent_model"] == model
        assert md["submission_date"] == ledger["models"][arm][-10:]
        assert md["evidence"] == ("matrix" if arm.endswith("_new") else "historical-voice-v2-2026-10-02")
        q, s = (documents[arm + suffix] for suffix in ("_quality.json", "_submission.json"))
        assert q["schema_version"] == "benchmark-quality-v1"
        assert s["schema_version"] == "benchmark-submission-v1"
        assert q["interaction_version"] == "voice-v2-interaction-call-v1"
        assert q["experience_version"] == "voice-v2-experience-call-v2"
        if s["selection"] is not None:
            assert s["selection"]["cells"] == s["frame"]["cells"] and s["requested"] == s["summary"]
        else:
            assert s["requested"] is None
        assert s["frame"] == documents["g_new_submission.json"]["frame"]
        assert s["frame"]["trials"] == [0] and s["frame"]["mode"] == "voice"
        summary = s["summary"]
        assert q["frame_revision"] == summary["frame_revision"] == s["frame"]["revision"] == official["revision"]
        assert q["benchmark_version"] == summary["benchmark_version"] == s["frame"]["benchmark_version"] == "voice-v2"
        fingerprints.add(summary["condition_fingerprint"])
        f, c, totals = (keyed(row["cells"]) for row in (s["frame"], q, summary))
        trials = defaultdict(list)
        for row in s["trials"]:
            assert row["trial"] == 0 and row["condition_fingerprint"] == summary["condition_fingerprint"]
            assert "simulation_id" not in row
            assert (row["status"], row["reward"]) in {("scored", 0), ("scored", 1), ("error", None)}
            trials[cell(row)].append(row)
        assert f.keys() == c.keys() == totals.keys() == trials.keys() == frame_cells.keys()
        seen, out = set(), {}
        scores = []
        for key in sorted(trials):
            binding = frame_cells[key]["binding_revision"]
            assert f[key]["binding_revision"] == binding
            rows = trials[key]
            assert all(row["binding_revision"] == binding for row in rows)
            ids = {row["canonical_task_id"] for row in rows}
            assert len(rows) == len(ids) == 50 and ids == set(f[key]["canonical_task_ids"])
            n = sum(row["status"] == "scored" for row in rows)
            successes = sum(row["reward"] == 1 for row in rows)
            assert n == len(c[key]["calls"]) and n > 0
            scores.append(Fraction(successes, n))
            verify_summary(totals[key], 50, n, scores[-1])
            out[key] = [successes, n, *quality_histogram(c[key], seen)]
        verify_summary(summary, 900, len(seen), sum(scores) / 18)
        arms[arm] = out
    assert len(fingerprints) == 4
    return arms


def paired_trials(documents):
    """Join December task rewards only. Never infer a trial-to-quality link."""
    by_arm = []
    for arm in ("g_new", "o_new"):
        table = {}
        for row in documents[arm + "_submission.json"]["trials"]:
            key = cell(row), row["canonical_task_id"], row["trial"]
            assert key not in table and row["status"] == "scored"
            assert row["trial"] == 0 and row["reward"] in (0, 1)
            table[key] = int(row["reward"])
        by_arm.append(table)
    a, b = by_arm
    assert len(a) == 900 and a.keys() == b.keys()
    counts = defaultdict(Counter)
    for key in a:
        counts[key[0]][a[key], b[key]] += 1
    order = ((1, 1), (1, 0), (0, 1), (0, 0))
    return {k: [v[r] for r in order] for k, v in sorted(counts.items())}


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the data checks execute")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="source files named by voice_sources.json keys")
    args = parser.parse_args()
    ledger = loads((DATA / "voice_sources.json").read_text())
    documents = read_sources(ledger, args.archive_dir)
    result = build(ledger, documents)
    assert result == loads((DATA / "voice.json").read_text())
    paired = paired_trials(documents)
    assert paired == loads((DATA / "voice_pairs.json").read_text())
    print("PASS 900 December task pairs, including", sum(v[0] for v in paired.values()), "shared successes")
    print("PASS all", len(ledger["sources"]), "source checksums, 4 frames, 72 cells and 3,589 scored calls")


if __name__ == "__main__":
    main()
