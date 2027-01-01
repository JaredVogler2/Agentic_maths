"""Retest small witnesses against the study's pre-existing optimization code."""
from collections import Counter
import json

from .model import Job, peak, robust_optimum
from .multi import floor_tokens, hard


def run():
    stats = Counter()
    for k, start, end in ((2, 8, 14), (3,18,20)):
        for m in range(start, end+1):
            for B in (1, 3, 16):
                for delta in sorted({1, 2, B+1, 2*B+2}):
                    for G in (k-1, k, k+1):
                        args = m, B, delta, G, k
                        p0 = floor_tokens(*args)-1
                        if p0<1:
                            continue
                        C, groups, case = hard(*args, p0)
                        jobs = []
                        for n, triple, _ in groups:
                            for _ in range(n):
                                jobs.append(Job(len(jobs), *triple))
                        assert [job.i for job in jobs] == list(range(m))
                        assert peak(jobs,B,G,"tail") <= C
                        assert peak(jobs,B,G,"nominal") <= C
                        optimum = robust_optimum(jobs,B,C,G)
                        assert len(optimum) == m-k-1 and peak(optimum,B,G) <= C
                        stats[case] += 1
    return dict(sorted(stats.items()))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
