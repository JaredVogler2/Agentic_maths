#!/usr/bin/env python3
"""Negative controls for check_schedule.py: every mutated schedule must be REJECTED.
Takes the valid schedule files given on the command line and, for each, builds mutations:
 M1 move one non-dummy activity with a predecessor to start 1 unit before its earliest precedence-feasible time;
 M2 claim makespan one less than true;
 M3 start every activity at 0 (violates precedence or resources);
 M4 negative start.
Prints how many mutations were tested and how many were (correctly) rejected."""
import json, sys, copy
sys.path.insert(0, __import__('os').path.dirname(__file__))
from check_schedule import check, read_rcp
tested = rejected = 0
for f in sys.argv[1:]:
    d = json.load(open(f)); n, K, cap, dur, dem, succ = read_rcp(d['instance'])
    ok, msg, ms = check(d['instance'], d['starts']); assert ok, (f, msg)
    preds = {j: [i for i in range(n) if (j + 1) in succ[i]] for j in range(n)}
    cands = [j for j in range(n) if preds[j] and dur[j] > 0 and any(dur[i] > 0 for i in preds[j])]
    j = cands[len(cands) // 2]
    m1 = list(d['starts']); m1[j] = max(d['starts'][i] + dur[i] for i in preds[j]) - 1
    muts = [('M1', m1, None), ('M2', d['starts'], ms - 1), ('M3', [0] * n, None), ('M4', [-1] + list(d['starts'][1:]), None)]
    for name, st, claim in muts:
        tested += 1
        try:
            ok2, msg2, ms2 = check(d['instance'], st)
            if ok2 and claim is not None and claim != ms2: ok2 = False
        except AssertionError:
            ok2 = False
        rejected += (not ok2)
        if ok2: print('NOT REJECTED', f, name)
print('NEGATIVE CONTROLS: %d mutations tested, %d rejected' % (tested, rejected))
sys.exit(0 if tested and tested == rejected else 1)
