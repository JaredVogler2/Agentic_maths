while kill -0 2510
3421 2>/dev/null; do sleep 5; done
./sa 8 801 1500000 1 0.05 1.0 0.2 runs/n8_fromG8 ../../reproduction/instances/latin_pow2_G8.txt > runs/n8_fromG8.log 2>&1
cd ../A4_cpsat && python3 cpsat_k2.py 6 49 2,2,2 600 1 n6k49_222.txt > n6k49_222.out 2>&1
