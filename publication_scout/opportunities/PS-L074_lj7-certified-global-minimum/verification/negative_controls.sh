#!/bin/bash
# Negative controls for check_cert.py and ljbb.c (PS-L074). Every control must be REJECTED.
# usage: negative_controls.sh <scratch dir>
set -u
H=$(cd "$(dirname "$0")/.." && pwd)
S=${1:-/tmp}
B=$S/ljbb_nc; gcc -O2 -o $B $H/work/A1_interval_bnb/ljbb.c -lm
C=$H/verification/check_cert.py
$B 5 3 -9.403852 -6 -3 100000000 $S/nc_base.bin >/dev/null
pass=0; fail=0
expect_fail() { # name, command...
  local name=$1; shift
  if "$@" >/dev/null 2>&1; then echo "CONTROL NOT REJECTED: $name"; fail=$((fail+1)); else echo "rejected (ok): $name"; pass=$((pass+1)); fi
}
# NC1: same certificate, target raised by 0.05 (leaves no longer clear the target)
expect_fail "NC1 target raised to -9.353852" python3 $C 5 3 -9.353852 -6 -3 $S/nc_base.bin
# NC2: target above the putative minimum energy -9.103852415708 (must be impossible to certify)
expect_fail "NC2 target -9.10385 above putative energy" python3 $C 5 3 -9.10385 -6 -3 $S/nc_base.bin
# NC3: truncated certificate (last byte removed)
head -c -1 $S/nc_base.bin > $S/nc_trunc.bin
expect_fail "NC3 truncated stream" python3 $C 5 3 -9.403852 -6 -3 $S/nc_trunc.bin
# NC4: first split byte replaced by a bound leaf (root box claimed pruned)
python3 - "$S" <<'E'
import sys
S=sys.argv[1]; d=bytearray(open(S+'/nc_base.bin','rb').read())
d0=bytearray([255]); open(S+'/nc_rootleaf.bin','wb').write(d0)
# NC5: a split deep in the tree turned into a bound leaf, keeping the rest (stream misaligned / leaf fails)
i=[k for k,c in enumerate(d) if c<9][len([k for k,c in enumerate(d) if c<9])//2]
e=bytearray(d); e[i]=255; open(S+'/nc_midleaf.bin','wb').write(e)
# NC6: 50 bound leaves relabelled as infeasible leaves
f=bytearray(d); idx=[k for k,c in enumerate(d) if c==255][::2000][:50]
for k in idx: f[k]=254
open(S+'/nc_relabel.bin','wb').write(f)
# NC7: 50 infeasible leaves relabelled as bound leaves
g=bytearray(d); idx=[k for k,c in enumerate(d) if c==254][::1000][:50]
for k in idx: g[k]=255
open(S+'/nc_relabel2.bin','wb').write(g)
# NC8: split dimension changed at 20 internal nodes (different boxes)
h=bytearray(d); idx=[k for k,c in enumerate(d) if c<9][::5000][:20]
for k in idx: h[k]=(h[k]+1)%9
open(S+'/nc_dim.bin','wb').write(h)
E
expect_fail "NC4 root box claimed pruned" python3 $C 5 3 -9.403852 -6 -3 $S/nc_rootleaf.bin
expect_fail "NC5 mid-tree split replaced by leaf" python3 $C 5 3 -9.403852 -6 -3 $S/nc_midleaf.bin
expect_fail "NC6 50 bound leaves relabelled infeasible" python3 $C 5 3 -9.403852 -6 -3 $S/nc_relabel.bin
expect_fail "NC7 50 infeasible leaves relabelled bound" python3 $C 5 3 -9.403852 -6 -3 $S/nc_relabel2.bin
expect_fail "NC8 split dimension changed at 20 nodes" python3 $C 5 3 -9.403852 -6 -3 $S/nc_dim.bin
# NC9: subset input L1 inflated to -5 (> true V*_4 = -6): the checker cannot detect a false input, so this control is
#      run on the SEARCH side: with T above the putative energy the search must leave unresolved boxes (exit code 4).
$B 5 3 -9.10385 -6 -3 50000000 - 0.001 >/dev/null; rc=$?
if [ $rc -eq 4 ] || [ $rc -eq 3 ]; then echo "rejected (ok): NC9 search with target above putative energy does not close (rc=$rc)"; pass=$((pass+1)); else echo "CONTROL NOT REJECTED: NC9 rc=$rc"; fail=$((fail+1)); fi
echo "negative controls: $pass rejected, $fail not rejected (of $((pass+fail)))"
[ $fail -eq 0 ]
