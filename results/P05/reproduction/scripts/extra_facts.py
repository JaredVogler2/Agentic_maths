#!/usr/bin/env python3
"""A3: collect the facts make_summary.py needs besides post_process.json and the two verify_set reports.
Writes A3/extra_facts.json.  Run after the regeneration, post_process.py, verify_set.py (part B),
check_jsonl.sh (part B) and tool_controls.py (both sets)."""
import collections
import hashlib
import json
import os
import re
import subprocess

A3 = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3"
CLONE = f"{A3}/clone"
REPO = "/home/user/Agentic_maths"
H = ([("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)]
     + [("P", n) for n in range(17, 109)])


def sh(cmd, cwd=None):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd).stdout.strip()


def stream_summary(log):
    """(command, SUMMARY line, exit) triples from a check_jsonl.sh log."""
    out = []
    cur = None
    for l in open(log):
        l = l.rstrip("\n")
        if l.startswith("+ "):
            cur = {"command": l[2:].split("\n")[0][:400]}
        elif cur is not None and (l.startswith("SUMMARY") or re.match(r"^(P|N3|M3) n sequence", l)):
            cur.setdefault("result", []).append(l)
        elif cur is not None and l.startswith("  -> exit"):
            cur["exit"] = int(l.split()[-1])
            out.append(cur)
            cur = None
        elif l.startswith("CHECK_JSONL overall"):
            out.append({"overall": l.split(":")[-1].strip()})
    return out


def main():
    facts = {}
    head = sh(f"git -C {CLONE} rev-parse HEAD")
    facts["clone"] = {
        "command": f"git clone /home/user/Agentic_maths {CLONE}",
        "clone_made_utc": "2026-09-24T12:14Z (repo HEAD was 5adbcfc at that time)",
        "source_repo_head_at_report_time": sh(f"git -C {REPO} rev-parse HEAD"),
        "p05_paths_unchanged_between_clone_head_and_report_head": sh(
            f"git -C {REPO} diff --quiet {head} HEAD -- src/p05 verifiers/p05_verify.c verifiers/p05_verify.py "
            f"verifiers/p05_verify_rs verifiers/p04_verify.py results/P05 research/P05_PROOF.md && echo yes || echo no"),
        "clone_head": head,
        "clone_branch": sh(f"git -C {CLONE} branch --show-current"),
        "clone_head_commit_date": sh(f"git -C {CLONE} log -1 --format=%cI"),
        "clone_head_subject": sh(f"git -C {CLONE} log -1 --format=%s"),
        "git_status_porcelain_after_all_runs": sh(f"git -C {CLONE} status --porcelain"),
        "src_verifiers_results_identical_to_cc8ec2a": sh(
            f"git -C {CLONE} diff --quiet cc8ec2a {head} -- src verifiers results && echo yes || echo no"),
        "earlier_interrupted_attempt": (
            "A first A3 run (clone of cc8ec2a, identical src/, verifiers/ and results/) was cut off by a container "
            "restart after P 17-108, N3 41-81 and M3 exact 109-278 (all SAT) and M3 279-280 (UNKNOWN at 120 s). "
            "Its outputs are archived in scratchpad a3/attempt1_interrupted/ and are NOT used; everything reported "
            "here comes from the fresh clone and the uninterrupted rerun."),
    }
    facts["per_file_commands"] = [
        f"gcc -O2 -Wall -Wextra -Werror -o {A3}/bin/p05_verify_c verifiers/p05_verify.c   (cwd = clone)",
        "cargo build --release --offline -j 2   (cwd = clone/verifiers/p05_verify_rs)",
        f"{A3}/bin/p05_verify_c --min-hits 2 --min-modulus M FILE   (M = 3 for P and M3, 2 for N3)",
        "python3 verifiers/p05_verify.py --min-hits 2 --min-modulus M FILE   (definition mode: no --fast; "
        "output must say mode=definition)",
        "verifiers/p05_verify_rs/target/release/p05_verify_rs --min-hits 2 --min-modulus M --family-check "
        "--path-check --require-normalized --methods-required 3 --expect-family F --expect-n N FILE   "
        "(output must say methods=array+crt+literal)",
        f"{A3}/fresh_check.py (in-process check_cert(raw, F, N))",
        f"python3 {A3}/verify_set.py BASE_DIR OUT.json   (driver for the four checks above, all 351 (H) files)",
        f"bash {A3}/check_jsonl.sh JSONL WORKDIR   (stream checks: fresh --h-jsonl, Rust --jsonl, per-family C/PY/Rust streams)",
        f"python3 {A3}/tool_controls.py BASE_DIR WORKDIR   (negative controls for C/PY/Rust)",
        f"python3 {A3}/fresh_check.py --selftest BASE_DIR   (negative controls for the fresh checker)",
    ]
    facts["part_a_stream"] = stream_summary(f"{A3}/committed_stream/check.log")
    facts["part_b_stream"] = stream_summary(f"{A3}/regen_stream/check.log")
    # committed ledger provenance of the 351 committed files
    rows = [json.loads(l) for l in open(f"{CLONE}/results/P05/ledger.jsonl") if l.strip()]
    match = 0
    prov = collections.Counter()
    for f, n in H:
        s = hashlib.sha256(open(f"{CLONE}/results/P05/base/{f}/n{n:04d}.json", "rb").read()).hexdigest()
        r = [x for x in rows if x["family"] == f and x["n"] == n and x["status"] == "SAT" and x.get("cert_sha256") == s]
        if r:
            match += 1
            prov[f"{f} {r[-1].get('method', 'exact')} {'hinted' if r[-1].get('hint') else 'no hint'}"] += 1
    # regenerated vs committed, by how the committed file was found
    pp0 = json.load(open(f"{A3}/out/post_process.json"))
    cmpc = collections.Counter()
    for q in pp0["per_certificate"]:
        s = hashlib.sha256(open(f"{CLONE}/results/P05/base/{q['family']}/n{q['n']:04d}.json", "rb").read()).hexdigest()
        r = [x for x in rows if x["family"] == q["family"] and x["n"] == q["n"] and x["status"] == "SAT"
             and x.get("cert_sha256") == s][-1]
        key = (f"{q['family']} committed={r.get('method', 'exact')}{'+hint' if r.get('hint') else ''} "
               f"regenerated={q['method']}")
        cmpc[key + (" identical" if q["identical_to_committed"] else " different")] += 1
    facts["comparison_with_committed"] = dict(sorted(cmpc.items()))
    facts["ledger_cert_sha256_matches"] = f"{match}/351 committed (H) files have a SAT row in results/P05/ledger.jsonl with equal cert_sha256"
    facts["committed_provenance"] = dict(sorted(prov.items()))
    # self tests
    st = sh(f"python3 {A3}/fresh_check.py --selftest {CLONE}/results/P05/base | tail -2")
    st2 = sh(f"python3 {A3}/fresh_check.py --selftest {A3}/regen/base | tail -2")
    facts["self_tests"] = {
        "fresh_check_selftest_on_committed": st.splitlines(),
        "fresh_check_selftest_on_regenerated": st2.splitlines(),
        "tool_controls_on_committed": json.load(open(f"{A3}/controls_committed.json")),
        "tool_controls_on_regenerated": json.load(open(f"{A3}/controls_regen.json")),
    }
    # commands actually run for the regeneration
    cmds = []
    for logname in ("run.log", "retry.log"):
        p = f"{A3}/regen/{logname}"
        if os.path.exists(p):
            for l in open(p):
                if l.startswith("=== CMD"):
                    cmds.append(l.strip()[len("=== CMD "):])
    facts["regen_commands"] = cmds
    facts["retries"] = json.load(open(f"{A3}/retries.json")) if os.path.exists(f"{A3}/retries.json") else []
    pb = json.load(open(f"{A3}/partB_regen_H.json"))
    pp = json.load(open(f"{A3}/out/post_process.json"))
    ok = (pb["tally"]["ALL4"] == 351 and pp["regenerated"] == 351 and not pp["problems"]
          and all(s.get("exit", 0) == 0 for s in facts["part_b_stream"] if "exit" in s))
    facts["part_b_verdict"] = ("351/351 (H) certificates regenerated from scratch without hints; every one accepted "
                               "by the C verifier, the Python verifier (definition mode), the Rust verifier "
                               "(--family-check --path-check --require-normalized --methods-required 3) and the "
                               "A3 fresh checker" if ok else "INCOMPLETE OR FAILED -- see provenance_problems")
    json.dump(facts, open(f"{A3}/extra_facts.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in facts.items() if k not in ("self_tests",)}, indent=1)[:4000])


if __name__ == "__main__":
    main()
