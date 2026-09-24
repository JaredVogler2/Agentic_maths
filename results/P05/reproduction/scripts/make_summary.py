#!/usr/bin/env python3
"""A3 audit: assemble summary.json from the verification and provenance outputs.
Usage: make_summary.py OUT_DIR   (reads OUT_DIR/post_process.json and the a3/*.json reports)"""
import hashlib
import json
import subprocess
import sys

A3 = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3"
CLONE = f"{A3}/clone"


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def strip_rows(rep):
    return {k: v for k, v in rep.items() if k != "rows"}


def main():
    out = sys.argv[1]
    pp = json.load(open(f"{A3}/out/post_process.json"))
    pa = json.load(open(f"{A3}/partA_committed_H.json"))
    pb = json.load(open(f"{A3}/partB_regen_H.json"))
    extra = json.load(open(f"{A3}/extra_facts.json"))
    env = {
        "python": sh("python3 --version"),
        "ortools": sh("python3 -c 'import ortools; print(ortools.__version__)'"),
        "protobuf": sh("python3 -c 'import google.protobuf as p; print(p.__version__)'"),
        "gcc": sh("gcc --version | head -1"),
        "rustc": sh("rustc --version"),
        "cargo": sh("cargo --version"),
        "git": sh("git --version"),
        "cpu": sh("lscpu | grep 'Model name' | sed 's/Model name:[ ]*//'") + " x " + sh("nproc") + " (shared with other agents)",
        "kernel": sh("uname -sr"),
    }
    srcs = ["verifiers/p05_verify.c", "verifiers/p05_verify.py", "verifiers/p05_verify_rs/src/main.rs",
            "verifiers/p05_verify_rs/Cargo.toml", "verifiers/p04_verify.py", "src/p05/base_search.py",
            "src/p05/families.py", "src/p05/README.md", "research/P05_PROOF.md", "results/P05/ledger.jsonl"]
    src_sha = {s: sha_file(f"{CLONE}/{s}") for s in srcs}
    per_a = {f"{r['family']}/{r['n']}": {"sha256": r["sha256"], "k": r["k"],
                                          "C": r["C"][0], "PY": r["PY"][0], "RS": r["RS"][0], "FRESH": r["FRESH"][0]}
             for r in pa["rows"]}
    per_b = {f"{r['family']}/{r['n']}": r for r in pb["rows"]}
    per_cert = []
    for p in pp["per_certificate"]:
        key = f"{p['family']}/{p['n']}"
        v = per_b[key]
        assert v["sha256"] == p["sha256"]
        q = dict(p)
        q["verified"] = {"C": v["accepted"]["C"], "PY_definition": v["accepted"]["PY"],
                         "RS": v["accepted"]["RS"], "FRESH": v["accepted"]["FRESH"]}
        per_cert.append(q)
    summary = {
        "audit": "A3: clean-clone reproduction of the 351 (H) certificates of research/P05_PROOF.md section 5",
        "date": "2026-09-24",
        "context": {
            "candidate_theorem": "for every n >= 17 there is an IRDCS of length n with minimum modulus >= 3; "
                                 "for every n >= 109 there is one with every modulus divisible by 3",
            "proof": "research/P05_PROOF.md (PROOF_DRAFT, conditional on (H))",
            "prior_art_label": "APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW",
            "not_claimed": "SOLVED; unconditional novelty",
        },
        "H": {"P": [17, 108], "N3": [41, 81], "M3": [109, 326], "count": 351,
              "predicates": {"P": "every m >= 3", "N3": "no m divisible by 3", "M3": "every m divisible by 3"}},
        "clone": extra["clone"],
        "environment": env,
        "source_sha256_in_clone": src_sha,
        "part_a_committed_H": {
            "verdict": "351/351 accepted by all four checkers; every family predicate holds",
            "manifest_sha256": pa["manifest_sha256"],
            "manifest_matches_proof_11_2": pa["manifest_sha256"] == "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b",
            "per_file_commands": extra["per_file_commands"],
            "tally": pa["tally"], "by_family": pa["by_family"],
            "seconds_total": pa["seconds_total"], "seconds_per_tool": pa["seconds_per_tool"],
            "stream_checks": extra["part_a_stream"],
            "ledger_cert_sha256_matches": extra["ledger_cert_sha256_matches"],
            "committed_provenance": extra["committed_provenance"],
            "tool_self_tests": {
                "fresh_check_selftest": extra["self_tests"]["fresh_check_selftest_on_committed"],
                "tool_controls": extra["self_tests"]["tool_controls_on_committed"]},
            "per_file": per_a,
        },
        "part_b_regeneration": {
            "verdict": extra["part_b_verdict"],
            "commands": extra["regen_commands"],
            "rules": {"hint_files": "none (no --hint-json; every ledger row has hint == null)",
                      "workers": "2 (one CP-SAT process at a time)",
                      "seed": "0 unless a retry says otherwise",
                      "output_locations": [f"{A3}/regen/base", f"{A3}/regen/ledger.jsonl"],
                      "regen_base_dir_empty_at_start": True,
                      "skip_existing_used": False},
            "clone_head_in_every_ledger_row": pp["clone_head"],
            "base_search_sha256": pp["base_search_sha256"],
            "ledger_rows": pp["ledger_rows"],
            "provenance_problems": pp["problems"],
            "families": pp["families"],
            "phases": pp["phases"],
            "nonsat_attempts_on_H": pp["nonsat_attempts_on_H"],
            "retries": extra.get("retries", []),
            "regenerated_manifest_sha256": pp["regenerated_manifest_sha256"],
            "regenerated_H_jsonl_sha256": pp["regenerated_jsonl_sha256"],
            "verification_per_file": strip_rows(pb),
            "verification_stream": extra["part_b_stream"],
            "comparison_with_committed": extra["comparison_with_committed"],
            "tool_self_tests_on_regenerated": {
                "fresh_check_selftest": extra["self_tests"]["fresh_check_selftest_on_regenerated"],
                "tool_controls": extra["self_tests"]["tool_controls_on_regenerated"]},
        },
        "extras": json.load(open(f"{A3}/robustness.json")),
        "per_certificate": per_cert,
    }
    # readable top level, one compact line per certificate for the two long per-file tables
    pf = summary["part_a_committed_H"]["per_file"]
    pc = summary["per_certificate"]
    summary["part_a_committed_H"]["per_file"] = "@@PER_FILE@@"
    summary["per_certificate"] = "@@PER_CERT@@"
    text = json.dumps(summary, indent=1)
    pf_txt = "{\n" + ",\n".join(f"   {json.dumps(k)}: {json.dumps(v)}" for k, v in pf.items()) + "\n  }"
    pc_txt = "[\n" + ",\n".join("  " + json.dumps(x) for x in pc) + "\n ]"
    text = text.replace('"@@PER_FILE@@"', pf_txt).replace('"@@PER_CERT@@"', pc_txt)
    assert json.loads(text)["per_certificate"] == pc and json.loads(text)["part_a_committed_H"]["per_file"] == pf
    with open(f"{out}/summary.json", "w") as fh:
        fh.write(text + "\n")
    print("wrote", f"{out}/summary.json")


if __name__ == "__main__":
    main()
