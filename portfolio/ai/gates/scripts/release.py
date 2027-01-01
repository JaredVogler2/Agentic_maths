"""First-party 2026 public archive reader. Retains no conversations or direct task IDs."""
from collections import Counter
from hashlib import sha256
import json
from math import comb
from pathlib import Path
from urllib.request import Request, urlopen

if not __debug__:
    raise RuntimeError("Run without -O.")

ROOT = Path(__file__).resolve().parents[1]
SUBMISSIONS = ("https://raw.githubusercontent.com/sierra-research/tau2-bench/"
               "9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/")
PUBLIC = "https://sierra-tau-bench-public.s3.us-west-2.amazonaws.com/submissions/"
SEEDS = (626729, 373753, 361454, 1567)


def digest(record):
    return sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read(spec, directory):
    name = spec["name"]
    assert Path(name).name == name and "/" not in name and ".." not in name
    if directory is not None:
        raw = (directory / name).read_bytes()
    else:
        req = Request(spec["url"], headers={"User-Agent": "historical-benchmark-audit/1"})
        with urlopen(req, timeout=180) as stream:
            raw = stream.read(spec["bytes"] + 1)
    assert len(raw) == spec["bytes"] and sha256(raw).hexdigest() == spec["sha256"]
    return json.loads(raw)


def parse(data):
    info = data["info"]
    assert info["seed"] == 300 and info["user_info"]["llm"] == "gpt-5.2"
    assert info["git_commit"] == "fc0055dc4e0a316c3f83133267fbd6faaa770992"
    tasks = {digest(str(t["id"])): digest(t) for t in data["tasks"]}
    rows = []
    for run in data["simulations"]:
        row = {"task": digest(str(run["task_id"])), "trial": run["trial"], "seed": run["seed"],
               "reward": (run["reward_info"] or {}).get("reward"),
               "termination": run["termination_reason"]}
        for key in ("assistant", "user"):
            messages = [m for m in run["messages"] if m["role"] == key]
            row[key] = [len(messages), sum(len(m.get("tool_calls") or []) for m in messages)]
        rows.append(row)
    return {"tasks": tasks, "numeric": rows}


def validate(spec, metadata, panel):
    """Check every panel key and all four public pass^k values for complete arms."""
    info = metadata["methodology"]
    assert info["user_simulator"] == "gpt-5.2" and info["tau2_bench_version"] == "1.0.1"
    assert info["evaluation_date"] == spec["evaluated"] and metadata["model_name"] == spec["model"]
    report = metadata["results"]["banking_knowledge"]
    assert report["retrieval_config"] == "alltools"
    rows, tasks = panel["numeric"], panel["tasks"]
    assert len(rows) == 388 and len(tasks) == 97
    assert {(r["task"], r["trial"]) for r in rows} == {(t, j) for t in tasks for j in range(4)}
    assert all(r["seed"] == SEEDS[r["trial"]] for r in rows)
    counts = Counter(r["reward"] for r in rows)
    assert (counts[0], counts[1], counts[None]) == tuple(spec["counts_0_1_missing"])
    assert sum(counts[k] for k in (0, 1, None)) == 388
    if counts[None]:
        assert all((r["reward"] is None) == (r["termination"] == "infrastructure_error") for r in rows)
        return
    histogram = Counter(r["task"] for r in rows if r["reward"])
    for k in range(1, 5):
        pct = 100*sum(comb(c, k) for c in histogram.values())/(97*comb(4, k))
        assert abs(pct-report["pass_"+str(k)]) < 1e-8


def collect(directory=None, include_excluded=False):
    specs = json.loads((ROOT / "evidence/current_sources.json").read_text(encoding="ascii"))
    panels, reference = {}, None
    for spec in specs:
        code = spec["code"]
        if code.startswith("excluded") and not include_excluded:
            continue
        folder = spec["folder"]
        assert spec["metadata"]["url"] == SUBMISSIONS + folder + "/submission.json"
        metadata = read(spec["metadata"], directory)
        base = metadata["trajectory_files"]["banking_knowledge"]
        assert spec["archive"]["url"] == PUBLIC + folder + "/trajectories/" + base
        panel = parse(read(spec["archive"], directory))
        validate(spec, metadata, panel)
        print(spec["model"], "verified", spec["counts_0_1_missing"], flush=True)
        if not code.startswith("excluded"):
            if reference is None:
                reference = panel["tasks"]
            assert panel["tasks"] == reference
            panels[code] = panel["numeric"]
    return panels
