import sys
from sched import from_instance
n, S, I = from_instance(sys.argv[1])
with open(sys.argv[2], "w") as f:
    f.write(f"{n} {len(S)}\n" + "".join(f"{a} {b}\n" for a, b in S) + f"# ideals {I}\n")
