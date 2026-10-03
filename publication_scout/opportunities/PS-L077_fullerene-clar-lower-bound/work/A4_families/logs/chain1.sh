#!/bin/bash
cd /home/user/Agentic_maths/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/A4_families
while kill -0 6941 2>/dev/null; do sleep 20; done
python3 tube_slopes.py 50 > logs/tubes.log 2>&1
python3 run_families.py 260 > logs/families.log 2>&1
