#!/bin/sh
# Fetch the Otto et al. (2013) SALBP benchmark (not redistributed here: no explicit license on the source page).
# Source page: https://assembly-line-balancing.de/salbp/benchmark-data-sets-2013/ (accessed 2026-10-04)
set -e
cd "$(dirname "$0")"; mkdir -p data; cd data
curl -sSL -o SALBP_benchmark.zip https://assembly-line-balancing.de/wp-content/uploads/2017/01/SALBP_benchmark.zip
unzip -oq SALBP_benchmark.zip
for z in "small data set_n=20.zip" "large data set_n=100.zip" "very large data set_n=1000.zip"; do unzip -oq "$z" -d "${z%.zip}"; done
