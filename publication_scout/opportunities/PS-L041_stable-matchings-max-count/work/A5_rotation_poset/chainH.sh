#!/bin/sh
# core B (after the helix construction): anneal from the helix instances (are they local maxima?)
cd "$(dirname "$0")"
timeout 240 ./rp anneal 13 1321 1000000 1 0.002 0.0002 runs/n13_helix_s1321 ../A7_helix_family/helix_n13.txt > runs/n13_helix_s1321.log 2>&1
timeout 150 ./rp anneal 11 1121 1500000 1 0.002 0.0002 runs/n11_helix_s1121 ../A7_helix_family/helix_n11.txt > runs/n11_helix_s1121.log 2>&1
timeout 150 ./rp anneal 9 921 1500000 1 0.003 0.0002 runs/n9_helix_s921 ../A7_helix_family/helix_n9.txt > runs/n9_helix_s921.log 2>&1
