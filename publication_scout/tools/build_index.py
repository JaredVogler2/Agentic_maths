#!/usr/bin/env python3
"""Validate publication_scout/opportunities/ and generate INDEX.md and index.json from it.

Every opportunity and every discovery has its own folder (prompts/DAILY_DISCOVERY_PROGRAM.md §15.1):

    opportunities/<ID>_<slug>/                 ID = PS-Lnnn, permanent; the folder is never renamed or moved
        opportunity.json  README.md  STATUS.md  LOG.md
        findings/<Fnn>_<slug>/FINDING.md       one folder per discovery

This script checks that layout and the opportunity.json cards, then writes INDEX.md and index.json. The output has no
timestamps, so it is a pure function of the folders and `--check` is deterministic.

Usage (from anywhere):
    python3 publication_scout/tools/build_index.py           # validate, then write INDEX.md and index.json
    python3 publication_scout/tools/build_index.py --check   # validate, and fail if INDEX.md/index.json are stale
Exit status 0 = valid (and, with --check, up to date); 1 = problems, listed on stderr.
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
FOLDER_RE = re.compile(r"^(PS-L\d{3,})_([a-z0-9]+(?:-[a-z0-9]+)*)$")
FINDING_RE = re.compile(r"^(F\d{2,})_([a-z0-9]+(?:-[a-z0-9]+)*)$")
TRACKS = {"P", "I", "O"}
STATUSES = ["active", "awaiting_human", "blocked", "parked", "killed"]  # also the INDEX.md sort order
ROLES = {"primary", "secondary", "exploratory", "finish", "none"}
REQUIRED = {"id": str, "slug": str, "title": str, "field": str, "tracks": list, "status": str,
            "portfolio_role": str, "ladder_level": int, "label": str, "created": str, "updated": str,
            "origin": str, "next_gate": str, "canonical_paths": list, "findings": list}
FINDING_REQUIRED = {"id": str, "slug": str, "title": str, "label": str, "date": str}
REQUIRED_FILES = ["README.md", "STATUS.md", "LOG.md"]
LABEL_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")


def is_date(s):
    try:
        datetime.date.fromisoformat(s)
        return len(s) == 10
    except (TypeError, ValueError):
        return False


def check_types(obj, spec, where, problems):
    for key, typ in spec.items():
        if key not in obj:
            problems.append(f"{where}: missing key '{key}'")
        elif typ is int and (not isinstance(obj[key], int) or isinstance(obj[key], bool)):
            problems.append(f"{where}: '{key}' must be an integer")
        elif typ is not int and not isinstance(obj[key], typ):
            problems.append(f"{where}: '{key}' must be a {typ.__name__}")


def load_opportunity(folder, problems):
    """Validate one opportunity folder; return its card (dict) or None if it cannot be read."""
    name = folder.name
    m = FOLDER_RE.match(name)
    if not m:
        problems.append(f"{name}: folder name must be <PS-Lnnn>_<lowercase-hyphenated-slug>")
        return None
    card_path = folder / "opportunity.json"
    if not card_path.is_file():
        problems.append(f"{name}: missing opportunity.json")
        return None
    try:
        card = json.loads(card_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        problems.append(f"{name}/opportunity.json: invalid JSON: {e}")
        return None
    if not isinstance(card, dict):
        problems.append(f"{name}/opportunity.json: must be a JSON object")
        return None
    where = f"{name}/opportunity.json"
    check_types(card, REQUIRED, where, problems)
    if card.get("id") != m.group(1):
        problems.append(f"{where}: id {card.get('id')!r} does not match the folder name")
    if card.get("slug") != m.group(2):
        problems.append(f"{where}: slug {card.get('slug')!r} does not match the folder name")
    tracks = card.get("tracks")
    if isinstance(tracks, list) and (not tracks or not set(tracks) <= TRACKS or len(set(tracks)) != len(tracks)):
        problems.append(f"{where}: tracks must be a non-empty list of distinct values from {sorted(TRACKS)}")
    if isinstance(card.get("status"), str) and card["status"] not in STATUSES:
        problems.append(f"{where}: status must be one of {STATUSES}")
    if isinstance(card.get("portfolio_role"), str) and card["portfolio_role"] not in ROLES:
        problems.append(f"{where}: portfolio_role must be one of {sorted(ROLES)}")
    level = card.get("ladder_level")
    if isinstance(level, int) and not isinstance(level, bool) and not 0 <= level <= 12:
        problems.append(f"{where}: ladder_level must be between 0 and 12")
    if isinstance(card.get("label"), str) and not LABEL_RE.match(card["label"]):
        problems.append(f"{where}: label must be an UPPER_SNAKE_CASE evidence label")
    for key in ("created", "updated"):
        if isinstance(card.get(key), str) and not is_date(card[key]):
            problems.append(f"{where}: {key} must be a YYYY-MM-DD date")
    if is_date(card.get("created")) and is_date(card.get("updated")) and card["updated"] < card["created"]:
        problems.append(f"{where}: updated is earlier than created")
    for f in REQUIRED_FILES:
        if not (folder / f).is_file():
            problems.append(f"{name}: missing {f}")

    # Findings: each listed finding has its own folder with FINDING.md, and every finding folder is listed.
    listed = {}
    for i, fd in enumerate(card.get("findings") if isinstance(card.get("findings"), list) else []):
        fwhere = f"{where}: findings[{i}]"
        if not isinstance(fd, dict):
            problems.append(f"{fwhere}: must be an object")
            continue
        check_types(fd, FINDING_REQUIRED, fwhere, problems)
        if isinstance(fd.get("date"), str) and not is_date(fd["date"]):
            problems.append(f"{fwhere}: date must be a YYYY-MM-DD date")
        if isinstance(fd.get("label"), str) and not LABEL_RE.match(fd["label"]):
            problems.append(f"{fwhere}: label must be an UPPER_SNAKE_CASE evidence label")
        dirname = f"{fd.get('id')}_{fd.get('slug')}"
        if not FINDING_RE.match(dirname):
            problems.append(f"{fwhere}: id/slug must form <Fnn>_<lowercase-hyphenated-slug>")
        if dirname in listed:
            problems.append(f"{fwhere}: duplicate finding {dirname}")
        listed[dirname] = fd
        if not (folder / "findings" / dirname / "FINDING.md").is_file():
            problems.append(f"{name}: missing findings/{dirname}/FINDING.md")
    fdir = folder / "findings"
    if fdir.is_dir():
        for sub in sorted(p for p in fdir.iterdir() if p.is_dir()):
            if sub.name not in listed:
                problems.append(f"{name}: findings/{sub.name}/ is not listed in opportunity.json")
    ids = [fd.get("id") for fd in listed.values()]
    if len(ids) != len(set(ids)):
        problems.append(f"{where}: finding ids must be unique")
    return card


def collect(root):
    problems = []
    opp_dir = root / "opportunities"
    cards = []
    if opp_dir.is_dir():
        for folder in sorted(p for p in opp_dir.iterdir() if p.is_dir()):
            card = load_opportunity(folder, problems)
            if card is not None:
                cards.append((folder.name, card))
    seen = {}
    for name, card in cards:
        cid = card.get("id")
        if cid in seen:
            problems.append(f"{name}: id {cid} is also used by {seen[cid]}")
        seen.setdefault(cid, name)
    return cards, problems


def sort_key(item):
    _, c = item
    status = c.get("status")
    rank = STATUSES.index(status) if status in STATUSES else len(STATUSES)
    level = c.get("ladder_level") if isinstance(c.get("ladder_level"), int) else -1
    return (rank, -level, str(c.get("id")))


def cell(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def render(cards):
    cards = sorted(cards, key=sort_key)
    counts = {s: sum(1 for _, c in cards if c.get("status") == s) for s in STATUSES}
    nfind = sum(len(c.get("findings") or []) for _, c in cards)
    lines = [
        "# Opportunity index",
        "",
        "Generated by `tools/build_index.py` from `opportunities/*/opportunity.json`; do not edit by hand. Each row is",
        "one opportunity folder; each finding has its own folder under `findings/` inside it. The machine-readable",
        "version is `index.json`.",
        "",
        f"**Counts.** {len(cards)} opportunities ("
        + ", ".join(f"{counts[s]} {s}" for s in STATUSES) + f"); {nfind} findings.",
        "",
    ]
    if not cards:
        lines += ["No opportunity folders yet.", ""]
    else:
        lines += ["| ID | title | tracks | role | status | level | label | findings | next gate | updated |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for name, c in cards:
            finds = "<br>".join(
                f"[{cell(f.get('id'))}](opportunities/{name}/findings/{f.get('id')}_{f.get('slug')}/FINDING.md)"
                f" {cell(f.get('label'))}" for f in (c.get("findings") or []) if isinstance(f, dict)) or "–"
            lines.append(
                f"| [{cell(c.get('id'))}](opportunities/{name}/README.md) | {cell(c.get('title'))} | "
                f"{cell(','.join(c.get('tracks') or []))} | {cell(c.get('portfolio_role'))} | "
                f"{cell(c.get('status'))} | {cell(c.get('ladder_level'))} | `{cell(c.get('label'))}` | {finds} | "
                f"{cell(c.get('next_gate'))} | {cell(c.get('updated'))} |")
        lines.append("")
    md = "\n".join(lines)
    js = json.dumps([dict(c, folder=f"opportunities/{name}") for name, c in cards],
                    indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    return md, js


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if INDEX.md or index.json is stale")
    ap.add_argument("--root", type=pathlib.Path, default=ROOT, help="publication_scout directory (for tests)")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    cards, problems = collect(root)
    md, js = render(cards)
    outputs = {root / "INDEX.md": md, root / "index.json": js}
    if args.check:
        for path, text in outputs.items():
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                problems.append(f"{path.name} is stale; run python3 publication_scout/tools/build_index.py")
    if problems:
        print(f"{len(problems)} problem(s) in {root / 'opportunities'}:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    if not args.check:
        for path, text in outputs.items():
            path.write_text(text, encoding="utf-8")
    print(f"OK: {len(cards)} opportunities" + ("" if args.check else "; wrote INDEX.md and index.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
