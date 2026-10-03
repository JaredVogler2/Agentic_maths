Reproduce (from this folder): gcc -O2 -o gscan gscan.c ; python3 crosscheck.py ; python3 variants.py ;
python3 symbolic_gap.py ; python3 region_proof.py ; python3 largeN.py ; python3 largeN_crosscheck.py ;
./run_small_N.sh (about 40 CPU-minutes with 2 processes) ; python3 hyp_check.py out/N7_full_M100.txt out/N7_full_M200.txt.gz out/N7_rand_M10000.txt out/N8_full_M100.txt.gz
Grid-mode outputs (out/N*_full_*.txt) list only violating instances followed by a '# grid summary' line.
