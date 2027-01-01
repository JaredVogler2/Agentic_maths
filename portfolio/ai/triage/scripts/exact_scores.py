"""Source test of exact real-valued exponential-score equality on rational forecasts.

Uses checksummed archives from extract.py. No engine records are printed.
The controls are callable offline, without PyArrow or the original predictions.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from io import BytesIO
from math import lcm, prod
from pathlib import Path



def match_counts(p, actual, early, late):
    """Find all possible target values for each forecast under one exact score."""
    D = lcm(*(z.denominator for z in p))
    numerators = [int(z*D) for z in p]
    assert len(set(numerators)) == len(numerators)
    targets = Counter(actual)

    def exponent(a,y):
        e = a-D*y
        # Scale denominators (early, late) have product 130.
        # The exponential argument equals exponent(a,y)/(130*D).
        return early*e if e >= 0 else -late*e

    hist = Counter(exponent(a,y) for a,y in zip(numerators,actual))
    choices = [tuple(y for y in targets if exponent(a,y) in hist) for a in numerators]
    count = prod(map(len,choices))
    valid = 0
    for assigned in product(*choices):
        if Counter(assigned) != targets:
            continue
        if Counter(exponent(a,y) for a,y in zip(numerators,assigned)) == hist:
            valid += 1
    return count, valid


def recover_signed(first, second):
    """Recover integer errors from exponent histograms for both scale orders."""
    a, b = Counter(first), Counter(second)
    observed = Counter()
    while a or b:
        assert a and b
        top = max(max(a), max(b))
        if not top:
            assert a == b
            observed[0] += a[0]
            break
        assert top % 13 == 0
        v = top // 13
        positive, negative = a[top], b[top]
        observed[v] += positive
        observed[-v] += negative
        for table, large, small in ((a,positive,negative),(b,negative,positive)):
            assert table[10*v] >= small
            table[10*v] -= small
            del table[13*v]
            if not table[10*v]:
                del table[10*v]
    return +observed


def controls():
    """Independently compare the matching screen to exhaustive rational comparisons."""
    tested = 0
    ambiguous = 0
    samples = [([15,16,17,30,40], [15,16,17,30,40]),
               ([Fraction(7,4),Fraction(7,2),Fraction(9,2),11], [2,4,4,6]),
               ([10,12,13,20], [0,4,22,23])]
    for x,y in samples:
        p = list(map(Fraction,x))
        for a,b in [(13,10),(10,13)]:
            classes = Counter()
            def arguments(v):
                return tuple(sorted(max((t-u)/a,(u-t)/b) for u,t in zip(p,v)))
            targets = sorted(set(permutations(y)))
            classes.update(arguments(v) for v in targets)
            for v in targets:
                candidates, matches = match_counts(p,v,a,b)
                assert 1 <= matches == classes[arguments(v)] <= candidates
                ambiguous += int(matches > 1)
                tested += 1
    assert (tested,ambiguous) == (312,8)
    print('Exact-score pairing controls',tested,'including ambiguous cases',ambiguous)
    # Include opposite-sign scale collisions at exponent 130.
    recovered = 0
    for errors in combinations_with_replacement([-13,-10,-1,0,1,10,13],5):
        a = Counter(max(13*e,-10*e) for e in errors)
        b = Counter(max(10*e,-13*e) for e in errors)
        assert recover_signed(a,b) == Counter(errors)
        recovered += 1
    assert recovered == 462
    print('Signed histograms recovered from both exact score orders',recovered)


def run(nasa_path, archive_path):
    from extract import archive, NASA, ZENODO, MAIN, TUNED, BASE, NAMES, TICKS
    from pyarrow.parquet import read_table
    nasa = archive(NASA,nasa_path)
    source = archive(ZENODO,archive_path)
    results = Counter()
    misses = Counter()
    for i in range(1,5):
        name = f"FD00{i}"
        actual = [min(int(v),125) for v in nasa.read(f"RUL_{name}.txt").split()]
        for run,model in [(MAIN,m) for m in NAMES]+[(TUNED,"transformer")]:
            path = BASE+run+f"/prediction_cache/{model}_{name}.parquet"
            data = read_table(BytesIO(source.read(path)),use_threads=False).to_pylist()
            test = [r for r in data if r["split"]=="test"]
            assert [r["y_true"] for r in test] == actual
            raw = [r["y_pred"] for r in test]
            for rule in ("native","rounded"):
                p = ([Fraction(x) for x in raw] if rule=="native"
                     else [Fraction(round(x*TICKS),TICKS) for x in raw])
                n = len(actual)
                retained = sorted(zip(p,actual))[(n+4)//5:]
                if run == MAIN:
                    misses[rule] += sum(t <= 15 for _, t in retained)
                for early,late in [(13,10),(10,13)]:
                    q, valid = match_counts(p, actual, early, late)
                    assert valid == 1
                    results[rule,q] += 1
    assert sum(results.values()) == 96
    assert max(q for name,q in results if name=="native") == 4
    assert max(q for name,q in results if name=="rounded") == 256
    assert misses == {'native':52, 'rounded':52}
    print("Frequency by precision and number of initial candidates",dict(sorted(results.items())))
    print("PASS. Unique forecast-to-target value assignment in all 96 exact equality tests.")
    print("Base models give exactly 52 misses under exact real-valued score equality.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--nasa",type=Path)
    parser.add_argument("--archive",type=Path)
    args=parser.parse_args()
    controls()
    run(args.nasa,args.archive)
