#!/usr/bin/env bash
# A3: stream-level checks of regenerated_H.jsonl (one certificate per line) with all four checkers.
# Usage: check_jsonl.sh JSONL WORKDIR
set -u
J=$1
W=$2
A3=/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3
CLONE=$A3/clone
C=$A3/bin/p05_verify_c
RS=$CLONE/verifiers/p05_verify_rs/target/release/p05_verify_rs
PYV=$CLONE/verifiers/p05_verify.py
mkdir -p "$W"
fail=0
run() { echo "+ $*"; "$@"; local rc=$?; echo "  -> exit $rc"; [ $rc -eq 0 ] || fail=1; }

# whole file: every (H) entry exactly once, each accepted (fresh checker, family predicate, normalisation)
run python3 $A3/fresh_check.py --h-jsonl "$J"
# whole file: Rust, family field enforced per line
run $RS --jsonl --quiet --min-hits 2 --min-modulus 2 --family-check --require-normalized --methods-required 3 "$J"
# per family streams (C and Python verifiers take one --min-modulus per stream)
for F in P N3 M3; do
  grep -F "\"family\": \"$F\"" "$J" > "$W/regen_$F.jsonl"
  echo "family $F: $(wc -l < "$W/regen_$F.jsonl") lines"
done
for F in P N3 M3; do
  case $F in N3) M=2 ;; *) M=3 ;; esac
  run $C --stream --quiet --min-hits 2 --min-modulus $M "$W/regen_$F.jsonl"
  run python3 $PYV --stream --quiet --min-hits 2 --min-modulus $M "$W/regen_$F.jsonl"
  run $RS --jsonl --quiet --min-hits 2 --min-modulus $M --family-check --expect-family $F --require-normalized --methods-required 3 "$W/regen_$F.jsonl"
done
# index check: per-family n sequences are exactly the (H) ranges, in order
run python3 -c "
import json, sys
exp = {'P': list(range(17, 109)), 'N3': list(range(41, 82)), 'M3': list(range(109, 327))}
ok = True
for F, ns in exp.items():
    got = [json.loads(l)['n'] for l in open('$W/regen_%s.jsonl' % F)]
    print(F, 'n sequence ok' if got == ns else 'n sequence MISMATCH', len(got))
    ok &= got == ns
sys.exit(0 if ok else 1)"
echo "CHECK_JSONL overall: $([ $fail -eq 0 ] && echo PASS || echo FAIL)"
exit $fail
