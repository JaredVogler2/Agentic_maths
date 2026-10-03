#!/bin/sh
# Red-team F02 replication (2026-10-03). Run from the opportunity folder. Single core.
set -e
B=/tmp/claude-0/rtF02/rt_ff; mkdir -p /tmp/claude-0/rtF02
g++ -O2 -o $B red_team/F02_replicator/rt_ff.cpp
echo "== forward reachability (deficit-set encoding) =="; for a in "1 1" "1 2" "2 4" "2 5" "3 7" "3 8"; do $B fwd $a; done
echo "== backward fixpoint over the whole state space (no forward search) =="; for a in "1 1" "1 2" "2 3" "2 4" "2 5" "2 6" "3 6" "3 7" "3 8"; do $B bwd $a | tail -1; done
echo "== invariant certificates checked with this code's transition function =="; $B inv 2 5 verification/certs/invariant_w2k5.txt; $B inv 3 8 verification/certs/invariant_w3k8.txt
echo "== negative controls: wrong models must ACCEPT =="; $B fwd 3 8 weak | sed -n 2p; $B fwd 3 8 wplus | sed -n 2p; $B fwd 2 5 weak | sed -n 2p
echo "== negative controls: mutated certificates must FAIL =="; D=/tmp/claude-0/rtF02; f=verification/certs/invariant_w3k8.txt
sed '100d' $f > $D/m1.txt; $B inv 3 8 $D/m1.txt | tail -1 || true
sed '1s/^1 /0 /' $f > $D/m2.txt; $B inv 3 8 $D/m2.txt | tail -1 || true
echo "1 8:127" | cat $f - > $D/m4.txt; $B inv 3 8 $D/m4.txt | tail -1 || true
: > $D/m5.txt; $B inv 3 8 $D/m5.txt | tail -1 || true
$B inv 3 7 $f | tail -1 || true; $B inv 2 8 $f | tail -1 || true
echo "== semantic checks =="; cd red_team/F02_replicator; python3 ff_semantic.py 20261003; python3 brute_words.py
