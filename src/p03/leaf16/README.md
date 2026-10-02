# P03 n = 19, leaf 16: exact three-level enumeration (2026-10-02)

Write-up: `research/P03_LEAF16_ALPHA3_2026-10-02.md`. Artifacts: `results/P03/leaf16/`.

Requirements:
* SMS v1.0.0 (`../sms_setup.sh`), with `PATH` including `build/src` and `PYTHONPATH` set to the SMS directory;
* `python-sat`, `networkx`, nauty (`nauty-geng`, `nauty-labelg`).

## Steps
1. **α(F) = 2 bases (1,522):**

       nauty-geng -t -D7 15 45:50 > tf.g6
       python3 bases_alpha2_filter.py tf.g6 bases_a2.txt

2. **12-vertex cores R (500,000), then the α(F) = 3 bases (42 classes):**

       python3 -m pysms.graph_builder -v 12 --alpha-upp 3 --omega-upp 7 -d 4 -E 39 --chi-low 7 --no-solve --cnf-file r12.enc
       smsg --vertices 12 --min-chromatic-number 7 --all-graphs --dimacs r12.enc > r12.out    # about 4 min
       # convert each R to the graph6 of its complement, then:
       python3 attach_R.py r12_complements.g6 F_alpha3.txt

3. **Attach T to every base:**

       python3 attach_T.py bases.txt

   Prints one line per base: index, e(F), status, #partitions into 8 independent sets, #J. Every #J is 0.
   `BUDGET=45 python3 attach_T.py ...` is the positive control: it relaxes the degree budget and finds 9-chromatic J.

4. **Independent check of step 2's enumeration** (C, no SMS):

       gcc -O2 -o rbar_filter rbar_filter.c
       for r in 0 1 2 3; do nauty-geng -k -D7 12 27:42 $r/4 | ./rbar_filter; done   # kept counts must sum to 500,000

Superseded attempts, kept for the record:
* `leaf16_packing_k.py`: an 18-vertex SMS formulation with a case split on disjoint triples; it did not finish.
* `../leaf11/leaf11_sms.py`: the leaf-11 SMS instance; it ran 5 h without finishing.
