"""Optional pinned recheck. Read comparative votes only and publish aggregate counts only."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import permutations
import json
from pathlib import Path
from urllib.request import Request, urlopen

from layout import EDGES, EVIDENCE, HERE, JUDGES, LEVELS, PANELS, POOLED, TASKS

MANIFEST = json.loads((HERE / "files.json").read_text(encoding="ascii"))
SUFFIX = "annotations_comparative_judgment.csv"


def pinned(filename, source):
    prior = filename == "prior_croissant.json"
    rev = MANIFEST["prior_revision" if prior else "revision"]
    digest = MANIFEST["prior_croissant_sha256"] if prior else MANIFEST["sha256"][filename]
    if source is None:
        relative = "croissant.json" if prior else filename
        url = f"https://huggingface.co/datasets/{MANIFEST['repository']}/resolve/{rev}/{relative}"
        with urlopen(Request(url, headers={"User-Agent": "comparison-retest/1.0"}), timeout=90) as f:
            content = f.read(40_000_000)
    else:
        content = (source / filename).read_bytes()
    if sha256(content).hexdigest() != digest:
        raise ValueError(f"Digest mismatch for {filename}")
    return content


def check_releases(source):
    before = json.loads(pinned("prior_croissant.json", source))
    after = json.loads(pinned("croissant.json", source))
    update = json.loads(pinned("camera_ready_manifest.json", source))
    assert after["license"] == "https://opensource.org/licenses/MIT"
    assert update["original_huggingface_revision"] == MANIFEST["prior_revision"]
    assert update["original_human_files_changed"] is False
    def comparative(metadata):
        return {obj["name"]: obj["sha256"] for obj in metadata["distribution"]
                if obj["name"].endswith("/" + SUFFIX)
                and obj["name"].split("/")[0] in ("human", "autograders")}
    old, new = comparative(before), comparative(after)
    assert new == {k: h for k, h in MANIFEST["sha256"].items() if k.endswith(".csv")}
    assert set(old) == {f"{d}/{SUFFIX}" for d in ("human", "autograders/gpt_5_4",
                                                     "autograders/gpt_5_4_mini")}
    assert old.items() <= new.items() and len(new) == 9
    for filename in new.keys() - old.keys():
        record = update["new_csv_files"][filename]
        assert record["sha256"] == new[filename] and record["rows"] == 1530


def ballots(source, evaluator):
    # Never export participant tags, output IDs, row IDs or comments.
    prefix = "human" if evaluator == "human" else "autograders/" + evaluator
    raw = pinned(prefix + "/" + SUFFIX, source)
    panel, alternate = {}, {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")):
        who = row.get("annotator_id") or row["corresponding_annotator_id"]
        task = int(row["task_id"].removeprefix("task_"))
        assert who and row["task_id"] == f"task_{task:03}" and task in TASKS
        key = (task, who, row["annotation_order"], row["task_slot_order"], row["method_step_order"])
        ids = tuple(row[f"option_{o}_output_id"] for o in "ab")
        levels = tuple(int(row[f"option_{o}_quality_level_order"]) - 1 for o in "ab")
        for position, level in zip("ab", levels):
            assert 0 <= level < 3 and LEVELS[level] == row[f"option_{position}_quality_level"]
        assert ids[0] and ids[1] and ids[0] != ids[1] and levels[0] != levels[1]
        assert row["preferred_option"] in ("A", "B")
        win = int(row["preferred_option"] == "B")
        assert ids[win] == row["preferred_output_id"]
        alt = (task, who, frozenset(ids))
        assert key not in panel and alt not in alternate
        panel[key] = (ids, levels, win)
        alternate[alt] = row["preferred_output_id"]
    assert len(panel) == len(alternate) == 1530
    return panel, alternate


def matched(source):
    human, independent = ballots(source, "human")
    votes = [ballots(source, judge) for judge in JUDGES]
    assert all(machine.keys() == human.keys() and second.keys() == independent.keys()
               for machine, second in votes)
    data = []
    for key, (ids, levels, win) in human.items():
        task, who = key[:2]
        assert all(machine[key][:2] == (ids, levels) for machine, _ in votes)
        # Directed cycle I->G->E->I, using a bit for a head win.
        tail = 0 if (levels[0] + 1) % 3 == levels[1] else 1
        edge = EDGES[levels[tail]]
        h = int(tail != win)
        mask = sum(1 << i for i, (machine, _) in enumerate(votes) if machine[key][2] != tail)
        data.append((task, who, edge, h, mask, ids[win], ids[1-win]))
    agreements = [sum(pred[k] == y for k, y in independent.items()) for _, pred in votes]
    assert agreements == [1004, 962, 955, 945, 980, 811, 894, 972]
    assert agreements == [sum(h == (mask >> i & 1) for _, _, _, h, mask, *_ in data)
                          for i in range(8)]
    # Cross-check the source statistic directly via original preferred option.
    rounded = []
    for panel in [human, *(machine for machine, _ in votes)]:
        by_task = defaultdict(list)
        for (t, *_), (_, levels, win) in panel.items():
            by_task[t].append(levels[win] > levels[1-win])
        value = sum(Q(sum(row), len(row)) for row in by_task.values()) / len(by_task)
        rounded.append(round(1000 * value))
    assert rounded == [669, 890, 852, 820, 819, 875, 599, 702, 841]
    return data


def classes(rows, k):
    counts = [0, 0, 0, 0]
    for _, _, _, h, mask, *_ in rows:
        head = mask & k
        if head == h * k:
            continue
        counts[(0 if head in (0, k) else 2) + h] += 1
    return counts


def csv_text(rows):
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows(rows)
    return text.getvalue()


def components(arcs):
    # The graph is sparse enough to intersect forward and reverse reachability.
    adj, rev = defaultdict(set), defaultdict(set)
    for a, b, _ in arcs:
        adj[a].add(b)
        rev[b].add(a)

    def reach(node, graph):
        seen, stack = {node}, [node]
        while stack:
            for other in graph[stack.pop()] - seen:
                seen.add(other)
                stack.append(other)
        return seen

    label = {}
    for x in sorted(set(adj) | set(rev)):
        if x not in label:
            for v in reach(x, adj) & reach(x, rev):
                label[v] = x
    inside, between = defaultdict(list), []
    for u, v, f in arcs:
        if label[u] == label[v]:
            inside[label[u]].append((u, v, f))
        else:
            between.append(f)
    shapes = Counter()
    for comp in inside.values():
        vertices = sorted({v for edge in comp for v in edge[:2]})
        assert 2 <= len(vertices) <= 4
        # All relabelings of this tiny component are equivalent.
        canonical = min(tuple(sorted((p[a], p[b], f) for a, b, f in comp))
                        for order in permutations(vertices)
                        for p in [dict(zip(order, range(len(vertices))))])
        shapes[canonical] += 1
    return {"crossing": len(between), "forced_crossing": sum(between),
            "components": [{"multiplicity": qty, "edges": edges}
                           for edges, qty in sorted(shapes.items())]}


def graph_counts(rows):
    outputs = defaultdict(set)
    pairs, blocks = Counter(), defaultdict(list)
    arcs = []
    for t, who, e, h, mask, win, lose in rows:
        outputs[win].add((t, e[h]))
        outputs[lose].add((t, e[1-h]))
        pairs[frozenset((win, lose))] += 1
        blocks[t, who].append((e, win, lose, h, mask))
        if mask != 255 * h:
            arcs.append((win, lose, int(mask in (0, 255))))
    assert all(len(entries) == 1 for entries in outputs.values())
    hist = Counter()
    for block in blocks.values():
        assert sorted(x[0] for x in block) == sorted(EDGES)
        assert len({v for x in block for v in x[1:3]}) == 3
        cyclic = len({x[1] for x in block}) == 3
        forced = sum(mask == (1-h)*255 for *_, h, mask in block)
        all_reverse = all(mask != h*255 for *_, h, mask in block)
        hist[cyclic, forced, cyclic and all_reverse] += 1
    return {"outputs": len(outputs), "pair_multiplicities": sorted(Counter(pairs.values()).items()),
            "people": len({who for _, who in blocks}), "blocks": len(blocks),
            "block_types": [{"cyclic": c, "forced": f, "cycle_available": a, "count": n}
                            for (c, f, a), n in sorted(hist.items())],
            **components(arcs)}


def derive(rows):
    grouped = defaultdict(list)
    for record in rows:
        t, _, e, *_ = record
        grouped[t, e].append(record)
        grouped[0, e].append(record)
    scores = [["task", "edge", "n", "human", *JUDGES]]
    support = [["task", "panel", "edge", "Fplus", "Fminus", "Oplus", "Ominus"]]
    for t in (0, *TASKS):
        for edge in EDGES:
            cell = grouped[t, edge]
            if t:
                scores.append([t, edge, len(cell), sum(r[3] for r in cell),
                               *(sum(r[4] >> i & 1 for r in cell) for i in range(8))])
            for k in (PANELS if t else POOLED):
                support.append([t, k, edge, *classes(cell, k)])
    return {"jb_scores.csv": csv_text(scores), "jb_support.csv": csv_text(support),
            "jb_graph.json": json.dumps(graph_counts(rows), indent=2, sort_keys=True) + "\n"}


def source_witnesses(data):
    # Construct two actual supported machine selections without saving row choices.
    # For each edge fill a head quota, prioritizing human head (A) or tail (B).
    with (EVIDENCE / "jb_witness.csv").open(encoding="ascii", newline="") as fd:
        witnesses = {int(r["task"]): r for r in csv.DictReader(fd)}
    cells = defaultdict(list)
    for t, _, e, h, mask, *_ in data:
        cells[t, e].append((h, mask))
    for label, goal in (("A", 300), ("B", 918)):
        dissent, unchanged, change = 0, 0, Q(0)
        pooled = Counter()
        for t in TASKS:
            points, original = Counter(), Counter()
            shift = comparisons = 0
            for e in EDGES:
                cell = cells[t, e]
                desired = sum(h for h, _ in cell) + int(witnesses[t][label + "_" + e])
                free = [j for j, (_, mask) in enumerate(cell) if mask not in (0, 255)]
                free.sort(key=lambda j: cell[j][0], reverse=(label == "A"))
                need = desired - sum(mask == 255 for _, mask in cell)
                assert 0 <= need <= len(free)
                take = set(free[:need])
                for j, (h, mask) in enumerate(cell):
                    selected = int(j in take or mask == 255)
                    judge = next(i for i in range(8) if (mask >> i & 1) == selected)
                    assert (mask >> judge & 1) == selected
                    dissent += selected != h
                    pooled[e] += selected-h
                    shift += (selected-h)*(1 if e[1] != "I" else -1)
                    comparisons += 1
                    original[e[h]] += 1
                    points[e[selected]] += 1
            unchanged += points == original
            change += Q(shift, comparisons)
            assert all(0 < points[v] < 2*comparisons//3 for v in "IGE")
        assert dissent == goal and unchanged == 24 and change == 0
        assert all(x == 0 for x in pooled.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--source", type=Path, help="Pinned tree plus prior_croissant.json")
    source.add_argument("--fetch", action="store_true", help="Read pinned public files in memory")
    parser.add_argument("--emit", type=Path, help="Write aggregate evidence to a new directory")
    args = parser.parse_args()
    check_releases(args.source)
    data = matched(args.source)
    source_witnesses(data)
    out = derive(data)
    import blocks
    out.update(blocks.derive(data))
    menus = json.loads((EVIDENCE / "jb_lotteries.json").read_text())
    out["jb_linked_check.json"] = json.dumps(blocks.rescore(data, menus), indent=2, sort_keys=True) + "\n"
    if args.emit:
        args.emit.mkdir(parents=True, exist_ok=False)
    for name, content in out.items():
        if args.emit:
            (args.emit / name).write_text(content, encoding="ascii", newline="\n")
        else:
            assert (EVIDENCE / name).read_text(encoding="ascii") == content, name
    print("JudgmentBench source check passed. Two releases, nine vote files, 1,530 matched votes.")
    print("Reconstructed 300- and 918-disagreement assignments directly from the recorded votes.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
