#!/bin/sh
# core B: n=13 from Ong et al. 7123
cd "$(dirname "$0")"
for s in 1311 1312 1313; do
  timeout 320 ./rp anneal 13 $s 1500000 1 0.005 0.0002 runs/n13_ong_s$s ../../reproduction/instances/ong2025_n13.txt > runs/n13_ong_s$s.log 2>&1
done
