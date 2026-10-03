#!/bin/bash
# sequential queue on one core after R1L1 finishes: BL2, then BL3 and BL4 (BL1 already running on the other core)
cd "$(dirname "$0")"
while pgrep -f "R1L1_cert_840s" >/dev/null; do sleep 5; done
timeout 700 python3 cut_lp.py ../../data/BL2.txt 600 BL2_cert_600s.json > BL2_run_600s.log 2>&1
while pgrep -f "BL1_cert_1080s" >/dev/null; do
  timeout 700 python3 cut_lp.py ../../data/BL3.txt 600 BL3_cert_600s.json > BL3_run_600s.log 2>&1; break; done
timeout 700 python3 cut_lp.py ../../data/BL4.txt 600 BL4_cert_600s.json > BL4_run_600s.log 2>&1 &
[ -f BL3_cert_600s.json ] || timeout 700 python3 cut_lp.py ../../data/BL3.txt 600 BL3_cert_600s.json > BL3_run_600s.log 2>&1
wait
echo QUEUE_DONE > queue_done.txt
