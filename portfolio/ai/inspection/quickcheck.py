"""Rational lower certificate for the fair branching example."""
from fractions import Fraction as F


def example(d):
    assert isinstance(d,int) and d >= 1
    r = (4*d - 1).bit_length()
    N = 2**(d+r)
    tests = 5*N - 2**(d+1) - 2
    mean, factorial = F(1), F(0)
    # Each reached parent has two independent branches. One test per
    # top branch, then two tests in series per bottom branch.
    edges = 0
    adaptive = F(0)
    for j in range(d+r):
        width = 1 if j<d else 2
        p = F(1,2**width)
        edges += width*2**(j+1)
        adaptive += (2 if width==1 else 3)*mean
        mean, factorial = 2*p*mean, 4*p*p*factorial+2*p*p*mean
    adaptive += mean  # one final test per reached terminal parent
    assert edges+N == tests
    assert adaptive == 2*d + 6-5*mean
    assert factorial == d*mean**2/2 + mean*(1-mean)/2
    single_lower = mean - factorial
    assert single_lower >= 3*mean/8 > F(3,64*d)
    fixed_lower = single_lower*(N+1)/2
    return {"top":d, "bottom":r, "groups":N, "tests":tests,
            "one_lower":str(single_lower), "fixed_lower":str(fixed_lower),
            "adaptive_upper":str(adaptive), "ratio_lower":str(fixed_lower/adaptive)}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    x = example(16)
    assert F(x["ratio_lower"]) > 330
    print(f"PASS  n={x['tests']}, fixed cost >= {x['fixed_lower']}, "
          f"adaptive cost <= {x['adaptive_upper']}, ratio > 330")
