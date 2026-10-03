#!/bin/bash
# Negative controls for check_witness_stream.py: corrupted witness files must be rejected.
cd "$(dirname "$0")"
D=$(mktemp -d)
../work/buckygen/buckygen-1.1/buckygen -d 60d 2>/dev/null | ../work/A2_cengine/clarbound 5 4 -w $D/w.bin > /dev/null 2>&1
python3 check_witness_stream.py 60 $D/w.bin claims_violators.json && echo "valid witness accepted (expected)"
pass=0
python3 - "$D" <<'P'
import sys; D=sys.argv[1]; W=bytearray(open(D+'/w.bin','rb').read())
k=W[0]
used=set(W[1:1+6*k]); x=next(i for i in range(60) if i not in used)
a=W[:]; a[1+6*k+x] = (a[1+6*k+x]+1) % 60; open(D+'/m1.bin','wb').write(a)  # corrupt the partner of a matched vertex
b=W[:]; b[1]=b[7] if k>1 else (b[1]+1)%60; open(D+'/m2.bin','wb').write(b)      # corrupt a hexagon vertex
c=W[:]; c[0]=k-1; open(D+'/m3.bin','wb').write(c)                                # wrong hexagon count (misaligned stream)
P
for m in m1 m2 m3; do
  if python3 check_witness_stream.py 60 $D/$m.bin claims_violators.json > /dev/null 2>&1; then echo "CONTROL FAILED: $m accepted"; else echo "corrupted witness $m rejected (expected)"; pass=$((pass+1)); fi
done
echo "WITNESS-CHECKER NEGATIVE CONTROLS: $pass/3 rejected"
rm -rf $D
