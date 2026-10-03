#!/bin/bash
for n in 3 4 5 6 7 8 9 10; do python3 search3.py $n 21 100 balanced >> run_bal.log 2>&1; done
echo DONE >> run_bal.log
