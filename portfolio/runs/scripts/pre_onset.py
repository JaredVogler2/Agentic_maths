def audit_runs():
    # Independently enumerate pair comparisons for t preceding k-1, all residual splits over two periods.
    checks = 0
    for k in range(16, 41):
        a = [2**i for i in range(k)]
        for j in range(k, k * k + 1):
            a.append(sum(a[-k:]))
        for t in range(2, k - 1):
            m = t * k
            for d in range(1, k + 1):
                for s in range(d, 2 * k + 1 - d):
                    assert a[m + d] * a[m + s] > a[m] * a[m + s + d]
                    checks += 1
    return checks


if __name__ == "__main__":
    print("Pre-onset reliability comparisons", audit_runs())


def short_lengths(k):
    """Compare direct finite minima for both first-half conventions."""
    from math import comb

    values = [2**j for j in range(k)]
    for j in range(k, 500):
        values.append(sum(values[-k:]))

    # Independent segmentation by the starts of disjoint forbidden runs.
    def direct(n):
        return sum(
            (-1) ** j * (comb(n - j * k, j) * (1 << (n - j * (k + 1))))
            for j in range(n // (k + 1) + 1)
        ) - sum(
            (-1) ** j * comb(n - (j + 1) * k, j) * (1 << (n - k - j * (k + 1)))
            for j in range((n - k) // (k + 1) + 1)
        )

    assert all(x == direct(j) for j, x in enumerate(values))

    def first(center):
        tests = 0
        for n in range(4 * k + 1, len(values)):
            for t in range(2, n // (2 * k) + 1):
                m = t * k
                for i in range(m + 2, (n + center) // 2 + 1):
                    v = values[i - 1] * values[n - i] - values[m] * values[n - m - 1]
                    tests += 1
                    assert v != 0
                    if v < 0:
                        return (n, t, i, tests)
        raise AssertionError(k)

    return first(1), first(0)


if __name__ == "__main__":
    for k in range(3, 16):
        print("run", k, "center and floor (n,t,i,tests)", *short_lengths(k))
