#!/bin/bash
# HiGHS spot-check of 8 graphs on 6 vertices (indices in red-team enumeration order), one at a time.
for i in 0 155 20 50 80 110 130 145; do timeout 700 python3 highs_ti.py 6 $i $i | head -n 1; done
