#!/usr/bin/env python3
"""Summarise the P04 experiment ledger into exact UNSAT coverage ranges.

Reads ``results/P04/ledger.jsonl`` (append-only, one JSON object per line with
keys n, min_hits, solver, status, seconds, threads, params, note) and writes
``results/P04/COVERAGE.md``.  Nothing else is modified.  The ledger may be
appended to by running sweeps while this script reads it; a trailing partial
line is skipped and reported.

For the chosen H (default 3) it reports, per solver family / independent code
base, the exact n-ranges with status UNSAT, separated into

* UNCONDITIONAL lines: no symmetry breaking, no pruning rule beyond plain
  exhaustive branching, no lemma assumption, no restriction of the moduli;
* SYMMETRY/PRUNING lines: the same problem, but the search also uses a
  symmetry-breaking or pruning rule that was argued sound (and reviewed); the
  technique is named;

and it computes
  N1 = max N such that every n <= N has an accepted UNSAT line from >= 1 code base,
  N2 = the same with >= 2 independent code bases,
both with and without the symmetry/pruning lines.

Lines are IGNORED when: min_hits differs; status is not UNSAT (NOTE, UNKNOWN,
SAT, ...); the note contains PARTIAL, RESTRICTED, ASSUMPTION or CONDITIONAL;
the parameters show a restriction (excluded moduli, min modulus > 2, a max
modulus, a fixed first modulus, a lone --part) or a lemma (lane exclusion);
a recorded DRAT/DRUP proof check did not return VERIFIED; the line was
superseded by a later ledger NOTE saying it is not reproducible; the solver
name is unknown to this script.

Independent code bases (as agreed for P04):
  endsearch.c            solvers endsearch_v1, endsearch_v1_count
  dlx.c                  solvers dlx.c/dlx, dlx.c/inc
  cpsat_solver.py        solvers cpsat_v1*, plus two lines that are NOT independent of it
                         and are therefore merged into it: the CP-SAT enumeration model in
                         tests/p04/test_verifiers.py (same OR-Tools engine) and the scratch
                         pysat run that reused src/p04/candidates.py
  sat_solver.py          solvers sat_cnf_v1*/<backend> (CaDiCaL, Glucose, Kissat)
  bruteforce_count.py    solver bruteforce_count.py

It also summarises the auxiliary exhaustive scan "no IRDCS (H=2 cover) with at
most one 2-hit class" from its log files (see ``t1_scan``), and the compute
recorded in the ledger (seconds * threads; an estimate, see the output).

Usage:
    python3 results/P04/summarize_ledger.py            # writes results/P04/COVERAGE.md
    python3 results/P04/summarize_ledger.py --stdout   # print the markdown, write nothing
    python3 results/P04/summarize_ledger.py --min-hits 2 --out /tmp/cov2.md
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import hashlib
import json
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

BASES = OrderedDict([
    ("endsearch.c", "src/p04/endsearch.c: MRV bitset backtracker (C)"),
    ("dlx.c", "src/p04/dlx.c: dancing links / bitset exact cover (C)"),
    ("cpsat_solver.py", "src/p04/cpsat_solver.py + candidates.py: OR-Tools CP-SAT"),
    ("sat_solver.py", "src/p04/sat_solver.py: own CNF encoding, CaDiCaL/Glucose/Kissat via pysat, own DRAT checker"),
    ("bruteforce_count.py", "tests/p04/bruteforce_count.py: plain Python backtracking count"),
])

EXCLUDE_NOTE_WORDS = ("PARTIAL", "RESTRICTED", "ASSUMPTION", "CONDITIONAL")


# --------------------------------------------------------------------------- helpers

def ranges(ns):
    """Compress a set of ints into '1-84, 86, 88-90'."""
    ns = sorted(set(ns))
    if not ns:
        return "none"
    out, lo, prev = [], ns[0], ns[0]
    for x in ns[1:]:
        if x == prev + 1:
            prev = x
            continue
        out.append(f"{lo}-{prev}" if prev > lo else f"{lo}")
        lo = prev = x
    out.append(f"{lo}-{prev}" if prev > lo else f"{lo}")
    return ", ".join(out)


def prefix_max(ns, start=1):
    """Largest N with {start..N} contained in ns (start-1 if start not in ns)."""
    s, N = set(ns), start - 1
    while N + 1 in s:
        N += 1
    return N


def code_base(solver):
    if solver.startswith("endsearch_v1"):
        return "endsearch.c"
    if solver.startswith("dlx.c/"):
        return "dlx.c"
    if solver.startswith("cpsat_v1"):
        return "cpsat_solver.py"
    if solver.startswith("cpsat_enumerate_count"):
        return "cpsat_solver.py"      # separate model, same OR-Tools engine: merged (conservative)
    if solver.startswith("pysat_") and "scratch" in solver:
        return "cpsat_solver.py"      # shares src/p04/candidates.py with cpsat_v1: merged (conservative)
    if solver.startswith("sat_cnf_v1"):
        return "sat_solver.py"
    if solver == "bruteforce_count.py":
        return "bruteforce_count.py"
    return None


def read_ledger(path):
    rows, bad = [], []
    with open(path, "rb") as fh:
        data = fh.read()
    sha = hashlib.sha256(data).hexdigest()
    lines = data.decode("utf-8", errors="replace").split("\n")
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
            if not isinstance(rec, dict):
                raise ValueError("not an object")
            rec["_line"] = i
            rows.append(rec)
        except Exception as e:  # partial trailing line from a concurrent writer, etc.
            bad.append((i, str(e)[:80]))
    return rows, bad, sha, len(data)


# --------------------------------------------------------------------------- classification

def superseded_lines(rows):
    """Ledger line numbers made obsolete by a later NOTE ('PROVENANCE CORRECTION ... not reproducible').

    Rule: a NOTE line for (solver, n, H) whose note says 'not reproducible' supersedes every EARLIER
    UNSAT line of the same (solver, n, H) that does not record a source hash (dlx_c_sha256 /
    endsearch_c_sha256 / cnf sha256).  Lines that do record a source hash are kept.
    """
    out = {}
    for r in rows:
        if r.get("status") != "NOTE":
            continue
        note = str(r.get("note", ""))
        if "not reproducible" not in note and "unreproducible" not in note:
            continue
        for q in rows:
            if q["_line"] >= r["_line"] or q.get("status") != "UNSAT":
                continue
            if (q.get("solver"), q.get("n"), q.get("min_hits")) != (r.get("solver"), r.get("n"), r.get("min_hits")):
                continue
            p = q.get("params") or {}
            has_src = any(p.get(k) for k in ("dlx_c_sha256", "endsearch_c_sha256")) or \
                bool((p.get("cnf") or {}).get("sha256"))
            if not has_src:
                out[q["_line"]] = f"superseded by ledger line {r['_line']} (NOTE: source revision not reproducible)"
    return out


def classify(rec, superseded):
    """Return (accepted: bool, mode: 'U'|'S'|None, techniques: list[str], reason_if_rejected: str)."""
    solver = str(rec.get("solver", ""))
    note = str(rec.get("note", ""))
    p = rec.get("params") or {}
    if rec.get("status") != "UNSAT":
        return False, None, [], f"status {rec.get('status')}"
    for w in EXCLUDE_NOTE_WORDS:
        if w in note:
            return False, None, [], f"note contains {w}"
    if rec["_line"] in superseded:
        return False, None, [], superseded[rec["_line"]]
    base = code_base(solver)
    if base is None:
        return False, None, [], f"unknown solver '{solver}' (not counted)"
    tech = []

    if base == "cpsat_solver.py" and solver.startswith("cpsat_v1"):
        m = p.get("model") or {}
        if m.get("min_modulus", 2) not in (None, 2) or m.get("max_modulus") is not None \
                or m.get("first_modulus") is not None or "restricted" in solver:
            return False, None, [], "restricted model (moduli bounds / fixed first modulus)"
        if m.get("exclude_small_lanes"):
            return False, None, [], "lane-lemma exclusion (conditional on smaller n)"
        if m.get("symmetry"):
            tech.append(f"reflection lex-leader (cpsat --symmetry, depth {m.get('symmetry_depth', 1)})")
        if m.get("redundant"):
            tech.append("implied redundant constraints (--redundant " + " ".join(m["redundant"]) + ")")
        if solver == "cpsat_v1_split":
            per = p.get("per_cube") or []
            if not per or any(c[1] != "UNSAT" for c in per):
                return False, None, [], "cube split with a non-UNSAT cube"
    elif base == "cpsat_solver.py":
        pass  # enumeration count 0 (test_verifiers.py) / scratch pysat run: plain exhaustive

    elif base == "dlx.c":
        argv = [str(a) for a in (p.get("argv") or [])]
        if any(a.startswith(("--exclude-moduli", "--min-modulus", "--max-modulus", "--first")) for a in argv):
            return False, None, [], "restricted dlx run"
        if any(a.startswith("--part") for a in argv):
            return False, None, [], "single dlx part (not combined)"
        res = p.get("result") or {}
        if res and (res.get("count", 0) != 0 or res.get("count_complete") is False):
            return False, None, [], "dlx result not a complete zero count"
        if "--sym" in argv or res.get("sym") is True:
            tech.append("reflection symmetry breaking (dlx --sym)")
        if "--probe" in argv or (res.get("probe") or 0) > 0:
            tech.append("probe row-deletion pruning (dlx --probe)")

    elif base == "endsearch.c":
        ps = p.get("part_statuses")
        if ps is not None and any(s != "UNSAT" for s in ps):
            return False, None, [], "endsearch split with a non-UNSAT part"
        if p.get("symmetry") is True or "reflection symmetry" in note:
            tech.append("reflection symmetry breaking (endsearch -s, mod(1)<=mod(n))")
        if solver == "endsearch_v1_count" and p.get("count", 0) != 0:
            return False, None, [], "nonzero count"

    elif base == "sat_solver.py":
        e = p.get("encoding") or {}
        if e.get("exclude_moduli") or e.get("min_modulus", 2) not in (None, 2):
            return False, None, [], "restricted CNF (excluded moduli / min modulus)"
        pc = p.get("proof_check")
        if isinstance(pc, dict) and pc.get("result") not in (None, "VERIFIED"):
            return False, None, [], f"proof check {pc.get('result')}"
        if isinstance(pc, str) and pc != "VERIFIED":
            return False, None, [], f"proof check {pc}"
        if (e.get("sym_depth") or 0) > 0:
            tech.append(f"reflection lex-leader (sat --sym-depth {e.get('sym_depth')})")

    elif base == "bruteforce_count.py":
        if p.get("exhaustive") is False:
            return False, None, [], "not exhaustive"

    return True, ("S" if tech else "U"), tech, ""


def proof_checked(rec):
    pc = (rec.get("params") or {}).get("proof_check")
    return isinstance(pc, dict) and pc.get("result") == "VERIFIED"


# --------------------------------------------------------------------------- auxiliary: t <= 1 scan

def _classes_hits(n, classes):
    return [len(range((a - 1) % m + 1, n + 1, m)) for a, m in classes]


def _mirror(n, classes):
    """Reflection x -> n+1-x of a cover given as (a, m) pairs; returns normalised frozenset."""
    out = []
    for a, m in classes:
        a0 = (a - 1) % m + 1
        e = a0 + ((n - a0) // m) * m
        out.append(((n + 1 - e - 1) % m + 1, m))
    return frozenset(out)


def t1_scan(repo):
    """Evidence that no IRDCS of length n has <= 1 two-hit class (t <= 1), per n.

    Sources (all exhaustive endsearch runs, one code base; see research/P04_ENDSEARCH_REVIEW.md for the
    -t/-L cap validation):
      * n <= 28: data/p04/bruteforce_counts.json H=2 table: count 0 (no IRDCS at all), except n = 11 and
        n >= 17 (handled below / by the cap file);  n = 11: count 2 = the cover
        tests/p04/data/pos_h2_n011.json and its (distinct) mirror image, both with four 2-hit classes;
      * n = 17..52: results/P04/sweeps/min_two_hit_cap.txt, 't<=2: status=UNSAT' (implies t <= 1 UNSAT);
      * n = 53: results/P04/construct/counts_lowdefect.txt count mode 'cap=2/3 count=2' = the stored
        t = 2 certificate and its distinct mirror, so no cover with t <= 1;
      * n = 54: results/P04/sweeps/min_two_hit_t12_54_90.txt 'cap=1/3 status=UNSAT';
      * n >= 55: results/P04/sweeps/live/min_two_hit_t1_55_100.txt (live log of the running scan),
        falling back to the committed .snapshot.
    """
    ev, sat = {}, []
    # n = 1, 2: a class with >= 2 hits needs a + m <= n with a >= 1, m >= 2, so n >= 3; no IRDCS exists.
    for n in (1, 2):
        ev[n] = "no class with >= 2 hits exists (a + m <= n forces n >= 3)"
    # n <= 16 via brute-force H=2 counts
    try:
        tab = json.load(open(os.path.join(repo, "data/p04/bruteforce_counts.json")))["tables"]["2"]
        for r in tab:
            if r.get("finished") and r.get("count") == 0:
                ev[r["n"]] = "no IRDCS at all (bruteforce_counts.json)"
        c11 = json.load(open(os.path.join(repo, "tests/p04/data/pos_h2_n011.json")))
        cls = [tuple(x) for x in c11["classes"]]
        row11 = [r for r in tab if r["n"] == 11]
        if row11 and row11[0].get("finished") and row11[0]["count"] == 2:
            t = sum(1 for h in _classes_hits(11, cls) if h == 2)
            norm = frozenset(((a - 1) % m + 1, m) for a, m in cls)
            if t >= 2 and _mirror(11, cls) != norm:
                ev[11] = f"2 IRDCS = one cover + its mirror, each with {t} two-hit classes"
    except Exception as e:  # pragma: no cover
        ev["_error_small"] = str(e)
    pat = re.compile(r"n=(\d+)\s+t<=2:\s+status=(\w+)")
    try:
        for line in open(os.path.join(repo, "results/P04/sweeps/min_two_hit_cap.txt")):
            m = pat.search(line)
            if m and m.group(2) == "UNSAT":
                ev.setdefault(int(m.group(1)), "t<=2 UNSAT (min_two_hit_cap.txt)")
    except OSError:
        pass
    # n = 53 by count + certificate
    try:
        for line in open(os.path.join(repo, "results/P04/construct/counts_lowdefect.txt")):
            if line.startswith("n=53 ") and "cap=2/3" in line and "count=2 " in line and "sym=0" in line:
                f = glob.glob(os.path.join(repo, "results/P04/construct/near_miss/irdcs_n53_t2_*.json"))
                if f:
                    c = json.load(open(f[0]))
                    cls = [tuple(x) for x in c["classes"]]
                    t = sum(1 for h in _classes_hits(53, cls) if h == 2)
                    norm = frozenset(((a - 1) % m + 1, m) for a, m in cls)
                    if t == 2 and _mirror(53, cls) != norm:
                        ev[53] = "exactly 2 covers with t<=2 (count mode) = stored t=2 certificate + mirror"
    except OSError:
        pass
    pat2 = re.compile(r"n=(\d+) H=2 status=(\w+) .*cap=1/3")
    for rel in ("results/P04/sweeps/min_two_hit_t12_54_90.txt",
                "results/P04/sweeps/live/min_two_hit_t1_55_100.txt",
                "results/P04/sweeps/min_two_hit_t1_55_100.txt.snapshot"):
        try:
            for line in open(os.path.join(repo, rel)):
                m = pat2.search(line)
                if not m:
                    continue
                n, st = int(m.group(1)), m.group(2)
                if st == "UNSAT":
                    ev.setdefault(n, f"t<=1 UNSAT ({os.path.basename(rel)})")
                elif st == "SAT":
                    sat.append((n, rel))
        except OSError:
            pass
    ns = [k for k in ev if isinstance(k, int)]
    return ev, prefix_max(ns, 1), sat


def log_seconds(path, pat=re.compile(r"secs=([0-9.]+)")):
    """Sum every 'secs=' field (a line of min_two_hit_cap.txt carries two: t<=2 and t<=3)."""
    tot = 0.0
    try:
        for line in open(path):
            for s in pat.findall(line):
                tot += float(s)
    except OSError:
        pass
    return tot


# --------------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ledger", default=os.path.join(HERE, "ledger.jsonl"))
    ap.add_argument("--out", default=os.path.join(HERE, "COVERAGE.md"))
    ap.add_argument("--min-hits", type=int, default=3)
    ap.add_argument("--stdout", action="store_true", help="print the markdown instead of writing --out")
    args = ap.parse_args(argv)
    H = args.min_hits

    rows, bad, sha, nbytes = read_ledger(args.ledger)
    now = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sup = superseded_lines(rows)

    acc = []                          # accepted H lines
    rej = Counter()
    rej_examples = {}
    for r in rows:
        if r.get("min_hits") != H:
            continue
        ok, mode, tech, why = classify(r, sup)
        if ok:
            acc.append((r, mode, tech))
        else:
            key = re.sub(r"\d+", "#", why)
            rej[key] += 1
            rej_examples.setdefault(key, r["_line"])

    # per base / per solver sets
    by_base = {b: {"U": set(), "S": set(), "tech": defaultdict(set), "solvers": set()} for b in BASES}
    by_solver = defaultdict(lambda: {"U": set(), "S": set(), "tech": defaultdict(set), "proof": set(), "lines": 0})
    for r, mode, tech in acc:
        b, n, s = code_base(r["solver"]), r["n"], r["solver"]
        by_base[b][mode].add(n)
        by_base[b]["solvers"].add(s)
        by_solver[s][mode].add(n)
        by_solver[s]["lines"] += 1
        if proof_checked(r):
            by_solver[s]["proof"].add(n)
        for t in tech:
            by_base[b]["tech"][t].add(n)
            by_solver[s]["tech"][t].add(n)

    max_n = max([r["n"] for r, _, _ in acc] + [0])
    any_bases = {n: {b for b in BASES if n in by_base[b]["U"] | by_base[b]["S"]} for n in range(1, max_n + 1)}
    unc_bases = {n: {b for b in BASES if n in by_base[b]["U"]} for n in range(1, max_n + 1)}

    def N_k(table, k):
        N = 0
        while N + 1 in table and len(table[N + 1]) >= k:
            N += 1
        return N

    N1, N2, N3 = N_k(any_bases, 1), N_k(any_bases, 2), N_k(any_bases, 3)
    N1u, N2u, N3u = N_k(unc_bases, 1), N_k(unc_bases, 2), N_k(unc_bases, 3)
    covered_any = {n for n in any_bases if any_bases[n]}

    ev, Nt1, t1_sat = t1_scan(REPO)

    # compute (all statuses, all H) from the ledger
    comp = Counter()
    for r in rows:
        try:
            comp[code_base(str(r.get("solver", ""))) or str(r.get("solver"))] += float(r.get("seconds") or 0) * float(r.get("threads") or 1)
        except (TypeError, ValueError):
            pass
    scan_secs = log_seconds(os.path.join(REPO, "results/P04/sweeps/live/min_two_hit_t1_55_100.txt")) + \
        log_seconds(os.path.join(REPO, "results/P04/sweeps/min_two_hit_t12_54_90.txt")) + \
        log_seconds(os.path.join(REPO, "results/P04/sweeps/min_two_hit_cap.txt"))
    lowdef_secs = log_seconds(os.path.join(REPO, "results/P04/construct/counts_lowdefect.txt"))

    # ------------------------------------------------------------------ markdown
    L = []
    w = L.append
    w(f"# P04 coverage of H = {H} infeasibility (generated)")
    w("")
    w(f"Generated by `results/P04/summarize_ledger.py` at **{now}** from `results/P04/ledger.jsonl` "
      f"({nbytes} bytes, {len(rows)} parsed lines, sha256 `{sha[:16]}…`). "
      f"{len(bad)} unparseable line(s)" + (f" (line numbers {[b[0] for b in bad][:5]}; a trailing partial line "
                                          f"means a sweep was writing)" if bad else "") + ".")
    w("The ledger is append-only and sweeps may still be running: **re-run the script for current numbers.** "
      "Do not edit this file by hand.")
    w("")
    w("A ledger line counts only if its status is UNSAT and it passes the filters in the script docstring "
      "(no PARTIAL/RESTRICTED/ASSUMPTION/CONDITIONAL note, no restricted moduli, no lane lemma, no failed proof "
      "check, not superseded). UNSAT means an exhaustive search (or a solver refutation) found no cover of "
      "[1,n] with pairwise distinct moduli >= 2, exact coverage and >= H hits per class.")
    w("")
    w("## Headline")
    w("")
    w("| statement (for every n <= N) | counting all accepted lines | counting UNCONDITIONAL lines only |")
    w("|---|---|---|")
    w(f"| UNSAT from >= 1 code base | **N = {N1}** | N = {N1u} |")
    w(f"| UNSAT from >= 2 independent code bases | **N = {N2}** | N = {N2u} |")
    w(f"| UNSAT from >= 3 independent code bases | N = {N3} | N = {N3u} |")
    w("")
    extra = sorted(n for n in covered_any if n > N1)
    if extra:
        w(f"Accepted UNSAT lines beyond the contiguous range (n > {N1}): {ranges(extra)}.")
    else:
        w(f"No accepted UNSAT line exists for any n > {N1}.")
    single = [n for n in range(N2 + 1, N1 + 1) if len(any_bases[n]) == 1]
    if single:
        w("")
        w(f"n in ({N2}, {N1}] resting on a single code base: {ranges(single)} "
          f"(code base: {', '.join(sorted({b for n in single for b in any_bases[n]}))}).")
    w("")
    w("Independent code bases: " + "; ".join(f"`{b}` ({d})" for b, d in BASES.items()) + ".")
    w("")
    w("## Per code base")
    w("")
    w("| code base | ledger solvers | UNSAT n (all accepted) | contiguous from 1 | UNCONDITIONAL n | sym./pruning-only n | techniques (n where used) |")
    w("|---|---|---|---|---|---|---|")
    for b in BASES:
        d = by_base[b]
        alln = d["U"] | d["S"]
        sonly = d["S"] - d["U"]
        techs = "; ".join(f"{t}: {ranges(ns)}" for t, ns in sorted(d["tech"].items())) or "none"
        pm = prefix_max(alln)
        contig = f"1..{pm}" if pm >= 1 else (f"- (starts at n = {min(alln)})" if alln else "-")
        w(f"| `{b}` | {', '.join(f'`{s}`' for s in sorted(d['solvers'])) or '-'} | {ranges(alln)} | "
          f"{contig} | {ranges(d['U'])} | {ranges(sonly)} | {techs} |")
    w("")
    w("## Per ledger solver name")
    w("")
    w("| solver | code base | accepted lines | UNCONDITIONAL n | with sym./pruning n | proof-checked (DRAT/DRUP VERIFIED) n |")
    w("|---|---|---|---|---|---|")
    for s in sorted(by_solver):
        d = by_solver[s]
        w(f"| `{s}` | `{code_base(s)}` | {d['lines']} | {ranges(d['U'])} | {ranges(d['S'])} | "
          f"{ranges(d['proof']) if d['proof'] else '-'} |")
    w("")
    w("## Ignored lines (min_hits = %d)" % H)
    w("")
    w("| reason | lines | example ledger line |")
    w("|---|---|---|")
    for k, v in rej.most_common():
        w(f"| {k} | {v} | {rej_examples[k]} |")
    w("")
    w("## Per-n matrix")
    w("")
    w("`U` = an UNCONDITIONAL UNSAT line exists; `S` = only lines using sound symmetry breaking/pruning; "
      "`.` = no accepted line. Columns: endsearch.c, dlx.c, cpsat_solver.py, sat_solver.py, bruteforce_count.py.")
    w("")
    w("| n | endsearch | dlx | cpsat | sat | brute | #bases (all) | #bases (uncond.) |")
    w("|---|---|---|---|---|---|---|---|")
    for n in range(1, max_n + 1):
        cells = []
        for b in BASES:
            d = by_base[b]
            cells.append("U" if n in d["U"] else ("S" if n in d["S"] else "."))
        w(f"| {n} | " + " | ".join(cells) + f" | {len(any_bases[n])} | {len(unc_bases[n])} |")
    w("")
    w("## Auxiliary: exhaustive scan 'no IRDCS with <= 1 two-hit class'")
    w("")
    w("An H = 3 cover of length n restricts to an IRDCS of length n-1 with at most one 2-hit class "
      "(restriction lemma, `research/P04_PROOF_ATTEMPT.md` Lemma 1.3(b), refereed). For n >= 17 the evidence "
      "below is exhaustive but comes from ONE code base (`endsearch.c` with the short-class cap `-t T -L 3`: "
      "T = 2 for n <= 52, count mode at n = 53, T = 1 for n >= 54; the T = 1 runs use sound reflection "
      "symmetry breaking, `-s` as printed for n <= 64 and `-S` per `results/P04/sweeps/run_min_two_hit_t1.sh` "
      "afterwards). It has not been reproduced by a second solver. n <= 16 rests on the H = 2 brute-force "
      "counts (`bruteforce_count.py`).")
    w("")
    w(f"* **No IRDCS with <= 1 two-hit class exists for any n <= {Nt1}** (contiguous from n = 1).")
    lo = sorted(k for k in ev if isinstance(k, int))
    w(f"* Evidence per n is available for: {ranges(lo)}.")
    srcs = Counter(re.sub(r"\(.*?\)", "", v).strip() if isinstance(v, str) else v for k, v in ev.items() if isinstance(k, int))
    w("* Sources: " + "; ".join(f"{k} [{c} n]" for k, c in srcs.most_common()) + ".")
    if t1_sat:
        w(f"* **A t <= 1 SAT line was found in the scan logs: {t1_sat}. Inspect immediately.**")
    else:
        w("* No SAT line (t <= 1 cover) appears in any scan log.")
    w("")
    w("## Compute recorded in the ledger (estimate)")
    w("")
    w("Sum over **all** ledger lines (every H, every status) of `seconds * threads`. `seconds` is wall time "
      "(for split runs the slowest part), on a shared 4-CPU VM with load 5-7, so this over-states pure CPU time "
      "for some lines and omits work not written to the ledger.")
    w("")
    w("| code base / solver | CPU-hours (seconds*threads/3600) |")
    w("|---|---|")
    tot = 0.0
    for k, v in sorted(comp.items(), key=lambda kv: -kv[1]):
        w(f"| `{k}` | {v / 3600:.2f} |")
        tot += v
    w(f"| **total ledger** | **{tot / 3600:.2f}** |")
    w("")
    w(f"Not in the ledger: the two-hit-class scans (log `secs` fields: {scan_secs / 3600:.2f} h so far, "
      f"single thread, plus any n still running) and the low-defect counts ({lowdef_secs / 3600:.2f} h). "
      "Agent-reported compute for proofs, reviews and the construction line is not in the ledger; see "
      "`RESEARCH_STATUS.md` (Compute spent) and the P04 report.")
    w("")
    md = "\n".join(L) + "\n"

    summary = (f"H={H}: >=1 base: N={N1} (uncond {N1u}); >=2 bases: N={N2} (uncond {N2u}); "
               f">=3 bases: N={N3} (uncond {N3u}); t<=1 scan: no IRDCS with <=1 two-hit class for n<={Nt1}; "
               f"ledger lines={len(rows)} unparseable={len(bad)} sha256={sha[:16]}")
    if args.stdout:
        sys.stdout.write(md)
    else:
        tmp = args.out + ".tmp"
        with open(tmp, "w") as fh:
            fh.write(md)
        os.replace(tmp, args.out)
        print(f"wrote {args.out}")
    print(summary, file=sys.stderr if args.stdout else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
