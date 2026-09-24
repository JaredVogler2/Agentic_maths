#!/bin/bash
# sequential, single-threaded, niced; each run capped at 170 s
cd "$(dirname "$0")"
P="timeout 170 nice -n 19 python3 endtoend_t15.py"
# c = 1 bases (a = b = 0 forced by e(H) = 69): hand proof uses neither K9 nor fact (a)
for spec in "1 0 5" "1 0 6" "1 6 11" "2 5 12" "2 0 5" "2 0 7" "2 7 11" "3 5 12" "3 0 5" "3 0 8" "3 8 11"; do
  set -- $spec; $P --base dg7e --m $1 --e $2 $3 --noK9 --nofacta
done
$P --base blowup --sizes 1 2 4 4 2 --noK9 --nofacta
# c = 0, all cases a + b <= 1 at once (K9 and fact (a) on)
for m in 1 3; do $P --base dg7 --m $m; done
