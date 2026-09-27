#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
W="${P05_VERIFY_OUT:-$(mktemp -d "${TMPDIR:-/tmp}/p05-publication.XXXXXX")}"
mkdir -p "$W"
W="$(cd "$W" && pwd)"
# Stale evidence from an earlier run must never survive into this one.
rm -rf "$W/PASS.txt" "$W"/*.json "$W"/*.jsonl "$W/cleanroom" "$W/h351_bases"
export CARGO_TARGET_DIR="$W/rust-target"
# No environment override may weaken the gate: quick modes, a foreign repository, or python -O (which strips asserts).
test "${P05_AUDIT_QUICK:-0}" != 1
unset P05_AUDIT_QUICK P05_REPO PYTHONOPTIMIZE

echo "P05 publication verification; evidence directory: $W"
python3 - "$W" <<'PY'
import importlib.metadata, json, pathlib, platform, sys
import numpy, sympy, z3
expected={"numpy":"2.1.3", "sympy":"1.13.3", "mpmath":"1.3.0", "z3-solver":"4.13.3.0"}
actual={name:importlib.metadata.version(name) for name in expected}
if actual != expected: raise SystemExit(f"Install scripts/p05/requirements-publication.txt: {actual}")
data={"python":sys.version,"platform":platform.platform(),"packages":actual,"z3":z3.get_version_string()}
pathlib.Path(sys.argv[1],"environment.json").write_text(json.dumps(data,indent=2)+"\n")
print(json.dumps(data))
PY
cc --version | head -1
rustup run 1.85.1 rustc --version

echo "[1/10] Build the C verifier; build and test the Rust verifier"
cc -O2 -std=c11 -Wall -Wextra -Werror -o "$W/p05_verify_c" verifiers/p05_verify.c
cargo +1.85.1 build --release --locked --offline --manifest-path verifiers/p05_verify_rs/Cargo.toml
cargo +1.85.1 test --release --locked --offline --manifest-path verifiers/p05_verify_rs/Cargo.toml

echo "[2/10] Exact H351 definition, hashes, set completeness and checker controls"
python3 tests/p05/test_publication_gate.py
python3 scripts/p05/check_h351.py --json "$W/h351.json"

echo "[3/10] H351-only construction sweep, three-language H351 cross-check and negative controls"
# The sweep and the large-n covers are built from a directory holding ONLY the 351 manifest files, so this step
# exercises the theorem's finite dependency and nothing else from results/P05/base/.
python3 - "$W/h351_bases" <<'PY'
import pathlib, shutil, sys
out = pathlib.Path(sys.argv[1])
rows = pathlib.Path("results/P05/verification/H351_manifest.sha256").read_text().split("\n")
paths = [r.split()[1] for r in rows if r.strip()]
assert len(paths) == 351, len(paths)
for p in paths:
    fam, name = p.split("/")[-2:]
    (out / fam).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, out / fam / name)
assert sum(1 for _ in out.glob("*/n*.json")) == 351
PY
export P05_BASE_DIR="$W/h351_bases"
python3 -m src.p05.construct --base-dir "$P05_BASE_DIR" --range 17 100000 > "$W/sweep.jsonl"
python3 results/P05/verification/index_check.py "$W/sweep.jsonl" 17 100000 > "$W/sweep_index.json"
python3 results/P05/verification/negative_controls.py "$W/sweep.jsonl" "$W/negative.jsonl"
python3 scripts/p05/crosscheck_publication.py --c "$W/p05_verify_c" \
  --rust "$W/rust-target/release/p05_verify_rs" --out "$W"

echo "[4/10] Extra corpus cross-check (622 certificates; outside the logical H351 dependency)"
python3 results/P05/verification/verify_bases.py "$W/p05_verify_c" "$W/base_results.json"

echo "[5/10] Full structural and Z3 symbolic lemma audit"
python3 tests/p05/audit_lemmas.py --summary-out "$W/lemmas.json"

echo "[6/10] Full induction thresholds, including mandatory SymPy proofs"
# Optional CP-SAT seed-count optimization is not a theorem dependency.
# All 158 threshold/closure checks run at full ranges.
python3 tests/p05/audit_thresholds.py --no-disk-min --json "$W/thresholds.json"

echo "[7/10] Full hidden-assumption audit"
python3 tests/p05/audit_hidden.py --json "$W/hidden.json"

echo "[8/10] H351-only construction from the proof, independently implemented"
python3 tests/p05/cleanroom_construct.py --hi 2000 --nrandom 10 \
  --cver "$W/p05_verify_c" --out "$W/cleanroom"

echo "[9/10] Minimal two-minute H351 check and recursion replay (reviewer-readable, fail-closed)"
python3 results/P05/verification/minimal_independent_check.py

echo "[10/10] Independent reconstruction from definitions (H351, lane lemma, Z3 step arithmetic, reachability, sensitivity)"
python3 tests/p05/reconstruct_independent.py --json "$W/reconstruction.json"
printf '%s\n' P05_PUBLICATION_VERIFY_PASS > "$W/PASS.txt"
echo P05_PUBLICATION_VERIFY_PASS
