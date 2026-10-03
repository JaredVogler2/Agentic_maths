#!/bin/bash
# lane runner: each arg is "N K num den sample"
cd /home/user/Agentic_maths/publication_scout/opportunities/PS-L004_open-shop-normality-eta3/work/A1_exhaustive
for spec in "$@"; do set -- $spec
  NPROC=1 timeout 5400 python3 /home/user/Agentic_maths/publication_scout/opportunities/PS-L004_open-shop-normality-eta3/work/A1_exhaustive/run_class.py $1 $2 $3 $4 60 1 $5 > /home/user/Agentic_maths/publication_scout/opportunities/PS-L004_open-shop-normality-eta3/work/A1_exhaustive/results/log_$1_$2_$3-$4.txt 2>&1
done
