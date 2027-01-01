"""File conventions for derived JudgmentBench counts. Python 3.11+."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent / "evidence"
JUDGES = ("claude_opus_4_8", "claude_sonnet_5", "gemini_3_1_pro",
          "gemini_3_6_flash", "glm_5_2", "gpt_5_4", "gpt_5_4_mini", "qwen_3_7_max")
EDGES = ("IG", "GE", "EI")
LEVELS = ("intermediate", "good", "excellent")
TASKS = tuple(range(1, 31))
PANELS = (255, 96, 252, 159, 223, 191, 243)
POOLED = tuple(sorted(set(PANELS) | {k for k in range(1, 256) if k.bit_count() <= 2}))


def read_counts():
    scores, support = {}, {}
    with (EVIDENCE / "jb_scores.csv").open(encoding="ascii", newline="") as fd:
        reader = csv.reader(fd)
        assert next(reader) == ["task", "edge", "n", "human", *JUDGES]
        for task, edge, m, *rest in reader:
            key = int(task), edge
            assert key not in scores and len(rest) == len(JUDGES) + 1
            scores[key] = (int(m), *map(int, rest))
            assert all(0 <= val <= int(m) for val in scores[key][1:])
    assert set(scores) == {(t, e) for t in TASKS for e in EDGES}
    for t in TASKS:
        assert len({scores[t, e][0] for e in EDGES}) == 1
    with (EVIDENCE / "jb_support.csv").open(encoding="ascii", newline="") as fd:
        reader = csv.reader(fd)
        assert next(reader) == ["task", "panel", "edge", "Fplus", "Fminus", "Oplus", "Ominus"]
        for task, panel, edge, *rest in reader:
            t, k = int(task), int(panel)
            assert (t, k, edge) not in support and len(rest) == 4
            p, m, a, b = support[t, k, edge] = tuple(map(int, rest))
            n, h = (sum(scores[i, edge][j] for i in (TASKS if not t else (t,)))
                    for j in range(2))
            assert min(p, m, a, b) >= 0 and p + a <= n - h and m + b <= h
    assert set(support) == {(t, k, e) for t in (0, *TASKS)
                            for k in (PANELS if t else POOLED) for e in EDGES}
    for k in PANELS:
        for e in EDGES:
            assert support[0, k, e] == tuple(map(sum, zip(*(support[i, k, e] for i in TASKS))))
    return scores, support
