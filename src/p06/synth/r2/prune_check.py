#!/usr/bin/env python3
"""R2 (resumed run): brute-force check of the v2 engine's pruning semantics: for a small alphabet, count programs
(depth <= D) whose final state map on Magog/Gog(4,3) is injective (and never leaves the value
window) -- this must equal v2's programs_tested; and count programs all of whose prefixes are
state-injective -- this must equal r2eng.c's programs_tested.
Usage: R2_SCRATCH=<dir with compiled r2eng, r2eng_v2> python3 prune_check.py DEPTH DIR words|kms [MAXCOST]
"""
import sys, itertools, subprocess, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsl, f1, search
D = int(sys.argv[1]); direction = int(sys.argv[2]); which = sys.argv[3]; C = int(sys.argv[4]) if len(sys.argv) > 4 else D
if which == 'words':
    ops = search.word_alphabet(direction)
else:
    ops = search.with_shifts(search.km_alphabet(direction, maxdev=0))
src = 'M' if direction == 0 else 'G'
objs = list(f1.gen_f1(4, 3, src))
def run_states(prog):
    out = []
    for X in objs:
        S, k = X, 0
        for o in prog:
            S, k = dsl.apply(o, S, 4, k)
            if S is None: return None
        out.append(S)
    return out
v2 = old = 0
for L in range(1, D + 1):
    for prog in itertools.product(ops, repeat=L):
        if sum(o['cost'] for o in prog) > C: continue
        st = run_states(list(prog))
        if st is None: continue
        if len(set(st)) == len(st):
            v2 += 1
            if all((lambda s: s is not None and len(set(s)) == len(s))(run_states(list(prog[:t]))) for t in range(1, L)):
                old += 1
alpha = "\n".join(dsl.op_line(o) for o in ops) + "\n"
res = {}
for eng in ('r2eng', 'r2eng_v2'):
    out = subprocess.run([os.path.join(os.environ.get('R2_SCRATCH', '/tmp'), eng), 'search', str(direction), str(D), str(C), '5', '5'], input=alpha, capture_output=True, text=True).stdout
    res[eng] = [json.loads(l) for l in out.splitlines() if 'summary' in l][0]['summary']['programs_tested']
print(which, 'dir', direction, 'D', D, 'C', C, '| brute force: final-injective', v2, 'all-prefix-injective', old, '| engines: r2eng', res['r2eng'], 'r2eng_v2', res['r2eng_v2'],
      'OK' if (v2 == res['r2eng_v2'] and old == res['r2eng']) else 'MISMATCH')
