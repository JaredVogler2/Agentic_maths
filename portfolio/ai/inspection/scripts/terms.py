"""Finite controls for the positive term-budget theorem, Python standard library only.

Examples test the identities in the proof, not the asymptotic ratio directly.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, log, prod
import json


def masks(x):
    """All subsets of an integer bit mask."""
    y = x
    while True:
        yield y
        if not y:
            break
        y = (y - 1) & x


def bits(x):
    while x:
        bit = x & -x
        yield bit
        x -= bit


def threshold_terms(controls, blocks, threshold):
    return [control | sum(group) for control, block in zip(controls, blocks)
            for group in combinations(bits(block), threshold)]


def lower_controls():
    """Direct truth, eligibility counts, and every fixed data subset on small panels."""
    stats = Counter()
    for m, observations, width, design, threshold in (
        (4, 6, 2, (3, 5, 10), 2),
        (4, 6, 3, (3, 5, 6, 9, 10, 12), 1),
        (4, 6, 4, (3, 5, 6, 9, 12), 2),
        (5, 8, 2, (3, 6, 12, 24), 2),
        (6, 6, 3, (3, 6, 12, 24, 48, 33), 2),
    ):
        # Masks are control bits in the low positions, data shifted up by m.
        disjoint = len(design) * width == observations
        stride = width if disjoint else 1
        blocks = [sum(1 << (m + ((j * stride + k) % observations)) for k in range(width))
                  for j in range(len(design))]
        terms = threshold_terms(design, blocks, threshold)
        assert len(terms) == len(set(terms)) == len(design) * comb(width, threshold)
        v = m + observations
        universe = (1 << v) - 1
        data = (1 << v) - (1 << m)
        table = [any(x & t == t for t in terms) for x in range(1 << v)]
        for bit in bits(universe):
            assert any(table[x] != table[x ^ bit] for x in range(1 << v))
        stats["models"] += 1
        stats["expanded_terms"] += len(terms)
        for x in range(1 << m):
            active = [b for c, b in zip(design, blocks) if c & x == c]
            for y in masks(data):
                truth = any((y & b).bit_count() >= threshold for b in active)
                assert truth == table[x | y]
                stats["full_inputs"] += 1
                for observed in masks(data):
                    # Verify both unresolved-input mechanisms against actual completions.
                    supports_pass = any(((y | (data ^ observed)) & b).bit_count() >= threshold
                                        for b in active)
                    certified = any(((observed & y) & b).bit_count() >= threshold for b in active)
                    lo, hi = table[x | (y & observed)], table[x | y | (data ^ observed)]
                    assert (certified, supports_pass) == (lo, hi)
                    if disjoint and not truth:
                        compatible = any((observed & b) == (y & observed & b) for b in active)
                        assert compatible == hi
                        stats["compatible_false"] += int(compatible)
                    if truth and not any((observed & b).bit_count() >= threshold for b in active):
                        assert not lo
                        stats["uncovered_true"] += 1
                    stats["prefix_triples"] += 1
        for s in range(m + 1):
            # All designated controls have width two. Heavy/covered blocks form a
            # subfamily fixed by the sheet before observing the passing controls.
            for observed in masks(data):
                sub = [c for c, b in zip(design, blocks) if (observed & b).bit_count() >= threshold]
                active_total = sum(c & x == c for x in range(1 << m) if x.bit_count() == s for c in sub)
                assert active_total * comb(m, 2) == comb(m, s) * len(sub) * comb(s, 2)
                stats["conditional_means"] += 1
    return dict(stats)


def antichains(n=4):
    """Every nonconstant monotone DNF without redundant terms on four bits."""
    def recur(lo, terms):
        if terms:
            yield terms
        for x in range(lo, 1 << n):
            if all(t & x != t for t in terms):
                yield from recur(x + 1, terms + [x])
    return list(recur(1, []))


def transcript(terms, x, n):
    """A deterministic, outcome-dependent, nonrepeating strategy that always certifies."""
    known = ones = 0
    path = []
    while True:
        live = [t for t in terms if not t & (known ^ ones)]
        if not live or any(t & ones == t for t in live):
            return tuple(path)
        choices = list(bits(((1 << n) - 1) ^ known))
        query = max(choices, key=lambda b: (sum(bool(t & b) for t in live), b))
        path.append((query, int(bool(x & query))))
        known |= query
        ones |= x & query


def event_histories():
    """Check conditional down-bias and transcript bounds by exact enumeration.

    The tilt varies across bits. Data are always fair. The likelihood tests use
    real logarithms only after exact integer history probabilities are available.
    """
    n = 4
    full = (1 << n) - 1
    designs = antichains(n)
    assert len(designs) == 166
    stats = Counter(models=len(designs))
    for terms in designs:
        paths = [transcript(terms, x, n) for x in range(1 << n)]
        truth = [any(t & x == t for t in terms) for x in range(1 << n)]
        for control in (1, 3, 5, 11):
            data = full ^ control
            for tilt in (2, 3, 4):
                # Common denominator 6 per bit.
                p = {v: tilt if v & control else 3 for v in bits(full)}
                masses = [prod(p[v] if x & v else 6-p[v] for v in bits(full))
                          for x in range(1 << n)]
                assert sum(masses) == 6**n
                # Test the conditional law of the shifted input after one adaptive
                # query. The already-read bit stays frozen in the experiment.
                for a, b in (paths[0][0], paths[-1][0]):
                    free = full ^ a
                    shifted = free & control
                    total_shifted = total_base = kl_target = 0
                    ph, qh = Counter(), Counter()
                    for x in masks(free):
                        z = x | (a if b else 0)
                        path = paths[z][1:]
                        assert paths[z][0] == (a, b)
                        weight = prod(p[v] if x & v else 6-p[v] for v in bits(free))
                        total_base += truth[z]
                        total_shifted += weight * truth[z]
                        kl_target += sum(bool(v & shifted) for v, out in path)
                        ph[path] += 1
                        qh[path] += weight
                    assert (total_shifted - 27*total_base) * (tilt-3) >= 0
                    # KL(fair transcript || tilted) via whole paths and queried counts.
                    kl = sum(v * log(27 * v / qh[t]) for t, v in ph.items())
                    assert abs(kl - kl_target * log(9/(tilt*(6-tilt))) / 2) < 1e-10
                    stats["tilted_prefixes"] += 1
                for true_case in (False, True):
                    required = [t if true_case else t & control for t in terms]
                    count = [sum(x & t == t for t in required) for x in range(1 << n)]
                    for k in (1, 2):
                        events = []
                        for i, forced in enumerate(required):
                            event = [x for x in range(1 << n) if x & forced == forced and count[x] <= k]
                            events.append(set(event))
                            if not event:
                                continue
                            hist = defaultdict(lambda: [0, 0])
                            for x in event:
                                for j, (v, out) in enumerate(paths[x]):
                                    hist[(paths[x][:j], v)][out] += masses[x]
                            for (_, v), (zero, one) in hist.items():
                                if not v & forced:
                                    assert 6*one <= p[v]*(zero+one)
                                    stats["downward_histories"] += 1
                            residual = terms[i] & data
                            hits = [x for x in event if any(v & residual for v, _ in paths[x])]
                            if not hits:
                                continue
                            # Divergence from conditioning on the event and the hit.
                            pf = sum(masses[x] for x in hits)
                            pe = sum(masses[x] for x in event)
                            phit = sum(masses[x] for x in range(1 << n)
                                       if any(v & residual for v, _ in paths[x]))
                            drift = sum(masses[x] * sum(vv-p[v]/6 for v, vv in paths[x]) for x in hits)/pf
                            left = log(6**n / phit)
                            right = 4 * forced.bit_count() - 2 * drift + 4 * (n * log(pe/pf)/2)**.5
                            assert left <= right + 1e-10
                            stats["likelihood_bounds"] += 1
                        assert all(sum(x in event for event in events) <= k for x in range(1 << n))
                        for x in range(1 << n):
                            if truth[x] != true_case or count[x] > k:
                                continue
                            # On true inputs some tested witness is successful. On
                            # false ones each live term needs a tested data zero.
                            tested = sum(v for v, out in paths[x])
                            if true_case:
                                assert any((x & tested & t) == t for t in terms)
                            else:
                                assert all(t & (tested & ~x & data) for i, t in enumerate(terms)
                                           if x in events[i])
                            stats["certificate_checks"] += 1
    return dict(stats)

def scale_checks():
    """Check exponent slack symbolically without representing n = 2**L."""
    counts = Counter()
    for ell in (48, 52, 60, 80, 100, 128, 180, 256):
        L, root = 1 << ell, 1 << (ell // 2)
        for u in (0, ell, 16 * ell, root//2, root):
            z = u + ell
            h, b, r = L//128, L//32, 20*z
            assert b + r <= L//16 and b-h >= L//64
            for j in range(1, 2*ell + 1):
                den = (j+1)*z
                T = (L * root + den - 1)//den
                eps = Fraction(4096*den, L)
                log_K = 64*den
                assert eps < Fraction(1, 6)
                assert T <= 1 << (2*ell)
                assert 9*z - r <= -10*ell
                # Use 1+2eps >= 2**eps and 1-2eps <= 2**(-2eps).
                assert 9*z - eps*(b-h) <= -10*ell
                assert log_K - 2*eps*(b-h) <= -10*ell
                assert log_K + 1 - Fraction(L*L, 8192*T) <= -10*ell
                assert log_K - j*r - 9*z >= 16*ell
                assert h + L//2 + 7*z + 7*ell < L - 2*ell
                counts["upper_scales"] += 1
    for ell in (8, 12, 16, 20):
        # Large-parameter inequalities for the lower construction only.
        q, d = 1 << ell, (1 << (ell//2))//4
        assert Fraction(6, 7) ** (q//2) * (1 << (2*d)) < 1
        assert 8**(q//2) > (1 << (q+2*d))
        assert (1 << (q-1)) * Fraction(3, 8)**(q//2) > ell*(1 << (d//4+ell//4))
        counts["mask_size_checks"] += 1
    for q in (64, 128, 256, 512, 1024, 2048):
        # Exact central control quantities with integer-rounded toy parameters.
        n = 1 << q
        for B, target in ((n//(q.bit_length()-1), 2), (n*16, 2)):
            def mean(s, k):
                return Fraction(B * comb(s, k), comb(4*q, k))
            lo, hi = q//2, q
            assert mean(2*q, lo) >= target > mean(2*q, hi)
            while lo + 1 < hi:
                mid = (lo+hi) // 2
                if mean(2*q, mid) >= target:
                    lo = mid
                else:
                    hi = mid
            assert target <= mean(2*q, lo) <= 3*target
            for h in range(9):
                assert target <= mean(2*q+h, lo) <= 3*target*(1 << h)
                counts["central_means"] += 1
    return dict(counts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    print(json.dumps({"lower": lower_controls(), "upper": event_histories(),
                      "scales": scale_checks()}, indent=2, sort_keys=True))
