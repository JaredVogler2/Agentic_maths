#!/usr/bin/env bash
# End-to-end tests of the P06 Rust verifier through its command line.
# Usage: verifiers/p06/run_tests.sh [--full]
# Builds the release binary, runs the in-process selftest, a count table (n <= 12), and
# file-level certificate mutation tests.  Temporary files go to a mktemp directory.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
FULL="${1:-}"
cd "$HERE"
cargo build --release -q || { echo "BUILD FAILED"; exit 1; }
B="$HERE/target/release/p06_verify"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
pass=0; fail=0
expect() { # expect CODE DESCRIPTION -- command...
  local want="$1" desc="$2"; shift 3
  "$@" > "$T/out.txt" 2>&1; local got=$?
  if [ "$got" = "$want" ]; then pass=$((pass+1)); echo "PASS  [$got] $desc";
  else fail=$((fail+1)); echo "FAIL  [$got, want $want] $desc"; tail -3 "$T/out.txt"; fi
}

expect 0 "selftest ${FULL}" -- "$B" selftest $FULL
expect 0 "count table n<=12 with enumeration n<=7 and constant term k<=4" -- "$B" count --nmax 12 --enum-nmax 7

# fixtures
"$B" gen bettinelli 6 > "$T/b6.jsonl"
"$B" gen bettinelli 6 --convention zeilberger > "$T/b6z.jsonl"
"$B" gen sorted 6 3 > "$T/s63.jsonl"
"$B" gen identity 6 > "$T/id6.jsonl"
cat "$T/b6.jsonl" "$T/s63.jsonl" "$T/id6.jsonl" > "$T/multi.jsonl"

expect 0 "Bettinelli (6,2) certificate" -- "$B" check "$T/b6.jsonl"
expect 0 "Bettinelli (6,2) certificate, --reference bettinelli" -- "$B" check "$T/b6.jsonl" --reference bettinelli
expect 0 "Bettinelli (6,2) certificate, zeilberger convention" -- "$B" check "$T/b6z.jsonl" --convention zeilberger --reference bettinelli
expect 0 "same map in both conventions: --compare" -- "$B" check "$T/b6z.jsonl" --convention zeilberger --compare "$T/b6.jsonl" --compare-convention bettinelli
expect 0 "sorted-order fixture (6,3)" -- "$B" check "$T/s63.jsonl"
expect 0 "identity (6,1)" -- "$B" check "$T/id6.jsonl"
expect 0 "multi-group file" -- "$B" check "$T/multi.jsonl"
expect 0 "stdin input" -- bash -c "cat '$T/b6.jsonl' | '$B' check -"
expect 0 "convert round trip" -- bash -c "'$B' convert --from bettinelli --to zeilberger '$T/b6.jsonl' | '$B' convert --from zeilberger --to bettinelli - | cmp - '$T/b6.jsonl'"
expect 0 "normalize digest = check digest" -- bash -c "d1=\$('$B' normalize '$T/b6.jsonl' | sha256sum | cut -c1-64); '$B' check '$T/b6.jsonl' | grep -q \"map digest.*\$d1\""

F="$HERE/fixtures"
expect 0 "fixture bettinelli_n3 (bettinelli convention) = Phi_3" -- "$B" check "$F/bettinelli_n3.bettinelli.jsonl" --reference bettinelli
expect 0 "fixture bettinelli_n3 (zeilberger convention) = Phi_3" -- "$B" check "$F/bettinelli_n3.zeilberger.jsonl" --convention zeilberger --reference bettinelli
expect 0 "the two n=3 fixtures are the same map" -- "$B" check "$F/bettinelli_n3.zeilberger.jsonl" --convention zeilberger --compare "$F/bettinelli_n3.bettinelli.jsonl" --compare-convention bettinelli
expect 0 "count table n<=18 reproduces expected_counts_n18.txt (matrix part)" -- bash -c "diff <('$B' count --nmax 18 --enum-nmax 0 --ct-kmax 0 | grep '^n=') <(grep '^n=' '$HERE/expected_counts_n18.txt')"

# the pipeline's own format (src/p06/gogmagog.py, "p06-gogmagog-bijection-v1": header line, then {"gog","magog"} lines)
"$B" gen sorted 5 3 > "$T/s53.jsonl"
"$B" gen sorted 5 3 --convention zeilberger | python3 -c '
import sys, json
L = [json.loads(l) for l in sys.stdin if l.strip()]
print(json.dumps({"format": "p06-gogmagog-bijection-v1", "n": 5, "k": 3, "count": len(L),
                  "direction": "gog->magog", "map": "sorted-order FIXTURE"}, sort_keys=True))
for d in L:
    print(json.dumps({"gog": d["gog"], "magog": d["magog"]}, separators=(",", ":")))' > "$T/py53.jsonl"
expect 0 "p06-gogmagog-bijection-v1 file (5,3) read directly with --convention zeilberger" -- "$B" check "$T/py53.jsonl" --convention zeilberger
expect 0 "p06-gogmagog-bijection-v1 file = keyed sorted fixture (--compare)" -- "$B" check "$T/py53.jsonl" --convention zeilberger --compare "$T/s53.jsonl" --compare-convention bettinelli
expect 2 "p06-gogmagog-bijection-v1 file without --convention zeilberger" -- "$B" check "$T/py53.jsonl"
expect 1 "p06-gogmagog-bijection-v1 file with its last pair removed (stale count)" -- bash -c "sed '\$d' '$T/py53.jsonl' | '$B' check - --convention zeilberger"

# mutations (python3 is used only to edit the fixture files)
mut() { python3 - "$@" <<'PY'
import sys, json, random
src, dst, kind = sys.argv[1], sys.argv[2], sys.argv[3]
L = [json.loads(l) for l in open(src) if l.strip()]
rnd = random.Random(20260926)
a, b = 3, len(L) - 5
if kind == "drop":        del L[a]
elif kind == "dup_line":  L.append(dict(L[a]))
elif kind == "dup_magog": L[a]["magog"] = L[b]["magog"]
elif kind == "dup_gog":   L[a]["gog"] = L[b]["gog"]
elif kind == "swap_imgs": L[a]["gog"], L[b]["gog"] = L[b]["gog"], L[a]["gog"]
elif kind == "perturb":   L[a]["magog"][-1][-1] += 1
elif kind == "perturb_g": L[a]["gog"][0][0] += 1
elif kind == "swap_row":  # first line (from a) whose first gog row is not constant
    i = next(i for i in range(a, len(L)) if L[i]["gog"][0][0] != L[i]["gog"][0][-1])
    r = L[i]["gog"][0]; r[0], r[-1] = r[-1], r[0]
elif kind == "swap_sides":L[a]["gog"], L[a]["magog"] = L[a]["magog"], L[a]["gog"]
elif kind == "n_plus":    L[a]["n"] += 1
elif kind == "short_row": L[a]["gog"][-1].pop()
elif kind == "zero":      L[a]["magog"][0][0] = 0
out = open(dst, "w")
for d in L: out.write(json.dumps(d, separators=(",", ":")) + "\n")
if kind == "float":       out.write('{"n":6,"k":2,"gog":[[1.0]],"magog":[[1]]}\n')
if kind == "dupkey":      out.write('{"n":6,"n":6,"k":2,"gog":[[1]],"magog":[[1]]}\n')
if kind == "garbage":     out.write('{"n":6,"k":2,"gog":\n')
PY
}
for spec in "drop 1" "dup_line 1" "dup_magog 1" "dup_gog 1" "perturb 1" "perturb_g 1" "swap_row 1" \
            "swap_sides 1" "n_plus 1" "short_row 1" "zero 1" "float 2" "dupkey 2" "garbage 2"; do
  set -- $spec
  mut "$T/b6.jsonl" "$T/m.jsonl" "$1"
  expect "$2" "mutation $1 of the (6,2) certificate" -- "$B" check "$T/m.jsonl"
done
mut "$T/b6.jsonl" "$T/m.jsonl" swap_imgs
expect 0 "mutation swap_imgs: still a bijection, so the plain check accepts" -- "$B" check "$T/m.jsonl"
expect 1 "mutation swap_imgs: rejected against the reference rule" -- "$B" check "$T/m.jsonl" --reference bettinelli
expect 1 "mutation swap_imgs: rejected by --compare with the original" -- "$B" check "$T/m.jsonl" --compare "$T/b6.jsonl"
expect 2 "wrong --convention for a keyed file" -- "$B" check "$T/b6.jsonl" --convention zeilberger
expect 0 "partial mode on a half certificate" -- bash -c "head -n 800 '$T/b6.jsonl' > '$T/h.jsonl'; '$B' check '$T/h.jsonl' --partial"
expect 1 "the same half certificate in bijection mode" -- "$B" check "$T/h.jsonl"
expect 2 "missing file" -- "$B" check "$T/does_not_exist.jsonl"
expect 2 "usage error" -- "$B" check

echo
echo "run_tests: $pass passed, $fail failed"
[ "$fail" = 0 ] && echo "RESULT: ALL PASSED" || echo "RESULT: FAILURES"
[ "$fail" = 0 ]
