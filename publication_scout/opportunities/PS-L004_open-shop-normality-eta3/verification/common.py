"""Shared definition-level helpers for O3||Cmax normality (no solver code here)."""
def lmax(inst): return max(sum(j[i] for j in inst) for i in range(3))
def dmax(inst): return max(sum(j) for j in inst)
def omax(inst): return max(max(j) for j in inst)
def target(inst): return max(lmax(inst), dmax(inst))
def parse(s):
    return [tuple(int(x) for x in job.split(",")) for job in s.strip().split(";")]
def fmt(inst): return ";".join(",".join(str(x) for x in j) for j in inst)
def check_schedule(inst, starts, T):
    """starts: dict (machine i, job j) -> start time (number). Definition-level feasibility check:
    every positive op is scheduled once inside [0,T]; no overlap on a machine; no overlap within a job."""
    ops = []
    for j, job in enumerate(inst):
        for i, p in enumerate(job):
            if p == 0: continue
            if (i, j) not in starts: return False
            s = starts[(i, j)]
            if s < 0 or s + p > T: return False
            ops.append((i, j, s, s + p))
    for a in range(len(ops)):
        for b in range(a + 1, len(ops)):
            ia, ja, sa, ea = ops[a]; ib, jb, sb, eb = ops[b]
            if (ia == ib or ja == jb) and sa < eb and sb < ea: return False
    return True
