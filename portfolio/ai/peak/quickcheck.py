"""One-token, 100-job witness. Only the Python standard library is required."""
from scripts.model import growth, peak, triangular
from scripts.allowance import exact, simultaneous
from scripts.finite import one_drop_example


def main():
    if not __debug__:
        raise SystemExit("Run without -O to keep the checks active.")
    jobs, capacity, h = triangular(100, 1, 16, 1, 2, horizon=2)
    long_count = len(jobs) - h
    assert (capacity, h, long_count) == (184, 8, 92)
    assert peak(jobs, 16, 1, "nominal") == 184
    assert peak(jobs, 16, 1, "tail") == 16
    assert peak(jobs, 16, 1) == 200
    assert growth(jobs, 16) == 2
    # Of r retained short jobs, the least costly choice keeps the r lightest.
    # At tick 2 every retained long job still needs two pages.
    best = 0
    for r in range(h + 1):
        for k in range(long_count + 1):
            shorts = sorted(jobs[:h], key=lambda a: a.p)[:r]
            longs = jobs[h:h+k]
            feasible = True
            for candidate in [None] + shorts:
                first = sum((a.p + 16)//16 for a in shorts + longs)
                second = 2 * k + ((candidate.p + 17)//16 if candidate else 0)
                if max(first, second) > capacity:
                    feasible = False
                    break
            if feasible:
                best = max(best, r + k)
    assert best == 92
    print("PASS: nominal 184 pages, robust 200, one extra token can cost 8 of 100 jobs.")
    # For 32 requests, one extra token and 16-token pages, p >= 480 is
    # sufficient for one deletion. Lower that floor to 479 to get this case.
    jobs, capacity, loss = one_drop_example(32, 16, 1, 479, 1)
    assert (capacity,loss) == (961,2)
    assert peak(jobs,16,1,"nominal") == capacity
    assert peak(jobs,16,1,"tail") <= capacity
    for omitted in jobs:
        assert peak([j for j in jobs if j!=omitted],16,1)>capacity
    assert peak(jobs[2:],16,1) <= capacity
    print("PASS: all 32 single deletions fail with minimum prompt 479. Two suffice.")

    # Hand-entered from the sharp two-deletion example.
    from itertools import combinations
    from scripts.model import Job
    rows = ([(495,1,2), (655,2,2), (239,33,34)] + [(223,50,50)]*27
            + [(223,49,50), (223,34,34)])
    jobs = [Job(i,*r) for i,r in enumerate(rows)]
    assert peak(jobs,16,1,"nominal") == 493
    assert peak(jobs,16,1,"tail") <= 493
    pairs = 0
    for u,v in combinations(range(32),2):
        assert peak([j for j in jobs if j.i not in (u,v)],16,1)>493
        pairs += 1
    assert pairs == 496
    assert peak([j for j in jobs if j.u==j.d],16,1)<=493
    print("PASS: all 496 pairs fail at a floor of 223. Three omissions suffice.")

    # A three-job family separates the best omission from both heuristics.
    for B in (1,2,16,64):
        for q in (2,3,5,13,1000000):
            group = [(B*(2*q+1),B), (B*2*q,B*(q+2)), (B,B*(q+3))]
            C = 4*q+5
            assert simultaneous(group,0,B)==C
            assert exact(group,C,B)==(0,[0,B*q,B])
            for i,h in enumerate([0,B*q,B]):
                kept = group[:i]+group[i+1:]
                assert simultaneous(kept,h,B)<=C<simultaneous(kept,h+1,B)
    print("PASS: three-job family separates prompt and duration rules for four page sizes.")


if __name__ == "__main__":
    main()
