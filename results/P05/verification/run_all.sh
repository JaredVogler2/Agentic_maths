#!/usr/bin/env bash
# P05 mass verification driver.  Usage (from anywhere):
#   bash results/P05/verification/run_all.sh WORKDIR
# WORKDIR holds the compiled C verifier and the large generated streams (about 260 MB);
# nothing large is written into the repository.  Single-threaded throughout.
# Exit status: 0 iff every check below passed.
set -u
WORK=${1:?usage: run_all.sh WORKDIR}
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
V="$REPO/results/P05/verification"
mkdir -p "$WORK"
cd "$REPO" || exit 2
TIMEFORMAT='  [wall %Rs]'
FAIL=0
note() { echo "$*"; }
chk() { if [ "$1" != 0 ]; then echo "  ** FAILED ($2)"; FAIL=1; else echo "  ok ($2)"; fi; }

note "== environment"
note "  date_utc=$(date -u +%FT%TZ) commit=$(git rev-parse HEAD) branch=$(git branch --show-current)"
note "  dirty: $(git status --short | tr '\n' ';')"
note "  $(python3 --version) | $(gcc --version | head -1) | ortools $(python3 -c 'import ortools; print(ortools.__version__)')"
for f in verifiers/p05_verify.c verifiers/p05_verify.py src/p05/construct.py src/p05/families.py \
         results/P05/verification/verify_bases.py results/P05/verification/index_check.py \
         results/P05/verification/negative_controls.py; do
  note "  sha256 $(sha256sum "$f")"
done

note "== build C verifier"
time gcc -O2 -Wall -Wextra -Werror -o "$WORK/p05_verify" verifiers/p05_verify.c
chk $? "gcc -O2 -Wall -Wextra -Werror"

note "== 1. base certificates: manifest + both verifiers + family predicate"
sha256sum -c --quiet "$V/base_manifest.sha256"; chk $? "sha256sum -c base_manifest.sha256"
time python3 "$V/verify_bases.py" "$WORK/p05_verify" "$V/base_results.json"
chk $? "verify_bases.py"

note "== 2a. build P covers for every n in [17, 100000]"
time python3 -m src.p05.construct --range 17 100000 > "$WORK/sweep_17_100000.jsonl"
chk $? "construct --range 17 100000"
note "  lines=$(wc -l < "$WORK/sweep_17_100000.jsonl") sha256=$(sha256sum < "$WORK/sweep_17_100000.jsonl" | cut -d' ' -f1)"
time python3 "$V/index_check.py" "$WORK/sweep_17_100000.jsonl" 17 100000
chk $? "index_check 17..100000 (one certificate per n, in order, no error lines)"
note "== 2b. C verifier, stream mode, --min-modulus 3 --min-hits 2"
time "$WORK/p05_verify" --stream --quiet --min-modulus 3 --min-hits 2 "$WORK/sweep_17_100000.jsonl"
chk $? "C --stream 17..100000"

note "== 2c. Python verifier, definition mode (not --fast), n in [17, 1500]"
time python3 -m src.p05.construct --range 17 1500 > "$WORK/sweep_17_1500.jsonl"
chk $? "construct --range 17 1500"
head -n 1484 "$WORK/sweep_17_100000.jsonl" | cmp -s - "$WORK/sweep_17_1500.jsonl"
chk $? "17..1500 stream identical to the first 1484 lines of the 17..100000 stream"
python3 "$V/index_check.py" "$WORK/sweep_17_1500.jsonl" 17 1500 > /dev/null
chk $? "index_check 17..1500"
time python3 verifiers/p05_verify.py --stream --quiet --min-modulus 3 --min-hits 2 "$WORK/sweep_17_1500.jsonl"
chk $? "Python definition --stream 17..1500"

note "== 3. single large instances (C verifier; Python --fast as an extra)"
for n in 1000000 10000000 50000000; do
  time python3 -m src.p05.construct --n $n > "$WORK/big_n$n.json"
  chk $? "construct --n $n (includes its own fast_check)"
  note "  sha256 $(sha256sum < "$WORK/big_n$n.json" | cut -d' ' -f1)  classes=$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); m=[c[1] for c in d['classes']]; print(len(m), 'min_mod', min(m), 'all_div3', all(x%3==0 for x in m))" "$WORK/big_n$n.json")"
  time "$WORK/p05_verify" --min-modulus 3 --min-hits 2 "$WORK/big_n$n.json"
  chk $? "C n=$n"
  time python3 verifiers/p05_verify.py --fast --min-modulus 3 --min-hits 2 "$WORK/big_n$n.json"
  chk $? "Python --fast n=$n (extra)"
done

note "== negative controls (every line must be REJECTED; a dropped line must fail index_check)"
python3 "$V/negative_controls.py" "$WORK/sweep_17_100000.jsonl" "$WORK/negctl.jsonl"
chk $? "negative_controls.py (brute force confirms the small mutants are invalid)"
for cmd in "$WORK/p05_verify" "python3 verifiers/p05_verify.py" "python3 verifiers/p05_verify.py --fast"; do
  out=$($cmd --stream --min-modulus 3 --min-hits 2 "$WORK/negctl.jsonl"); rc=$?
  echo "$out" | cut -c1-110
  echo "$out" | grep -q '^SUMMARY certificates=6 accept=0 reject=6 ' && [ $rc = 1 ]
  chk $? "$cmd rejects all 6 mutants (exit $rc)"
done
sed '100d' "$WORK/sweep_17_1500.jsonl" > "$WORK/idx_neg.jsonl"
python3 "$V/index_check.py" "$WORK/idx_neg.jsonl" 17 1500 > /dev/null
[ $? = 1 ]; chk $? "index_check detects a missing n (line 100 removed)"

note "== extras"
time python3 verifiers/p05_verify.py --stream --quiet --fast --min-modulus 3 --min-hits 2 "$WORK/sweep_17_100000.jsonl"
chk $? "extra: Python --fast --stream 17..100000"
head -n 4984 "$WORK/sweep_17_100000.jsonl" > "$WORK/sweep_17_5000.jsonl"
time python3 verifiers/p05_verify.py --stream --quiet --min-modulus 3 --min-hits 2 "$WORK/sweep_17_5000.jsonl"
chk $? "extra: Python definition --stream 17..5000"

note "== RESULT: $([ $FAIL = 0 ] && echo ALL CHECKS PASSED || echo SOME CHECK FAILED)"
exit $FAIL
