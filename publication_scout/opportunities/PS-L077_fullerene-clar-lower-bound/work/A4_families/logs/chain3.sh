#!/bin/bash
cd /home/user/Agentic_maths/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/A4_families
while kill -0 11677 2>/dev/null; do sleep 10; done
python3 long_tubes.py 20 34/0/6/5 44/65/6/5 42/5/6/5 42/23/6/5 36/7/6/6 46/41/6/6 46/44/6/6 34/0/6/6 36/7/6/7 34/0/6/7 42/36/6/7 42/37/6/7 38/16/6/8 46/41/6/8 34/4/6/8 44/65/6/8 34/0/6/9 44/65/6/9 42/5/6/9 42/23/6/9 > logs/long_tubes2.log 2>&1
