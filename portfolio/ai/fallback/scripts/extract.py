"""Audit exact historical releases, retaining only anonymized score masks."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen

if not __debug__:
    raise RuntimeError("Checks require assertions. Run without -O.")

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "evidence/panel.csv"
SOURCES = ROOT / "evidence/sources.json"
PREFIX = ("https://raw.githubusercontent.com/sierra-research/tau2-bench/"
          "9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/results/final/")
SEEDS = [626729, 373753, 361454, 1567]
MODELS = ["claude-3-7-sonnet-20250219", "gpt-4.1-2025-04-14", "o4-mini-2025-04-16"]
COUNTS = {"airline": 50, "retail": 114, "telecom": 114}


def records(spec, directory):
    name = spec["filename"]
    assert Path(name).name == name and spec["url"] == PREFIX + name
    if directory:
        raw = (directory / name).read_bytes()
    else:
        request = Request(spec["url"], headers={"User-Agent": "historical-benchmark-audit/1"})
        with urlopen(request, timeout=90) as handle:
            raw = handle.read(spec["bytes"] + 1)
    assert len(raw) == spec["bytes"] and sha256(raw).hexdigest() == spec["sha256"]
    return json.loads(raw)


def extract(directory=None):
    specs = json.loads(SOURCES.read_text(encoding="utf-8"))
    assert len(specs) == 9
    panel, task_sets = {}, {}
    stop = Counter()
    for spec in specs:
        data = records(spec, directory)
        info = data["info"]
        model, domain, method, user, trials = spec["filename"].split("_")
        assert method == "default" and user == MODELS[1] and trials == "4trials.json"
        assert domain in COUNTS and model in MODELS and (domain, model) not in panel
        assert info["agent_info"]["llm"] == model and info["user_info"]["llm"] == user
        assert info["num_trials"] == 4 and info["seed"] == 300
        assert info["git_commit"] == ("f125e68a2cdc6161f11a4c611413ea4a0918edac" if domain == "telecom"
                                      else "c30d59aaa71c65f9b9eb6a8f8636b48945028fcf")
        ids = {str(v["id"]): v for v in data["tasks"]}
        assert len(ids) == COUNTS[domain] == len(data["tasks"])
        assert ids == task_sets.setdefault(domain, ids)
        table = {}
        for run in data["simulations"]:
            key = (str(run["task_id"]), run["trial"])
            assert key[0] in ids and 0 <= key[1] < 4 and run["seed"] == SEEDS[key[1]]
            reward = run["reward_info"]["reward"]
            assert key not in table and reward in (0, 1)
            table[key] = 1 - int(reward)
            stop[run["termination_reason"]] += 1
        assert len(table) == 4 * COUNTS[domain]
        panel[domain, model] = table
        del data
    print("Checked 9 SHA-256 digests. Termination counts", dict(sorted(stop.items())))
    lines = ["domain,row,C,G,O"]
    for domain in COUNTS:
        # Sort raw IDs lexicographically, then discard them.
        for n, task in enumerate(sorted(task_sets[domain]), 1):
            masks = ["".join(str(panel[domain, model][task, j]) for j in range(4))
                     for model in MODELS]
            lines.append(",".join([domain, str(n)] + masks))
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive-dir", type=Path, help="read the nine original JSON files here")
    p.add_argument("--output", type=Path, help="write a NEW score-mask CSV instead of comparing")
    args = p.parse_args()
    text = extract(args.archive_dir)
    if args.output:
        with args.output.open("x", encoding="ascii", newline="") as out:
            out.write(text)
    else:
        assert PANEL.read_text(encoding="ascii") == text
        print("PASS. All 3,336 scores agree with the frozen extract.")


if __name__ == "__main__":
    main()
