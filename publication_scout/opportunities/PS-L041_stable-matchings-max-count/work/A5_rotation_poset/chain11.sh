#!/bin/sh
# core A: n=11 from Ong et al. 1690 (T0=0.005 relative, calibrated: reproduces 388 from Ong n=9)
cd "$(dirname "$0")"
for s in 1111 1112 1113 1114; do
  timeout 240 ./rp anneal 11 $s 2000000 1 0.005 0.0002 runs/n11_ong_s$s ../../reproduction/instances/ong2025_n11.txt > runs/n11_ong_s$s.log 2>&1
done
