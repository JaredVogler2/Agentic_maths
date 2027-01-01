"""Recreate anonymous successful-resource profiles from the historical telecom release."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen

from inputs import ROOT, TELECOM, summarize

if not __debug__:
    raise RuntimeError("Run without -O.")
PREFIX = ("https://raw.githubusercontent.com/sierra-research/tau2-bench/"
          "9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/results/final/")
SEEDS = [626729, 373753, 361454, 1567]
MODELS = {"gpt-4.1-2025-04-14": "GPT-4.1", "o4-mini-2025-04-16": "o4-mini"}


def read(item, directory):
    name = item["filename"]
    assert Path(name).name == name and item["url"] == PREFIX + name
    if directory is not None:
        raw = (directory / name).read_bytes()
    else:
        request = Request(item["url"], headers={"User-Agent": "historical-benchmark-audit/1"})
        with urlopen(request, timeout=120) as source:
            raw = source.read(item["bytes"] + 1)
    assert len(raw) == item["bytes"] and sha256(raw).hexdigest() == item["sha256"]
    return json.loads(raw)


def extract(directory=None):
    tables, info, task_sets = {}, {}, []
    for spec in json.loads((ROOT / "evidence/sources.json").read_text(encoding="ascii")):
        data = read(spec, directory)
        meta = data["info"]
        model, domain, method, user, trials = spec["filename"].split("_")
        key = MODELS[model], domain
        assert key not in tables and method == "default" and trials == "4trials.json"
        assert meta["agent_info"]["llm"] == model
        assert meta["user_info"]["llm"] == user == "gpt-4.1-2025-04-14"
        assert meta["seed"] == 300 and meta["num_trials"] == 4
        assert meta["git_commit"] == "f125e68a2cdc6161f11a4c611413ea4a0918edac"
        info[key] = meta
        ids = {str(t["id"]): t for t in data["tasks"]}
        assert len(ids) == len(data["tasks"]) == 114
        task_sets.append(ids)
        rows = []
        for r in data["simulations"]:
            trial = r["trial"]
            assert 0 <= trial < 4 and r["seed"] == SEEDS[trial]
            record = {"task": str(r["task_id"]), "trial": trial, "reward": r["reward_info"]["reward"]}
            assert record["task"] in ids and record["reward"] in (0, 1)
            assert r["messages"][0]["role"] == "assistant"
            for role in ("assistant", "user"):
                messages = [m for m in r["messages"] if m["role"] == role]
                record[role] = [len(messages), sum(len(m.get("tool_calls") or []) for m in messages)]
            rows.append(record)
        assert len(rows) == 456
        tables[key] = rows
        del data
    assert len(task_sets) == 4 and all(t == task_sets[0] for t in task_sets)
    summaries = {}
    for arm in MODELS.values():
        a = arm, "telecom"
        b = arm, "telecom-workflow"
        for field in ("agent_info", "user_info"):
            assert info[a][field] == info[b][field]
        assert info[a]["environment_info"]["policy"] != info[b]["environment_info"]["policy"]
        summaries[arm] = summarize(tables[a], tables[b], keep_labels=True)
    return summaries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="directory with the original JSON files")
    parser.add_argument("--output", type=Path, help="new file to write instead of comparing")
    args = parser.parse_args()
    output = extract(args.archive_dir)
    if args.output:
        with args.output.open("x", encoding="ascii") as f:
            json.dump(output, f, sort_keys=True)
            f.write("\n")
    else:
        assert output == json.loads(TELECOM.read_text(encoding="ascii"))
        print("PASS. Four checksummed files and all 1,824 historical opportunities agree.")
