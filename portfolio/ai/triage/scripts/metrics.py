"""Integer loss calculations and rigorous intervals for both exponential conventions."""
from functools import lru_cache

TICKS = 10_000
SCALE = 10**22
TERMS = 96
SCORES = {"common": (13, 10), "printed": (10, 13)}


def ceil_div(a, b):
    return -((-a)//b)


@lru_cache(None)
def expm1_interval(numer, denom):
    """Outward integer rounding of SCALE*(exp(numer/denom)-1), via positive Taylor terms."""
    assert 0 <= numer <= 20*denom and denom > 0
    if not numer:
        return 0, 0
    lower = upper = SCALE
    sum_lo = sum_hi = 0
    for j in range(1, TERMS+1):
        lower = (lower*numer)//(j*denom)
        upper = ceil_div(upper*numer, j*denom)
        sum_lo += lower
        sum_hi += upper
    # All remaining ratios are <= numer/((TERMS+1)*denom).
    sum_hi += ceil_div(upper*numer, (TERMS+1)*denom-numer)
    return sum_lo, sum_hi


def evaluate(errors):
    """Errors in integer ticks. Neither exponentials nor squared errors use floats."""
    errors = list(errors)
    result = {"squared": sum(e*e for e in errors), "bias_sum": sum(errors)}
    for key, (early, late) in SCORES.items():
        intervals = [expm1_interval(abs(e), TICKS*(early if e < 0 else late)) for e in errors]
        result[key] = [sum(v[j] for v in intervals) for j in (0, 1)]
    return result


def within(x, budget, convention="common"):
    """Accept only strictly separated intervals for comparisons of exponential scores."""
    if x["squared"] > budget["squared"]:
        return False
    keys = list(SCORES) if convention == "both" else [convention]
    for key in keys:
        if x[key][0] > budget[key][1]:
            return False
        if x[key][1] >= budget[key][0]:
            raise ArithmeticError("Score intervals overlap. A stricter check is required.")
    return True
