"""Constructive finite-cohort certificates for urgent service omissions."""
from fractions import Fraction as F
from bisect import bisect_right
from functools import lru_cache

from metrics import TICKS, SCORES, SCALE, ceil_div, expm1_interval, evaluate, within


def expand(hist):
    assert all(isinstance(x, int) and 0 <= x <= 125 and c > 0 for x, c in hist)
    y = [v for v, count in hist for _ in range(count)]
    assert y == sorted(y)
    return y


def limits(n, r, k):
    assert 0 <= k <= n and 0 <= r <= n
    return max(r-k, 0), min(r, n-k)


def canonical(y, r, k, misses):
    lo, hi = limits(len(y), r, k)
    assert lo <= misses <= hi and y == sorted(y)
    q = r-misses
    j = k-q
    left = y[:q] + y[r:r+j]
    right = y[q:r] + y[r+j:]
    return left, right


def projection(left, right, c, delta):
    return [min(F(0), c-v) for v in left] + [max(F(0), c+delta-v) for v in right]


def best_squared(left, right, delta):
    """Exact zero-derivative cut, obtained by sweeping changes in active residuals."""
    assert left and right and delta >= 0
    breaks = sorted([(F(v), -1) for v in left] + [(F(v)-delta, 1) for v in right])
    slope, intercept = len(left), -sum(left)
    for point, shift in breaks:
        if slope == 0 and intercept == 0:
            return point
        if slope and -F(intercept)/slope <= point:
            return -F(intercept)/slope
        slope += shift
        intercept -= shift*point
    assert slope == len(right)
    return -F(intercept)/slope


def synthetic(y, horizon, k, misses, margin):
    r = bisect_right(y, horizon)
    left, right = canonical(y, r, k, misses)
    cut = best_squared(left, right, margin)
    errors = projection(left, right, cut, margin)
    assert sum(errors) == 0
    scores = {}
    for key, (early, late) in SCORES.items():
        scaled = [abs(e)/(early if e < 0 else late) for e in errors]
        v = [expm1_interval(e.numerator, e.denominator) for e in scaled]
        scores[key] = tuple(F(sum(z[j] for z in v), len(y)*SCALE) for j in range(2))
    x = [z+e for z, e in zip(left+right, errors)]
    assert min(x) >= 0 and max(x) <= 125 and max(x[:k])+margin <= min(x[k:])
    return cut, sum(e*e for e in errors)/len(y), scores


def partition(y, profile, horizon, k, stratified):
    """Return fixed rank positions and the only bin that straddles the service cutoff."""
    groups = [expand(t) for t in profile["quartile_truth_counts"]] if stratified else [y]
    assert sorted(v for g in groups for v in g) == y and 0 < k < len(y)
    left, right, middle = [], [], []
    for g in groups:
        if len(left)+len(g) <= k and not middle:
            left += g
        elif not middle:
            middle = g
        else:
            right += g
    r = bisect_right(middle, horizon)
    before = k-len(left)
    outside = sum(v <= horizon for v in right)
    lo, hi = limits(len(middle), r, before)

    def proposal(misses):
        x, z = canonical(middle, r, before, misses-outside)
        return left + x + z + right

    return lo+outside, hi+outside, proposal


def audit(y, profile, h, k, stratified=False):
    lo, hi, proposal = partition(y, profile, h, k, stratified)
    assert profile["forecast_ticks"][k-1] < profile["forecast_ticks"][k]
    budget = profile["score_budget"]

    @lru_cache(None)
    def at(m):
        y0 = proposal(m)
        result = evaluate(x-TICKS*t for x, t in zip(profile["forecast_ticks"], y0))
        assert result["bias_sum"] == budget["bias_sum"]
        return result

    result = {"lo": lo, "hi": hi}
    for convention in ("common", "printed", "both"):
        a, b = lo, hi+1
        assert within(at(a), budget, convention)
        while a+1 < b:
            mid = (a+b)//2
            if within(at(mid), budget, convention):
                a = mid
            else:
                b = mid
        if a < hi:
            assert not within(at(a+1), budget, convention)
        result[convention] = a
    assert result["both"] == min(result["common"], result["printed"])
    return result


def observed_misses(y, profile, h, decile):
    assert 1 <= decile <= 3
    col = [15, 30, 60].index(h)
    counts = [v[col] for v in profile["service_counts"]]
    assert sum(counts) == bisect_right(y, h)
    return sum(counts[decile:])


def actual_comparison(y, profile, h, decile):
    k = ceil_div(len(y)*decile, 10)
    actual = observed_misses(y, profile, h, decile)
    full = audit(y, profile, h, k)
    bins = audit(y, profile, h, k, True)
    assert actual <= bins["both"] <= full["both"]
    assert full["lo"] <= bins["lo"] <= actual <= bins["hi"] <= full["hi"]
    return {"observed": actual, "unrestricted": full, "quartiles": bins}
