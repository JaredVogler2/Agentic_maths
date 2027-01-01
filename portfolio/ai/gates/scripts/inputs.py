"""Anonymous task profiles. Only aggregate counts of successful burdens are released."""
from collections import Counter
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
TELECOM = ROOT / "evidence/telecom.json"
BANKING = ROOT / "evidence/banking.json"
SPECS = ("GPT-4.1", "o4-mini", "Opus")


def summarize(a, b, keep_labels):
    """For each anonymous task, retain two response profiles and their multiplicities."""
    def table(data):
        out = {}
        for row in data:
            key = row["task"], row["trial"]
            assert key not in out and row["reward"] in (0, 1)
            if not row["reward"]:
                out[key] = ()
                continue
            A, U = row["assistant"], row["user"]
            resource = (A[0], U[0], A[1], U[1])
            assert min(resource) >= 0 and all(isinstance(x, int) for x in resource)
            out[key] = resource
        return out

    x, y = table(a), table(b)
    assert x.keys() == y.keys()
    tasks = sorted(set(t for t, _ in x))
    assert len(x) == len(tasks)*4

    def profile(mapping, task):
        values = tuple(mapping[task, j] for j in range(4))
        if keep_labels:
            return values
        return tuple(sorted(v for v in values if v))

    summary = Counter((profile(x, task), profile(y, task)) for task in tasks)
    return [[n, list(map(list, p)), list(map(list, q))] for (p, q), n in sorted(summary.items())]


def data():
    telecom = json.loads(TELECOM.read_text(encoding="ascii"))
    assert set(telecom) == set(SPECS[:2])
    return {**telecom, "Opus": json.loads(BANKING.read_text(encoding="ascii"))}


def observations(groups, omit_label=None, omit_task=None):
    """Return the two weighted point clouds, with one point per successful attempt."""
    out = [[], []]
    task = 0
    for count, left, right in groups:
        assert count > 0
        for _ in range(count):
            if task != omit_task:
                for side, profile in enumerate([left, right]):
                    assert len(profile) <= 4
                    for label, r in enumerate(profile):
                        if r and label != omit_label:
                            assert len(r) == 4 and all(isinstance(x, int) and x >= 0 for x in r)
                            out[side].append((task, tuple(r)))
            task += 1
    return out
