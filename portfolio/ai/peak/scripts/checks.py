"""Finite falsification attempts for the deterministic results."""
from fractions import Fraction
from itertools import combinations_with_replacement
from math import ceil, isqrt
from random import Random

from .independent import capacities, direct, pressure
from .finite import longest, clipped
from .model import Job, construct, growth, peak, repair, robust_optimum, triangular


def exhaustive():
    catalog = [(p,d,u) for p in (1,2,4) for d in (1,2) for u in range(d,4)]
    instances = comparisons = gap = 0
    for profile in combinations_with_replacement(catalog, 4):
        jobs = [Job(i,*t) for i,t in enumerate(profile)]
        for B in (1,2,3):
            for G in (1,2):
                benchmarks = capacities(profile,B,G)
                nom,tail,rob = direct(profile,B,G)
                assert (nom,tail,rob) == tuple(
                    peak(jobs,B,G,mode) for mode in ("nominal","tail","robust"))
                if growth(jobs,B) == 1:
                    assert nom == rob
                safe_cap = max(nom,tail)
                for finite, width, cap in ((longest(jobs,B,nom,G),len(jobs),nom),
                                           (clipped(jobs,B,safe_cap,G,G)[0],G,safe_cap)):
                    P = tuple(sorted((x.p,x.d,x.u) for x in finite))
                    assert direct(P,B,width)[2] <= cap
                instances += 1
                for C in sorted({1, nom-1, nom, rob-1}):
                    expect = [max(s for s, row in enumerate(benchmarks) if row[j] <= C)
                              for j in range(3)]
                    a = repair(jobs,B,C,G,"nominal")
                    b = repair(jobs,B,C,G,"tail")
                    r = robust_optimum(jobs,B,C,G)
                    assert [len(a),len(b),len(r)] == expect
                    for S,k in ((a,0),(b,1),(r,2)):
                        P = tuple(sorted((x.p,x.d,x.u) for x in S))
                        assert direct(P,B,G)[k] <= C
                    if C == nom and len(r) < len(b):
                        gap += 1
                    comparisons += 1
    assert instances == 18360 and gap > 0
    return (f"Small independent length and subset oracles: {instances} profiles with B,G, "
            f"{comparisons} capacity comparisons, {gap} nominal-cap cases where tail-only selection overestimates robust size.\n"
            f"Both finite repairs passed literal-length checks on all {instances} profiles.")


def stress():
    rng = Random(341819)
    checked = nonempty = positive = 0
    for rep in range(280):
        G = rng.choice([1,2,3,4,6])
        B = rng.choice([1,2,3,7,16,64,257])
        n = rng.choice([24,49,100,196,289])
        jobs = []
        for i in range(n):
            # Ties, near-empty contexts, conspicuously heavy inputs, and
            # mixed caps all challenge dominance and partial active blocks.
            p = rng.choice([1, max(1,B-1), rng.randint(1,3*B), rng.randint(1,48*B)])
            if i < G and rep % 4 == 0:
                p += rng.randint(10,70)*B
            d = rng.choice([1, 2, B, rng.randint(1,8*B), 19*B+1])
            u = d + rng.choice([0,1,rng.randint(0,32*B), n*B if rep % 8 == 0 else 0])
            jobs.append(Job(i,p,d,u))
        C = peak(jobs,B,G,"nominal")
        m = len(repair(jobs,B,C,G))
        for localized in (False,True):
            out = construct(jobs,B,C,G,localized)
            assert len(out) == len(set(out)) and set(out) <= set(jobs)
            assert pressure(out,B,G)[1] <= C
            checked += 1
            nonempty += bool(out)
            positive += bool(out and len(out) < m)
            if m >= 16*G and not localized:
                bins = (m-1).bit_length()
                bound = isqrt(2*G*m) + 6*G + 5 + 4*bins
                assert m-len(out) <= bound
    assert nonempty > 400 and positive > 300
    return f"Mixed-size constructions: {checked} checked, {nonempty} nonempty, {positive} trimmed."


def lower():
    total = counts = 0
    for B,first,final,T in [(1,2,3,2),(2,1,2,2),(16,1,2,2),(64,1,3,66),
                            (7,4,5,None),(9,2,17,None),(16,2,4096,None)]:
        for G in (1,2,5):
            for ratio in (16,31,100,257):
                jobs,C,h = triangular(ratio*G,G,B,first,final,T)
                n = len(jobs)
                assert peak(jobs,B,G,"nominal") == C
                assert peak(jobs,B,G,"tail") <= C
                # Verify every retained short-job count. With equal release
                # times the r lightest shorts minimize overrun load.
                terminal = sorted(ceil((j.p+j.u)/B) for j in jobs[:h])
                assert all(ceil((j.p+j.d)/B)==final for j in jobs[h:])
                for r in range(h+1):
                    used = sum(terminal[:r][-G:])
                    allowed_longs = (C-used)//final
                    assert r + allowed_longs <= n-h
                    counts += 1
                if h > 0 and n <= 100:
                    assert growth(jobs,B) == Fraction(final,first)
                for localized in (False,True):
                    out = construct(jobs,B,C,G,localized)
                    assert len(out) <= n-h and pressure(out,B,G)[1] <= C
                total += 1
    return f"Triangular cohorts: {total} page/ratio designs, {counts} retained-short counts."


def controls():
    # Tail repair can be necessary yet insufficient.
    mix = [Job(0,1,1,100), Job(1,15,1,2), Job(2,15,2,2), Job(3,15,2,2)]
    assert peak(mix,16,1,"nominal") == 4
    assert len(repair(mix,16,4,1)) == 3
    assert len(robust_optimum(mix,16,4,1)) == 2
    # Ignoring the joint tail can change the loss from sublinear to n-1.
    for G in (2,4):
        jobs = [Job(i,1,1,199) for i in range(100)]
        assert peak(jobs,1,G,"nominal") == 200
        assert peak(jobs,1,1,"tail") == 200
        assert len(repair(jobs,1,200,G)) == 1
    # Identical prompts can attain the one-for-one Gamma bound.
    for G in (1,2,4,8):
        jobs = [Job(i,15,1 if i<G else 2,2) for i in range(4*G)]
        C = 6*G
        assert peak(jobs,16,G,"nominal") == C
        assert peak(jobs,16,G,"tail") <= C
        # Every selected subset with more than 3G jobs violates at time 2.
        assert peak(jobs[:3*G+1],16,G) > C
        assert peak(jobs[:3*G],16,G) == C
    # A check at nominal endpoints alone misses this peak.
    one = [Job(0,15,1,2)]
    assert peak(one,16,1,"nominal") == 1 < peak(one,16,1) == 2
    return "Failure controls: joint-tail obstruction, equal prompts, omitted upper endpoint."


def run():
    return "\n".join([exhaustive(), stress(), lower(), controls()]) + "\n"
