#!/bin/bash
# sequential, single core
for n in 2 3 4 5 6 7 8 9 10; do python3 search3.py $n 11 150 >> run_all.log 2>&1; done
for n in 6 7 8 9 10; do python3 search3.py $n 12 150 >> run_all.log 2>&1; done
echo DONE >> run_all.log
