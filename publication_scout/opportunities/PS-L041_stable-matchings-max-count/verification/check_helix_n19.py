#!/usr/bin/env python3
"""PS-L041 F06, order 19: count the helix instance with verification/smp.py count_lattice (Gale-Shapley + rotation
elimination; every reached matching re-checked against the definition inside count_lattice). Claimed 666498 =
#ideals of H(162; 9, 10); A357271 a(19) = 637336 (Thurber 2002 composition bound). The search code (rp.c) also gives
666498 (two algorithms: poset ideals, matching DFS)."""
import os, sys, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import smp
p = os.path.join(ROOT, "findings", "F06_helix-family-odd-orders", "instance_helix_n19.txt")
MP, WP = smp.read_instance(p)
t = time.time()
c = smp.count_lattice(MP, WP)
print(f"n=19 sha256={hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]} lattice={c} claim=666498 "
      f"A357271_a19=637336 ({time.time()-t:.0f}s); checked 1 instance, {c} stable matchings each re-tested by is_stable")
assert c == 666498
print("PASS")
