"""Reconstruct the modified Apache-2.0 extract from the two pinned public CSVs.

Run --source DIR for local checks. The default fetches exactly those two files.
Neither mode writes raw records or needs a login.
"""
import argparse
import csv
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen

BASE = Path(__file__).resolve().parents[1]
FILE = BASE / "evidence" / "mobile_scores.json"
PROJECT = "https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results"
REV = "f8496aacba68954c86bceaf02efe22dac34a933c"
DIGESTS = {
    "androidworld.csv": "a4db174cc86a75c4d64122085a4b80f6e2d0096e6cc5308aef3ff7c3d994d5b1",
    "mobileworld.csv": "dc60a8d9568e5f8834c22916e0eaad7030c4ae3d4f2584f21ebbe114dcc145fb",
}
IDS = ["droidrun-vision", "m3a", "ghost-2.0.i-oai", "mobile-use"]
LETTERS = "DMGU"
MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1017"


def fetch(name, folder):
    if folder is not None:
        raw = (folder / name).read_bytes()
    else:
        with urlopen(f"{PROJECT}/resolve/{REV}/data/{name}", timeout=60) as response:
            raw = response.read(2_000_000)
    if sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected digest for {name}")
    return raw


def reduce_panel(name, raw):
    aw = name == "androidworld.csv"
    table = list(csv.DictReader(io.StringIO(raw.decode("utf8"), newline="")))
    tasks = sorted({r["task"] for r in table})
    seeds = [186, 483, 567] if aw else [186]
    apps = sorted({r["app"] for r in table})
    assert len(tasks) == (116 if aw else 80)
    assert len(apps) == (20 if aw else 9)
    assert {r["benchmark"] for r in table} == ({"AndroidWorld"} if aw else {"MobileWorld"})
    assert {r["model"] for r in table} == {MODEL}
    expected = {("nebius", h): len(seeds)*len(tasks) for h in IDS}
    if not aw:
        expected.update({("nebius", IDS[3]): 14, ("modal", IDS[3]): 66})
    assert Counter((r["provider"], r["harness_id"]) for r in table) == expected
    for h, rev in zip(IDS, ("11dcdebdec", "2655e27cd0", "6916a64db3", "ae8ff04d28")):
        assert {r["harness_commit"][:10] for r in table if r["harness_id"] == h} == {rev}
    assert Counter(int(r["attempt_counted"]) for r in table) == (
        {1: 1389, 2: 2, 3: 1} if aw else {1: 306, 2: 14})
    by_key = {(r["task"], int(r["seed"]), r["harness_id"]): r for r in table}
    assert len(by_key) == len(table) == len(tasks)*len(seeds)*len(IDS)
    code = {("true", "true"): "1", ("true", "false"): "0", ("false", ""): "?"}
    rows = []
    for t in tasks:
        scores = [""]*4
        goals, group, repeats = [], set(), 0
        for s in seeds:
            records = [by_key[t, s, h] for h in IDS]
            assert len({r["goal"] for r in records}) == 1
            goals.append(records[0]["goal"])
            for i, r in enumerate(records):
                scores[i] += code[r["scored"], r["solved"]]
                group.add(r["app"])
                repeats += int(r["attempt_counted"]) > 1
        assert len(group) == 1
        if aw:
            sizes = "".join(str(goals.count(g)) for g in goals)
            scores = [apps.index(group.pop())+1, repeats, sizes] + scores
        rows.append(scores)
    return rows


def build(folder=None):
    excerpt = {
        "credit": "Christian Kasim Loan (2026), Mobile Harness Leaderboard. Apache-2.0.",
        "license": "mobile_LICENSE.txt",
        "change": "Modified extract. Recoded solved flags in sorted task order. AndroidWorld adds app ranks, rerun counts and counts of equal goals. No task text.",
        "source": PROJECT + "/tree/" + REV,
        "sha256": DIGESTS,
        "model": MODEL,
        "ids": dict(zip(LETTERS, IDS)),
        "code": "1 solved, 0 unsolved, ? unscored",
        "AndroidWorld_columns": ["app_rank", "rows_with_attempt_counted_over_1",
                                  "goal_multiplicity_including_self", *LETTERS],
        "AndroidWorld_seed_order": [186, 483, 567],
        "MobileWorld_columns": list(LETTERS),
        "MobileWorld_seed_order": [186],
    }
    head = json.dumps(excerpt, ensure_ascii=True, indent=2)[:-2]
    for name, key in zip(DIGESTS, ("AndroidWorld", "MobileWorld")):
        panel = reduce_panel(name, fetch(name, folder))
        head += ',\n  "' + key + '": [\n    '
        head += ",\n    ".join(map(json.dumps, panel)) + "\n  ]"
    return head + "\n}\n"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="Directory containing both original CSVs")
    args = cli.parse_args()
    expected = build(args.source)
    assert expected == FILE.read_text(encoding="ascii")
    print("PASS. Both source digests, 428 four-way keys, metadata and complete extract agree.")
