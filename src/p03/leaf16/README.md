# P03 n = 19, leaf 16: base enumeration and triple attachment (2026-10-02)

See `research/P03_LEAF16_ALPHA3_2026-10-02.md`. Requires SMS v1.0.0 (`../sms_setup.sh`) with `PYTHONPATH` set to the SMS directory, and `python-sat`.

1. Bases (15 vertices, 8-chromatic candidates):

       python3 -m pysms.graph_builder -v 15 --alpha-upp 3 --omega-upp 7 -d 7 -e 55 -E 60 --chi-low 8 \
           --no-subsuming-neighborhoods --no-solve --cnf-file f15.enc
       smsg --vertices 15 --min-chromatic-number 8 --all-graphs --print-stats --dimacs f15.enc > f15.out
       # parallel variant: --assignment-cutoff 55 to write cubes, then --cubes FILE --cube2solve a b

2. Attachment: `python3 attach_T.py f15.out` (one line per base: index, e(F), status, #8-partitions, #J found).
   `BUDGET=45 python3 attach_T.py ...` is the positive control: it relaxes the degree budget and finds 9-chromatic J.

`leaf16_packing_k.py` is an earlier, slower 18-vertex formulation (case split on the maximum number k of disjoint
independent triples); kept for the record, it did not finish.
