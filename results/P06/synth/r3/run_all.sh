#!/bin/bash
# Reproduce the R3 logs (about 15-20 CPU-minutes in total at nice 5). Run from src/p06/synth/r3.
OUT=../../../../results/P06/synth/r3
set -x
python3 common.py 6                 > $OUT/log_common.txt 2>&1
python3 wframe.py 8 3               > $OUT/log_wframe.txt 2>&1
python3 kappa.py                    > $OUT/log_kappa.txt 2>&1
python3 d1d2.py 8                   > $OUT/log_d1d2.txt 2>&1
python3 s2fibre.py 8                > $OUT/log_s2fibre.txt 2>&1
python3 delta.py 9 2                > $OUT/log_delta_k2.txt 2>&1
python3 delta.py 7 3                > $OUT/log_delta_k3.txt 2>&1
python3 offset.py 7                 > $OUT/log_offset.txt 2>&1
python3 wbubble.py 8 2              > $OUT/log_wbubble_k2.txt 2>&1
python3 wbubble.py 7 3              > $OUT/log_wbubble_k3.txt 2>&1
python3 deutsch.py 8                > $OUT/log_deutsch_product.txt 2>&1
python3 statlib.py 4 7              > $OUT/log_statlib_greedy.txt 2>&1
python3 wjoint.py 2 4 7             > $OUT/log_wjoint_k2.txt 2>&1
python3 wjoint.py 3 4 7             > $OUT/log_wjoint_k3.txt 2>&1
python3 compose.py 4 7 8            > $OUT/log_compose.txt 2>&1
python3 jointkappa.py 7             > $OUT/log_jointkappa.txt 2>&1
python3 slackcodes.py 7             > $OUT/log_slackcodes.txt 2>&1
python3 s2gog.py 4 5 6              > $OUT/log_s2gog.txt 2>&1
for n in 4 5 6 7; do python3 mincost.py $n | head -4; done > $OUT/log_mincost5.txt 2>&1
for n in 4 5 6 7; do python3 mincost_beta.py $n; done > $OUT/log_mincost_beta.txt 2>&1
python3 recfit.py                   > $OUT/log_recfit.txt 2>&1
python3 s2gog_h.py 4 5 6            > $OUT/log_s2gog_h.txt 2>&1
python3 channel.py                  > $OUT/log_channel.txt 2>&1
