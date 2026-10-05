#!/usr/bin/env bash
# PS-L012 A1: rebuild solver, regenerate the certified trees, re-run the independent checker.
set -euo pipefail
cd "$(dirname "$0")"
g++ -O2 -o game game.cpp
./game 2 4 3 3 2 0 t_m2.json
./game 3 6 7 5 3 1 t_m3.json
./game 4 12 9 17 10 1 t_m4_17_10.json
./game 5 12 11 17 10 1 t_m5_17_10.json
python3 check_tree.py t_m2.json t_m3.json t_m4_17_10.json t_m5_17_10.json
