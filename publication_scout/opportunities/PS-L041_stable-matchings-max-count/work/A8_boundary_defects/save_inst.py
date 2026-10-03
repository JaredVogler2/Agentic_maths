import sys
from sched import *
from realise_file import load
fn, out = sys.argv[1], sys.argv[2]
n, S = load(fn); MP, WP = realise(n, S)
smp.write_instance(out, MP, WP, f"PS-L041 A8 swap-schedule instance (canonical realisation of {fn}), abstract ideal count {ideals(n,S)}")
print(out, rp_count(MP, WP))
