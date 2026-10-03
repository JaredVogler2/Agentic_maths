#!/bin/sh
# Driver: builds inputs from the MPS manuscript's own printed examples and from the repo's
# certificate JSON files (data only), runs the independent C checker, tallies results.
cd "$(dirname "$0")"; gcc -O2 -w -o irdcs_check irdcs_check.c || exit 1
W=../../work/A4_extension
mk(){ n=$1; shift; set -- $*; k=$(($#/2)); echo "$n $k"; while [ $# -gt 0 ]; do echo "C $1 $2"; shift 2; done; }
P4="26 1 30 2 10 3 17 4 12 5 24 6 19 7 14 8 11 9 15 10 13 11 16 12 21 14 18 16 29 18 20 19"
A="24 1 2 2 4 3 36 5 12 9 16 13 20 17"
B="25 1 33 2 7 3 8 4 9 5 21 6 18 7 13 8 10 9 11 11 27 13 15 15 26 16"
# x3 combination of A and B (manuscript p.10): S(3m,3a+1), S(3n,3b+2), S(3,0) on [1,129]
c3(){ python3 -c "
SA,SB=$1,$2
A=[int(x) for x in '$A'.split()];B=[int(x) for x in '$B 19 18'.split()]
o=[]
for m,a in zip(A[::2],A[1::2]): o+=[3*m,3*a+SA]
for m,a in zip(B[::2],B[1::2]): o+=[3*m,3*a+SB]
print(' '.join(map(str,o+[3,0])))"; }
C3V=$(c3 1 2); C3F=$(c3 -2 -1)
pass=0; fail=0
t(){ want=$1; label=$2; shift 2; res=$("$@" | ./irdcs_check | tail -1); case $res in PASS*) got=PASS;; *) got=FAIL;; esac
  if [ $got = $want ]; then pass=$((pass+1)); s=ok; else fail=$((fail+1)); s=UNEXPECTED; fi; echo "[$s] expect $want: $label -> $res"; }
echo "== source examples, verbatim (manuscript typos expected to FAIL) =="
t FAIL "MPS p.4 length-47 example verbatim (16 classes)" mk 47 $P4
t FAIL "MPS p.10 second length-43 example verbatim (with 'S(2,1)')" mk 43 $B 2 1
echo "== source examples, positive controls =="
t PASS "MPS p.10 first length-43 IRDCS" mk 43 $A
t PASS "MPS p.4 example + S(31,15) (repair of the omitted class)" mk 47 $P4 31 15
t PASS "MPS p.10 second example with S(2,1) -> S(19,18)" mk 43 $B 19 18
t FAIL "MPS p.10 x3 combination as printed (3a+1,3b+2,S(3,0)) on [1,129] (offset typo)" mk 129 $C3V
t PASS "MPS p.10 x3 combination as printed, on the shifted interval: checked as residues 3a-2,3b-1,0 on [1,129]" mk 129 $C3F
echo "== boundary / negative controls =="
t FAIL "repeated modulus {S(2,1),S(2,2)} on [1,4]" mk 4 2 1 2 2
t FAIL "modulus 1 {S(1,1)} on [1,3]" mk 3 1 1
t FAIL "class with one point: {S(2,1),S(4,2),S(5,4)} on [1,4]" mk 4 2 1 4 2 5 4
t FAIL "overlap: p.10 A plus S(5,1)" mk 43 $A 5 1
t FAIL "shifted residue: p.10 A with S(24,1)->S(24,2)" mk 43 24 2 2 2 4 3 36 5 12 9 16 13 20 17
t FAIL "wrong length: p.10 A on [1,45]" mk 45 $A
t FAIL "wrong length: repaired p.4 example on [1,46]" mk 46 $P4 31 15
t FAIL "wrong length: repaired p.4 example on [1,48]" mk 48 $P4 31 15
echo "== repo certificates ([first, modulus] pairs; data only) =="
for f in $W/certificate_K61_t5.json $W/certificate_K65_t5.json; do
  conv(){ python3 -c "
import json,sys;d=json.load(open('$f'));c=d['classes'];print(d['n'],len(c))
for x in c: print('C',x[1],x[0])"; }
  t PASS "$(basename $f)" conv
  convbad(){ python3 -c "
import json,sys;d=json.load(open('$f'));c=d['classes'];c[0]=[c[0][0]+1,c[0][1]];print(d['n'],len(c))
for x in c: print('C',x[1],x[0])"; }
  t FAIL "$(basename $f) with class 0 residue shifted by +1" convbad
  convn(){ python3 -c "
import json,sys;d=json.load(open('$f'));c=d['classes'];print(d['n']+1,len(c))
for x in c: print('C',x[1],x[0])"; }
  t FAIL "$(basename $f) with n+1" convn
done
echo "certificate min moduli / sizes printed above"
echo "TOTAL expected-outcome checks: ok=$pass unexpected=$fail"
