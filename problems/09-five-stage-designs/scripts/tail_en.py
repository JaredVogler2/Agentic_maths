"""Exclude every longer horizon by dropping the type-I penalty and
giving a free rejection at the truncation point. Exact integer arithmetic.
"""
from fractions import Fraction


def lower_bound(p, horizon, penalty=180):
    scale = 20**horizon

    def mass(i, j, rate):
        return rate**j * (20-rate)**(i-j) * 20**(horizon-i)

    null = [[mass(i, j, p) for j in range(i+1)] for i in range(horizon)]
    stop = [[penalty*mass(i, j, p+3) for j in range(i+1)] for i in range(horizon)]

    # After the last interim look, a survivor pays to reach the horizon
    # and rejects unconditionally with no additional penalty.
    costs = [[min(stop[i][j], (horizon-i)*null[i][j]) for j in range(i+1)]
             for i in range(horizon)]
    # The next look may depend on the current binary history.
    for remaining in (2, 3, 4):
        new = [row[:] for row in stop]
        for next_time in range(2, horizon-remaining+2):
            future = costs[next_time][:]
            for i in range(next_time-1, 0, -1):
                for j in range(i+1):
                    future[j] += future[j+1]
                    v = future[j] + (next_time-i)*null[i][j]
                    new[i][j] = min(new[i][j], v)
        costs = new

    # The first time is fixed. Sum over ordered histories by Pascal recursion.
    candidates = []
    for first in range(1, horizon-3):
        values = costs[first]
        for _ in range(first):
            values = [a+b for a,b in zip(values, values[1:])]
        candidates.append(first*scale + values[0])
    return Fraction(min(candidates), scale) - Fraction(penalty, 10)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    for p, cap, threshold in [(8, 116, 46189000), (10, 114, 44784300)]:
        lb = lower_bound(p, cap)
        print(f"20*p0={p}  N>={cap}  EN0 >= {lb}  floor(EN0 bound * 10^6) = {int(lb*10**6)}")
        assert lb > Fraction(threshold, 10**6)
