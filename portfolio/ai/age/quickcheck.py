"""Short exact checks of width, priority, perfect links and single-attempt costs."""
from fractions import Fraction as F
from itertools import count
from scripts.model import Model, Cut, serve_cohorts, tail, pad
from scripts.window_controls import witness
from scripts.tail_capacity import serial_example


def width_growth():
    """The short width can increase across a whole two-slot block."""
    model = Model((F(1,2),F(1,2)), (F(1,4),F(15,16)), F(35,69), (1,F(9,10)))
    cut = Cut(model)
    assert cut.G == (2,1) and cut.H == (2,2) and cut.L == 2
    assert cut.mu == (F(1,3),F(4,23)) and not cut.ok
    hist = [[F(v,180) for v in (7,23,60)], [F(v,138) for v in (68,1)]]
    D = F(0)
    widths = []
    for i in range(3):
        tails = [pad(tail(r),cut.L) for r in hist]
        lo,hi = cut.envelope(tails,D)
        assert lo == 0
        widths.append(hi-lo)
        if i<2:
            a,hist = serve_cohorts(model,hist)
            assert a[0] == (F(1,2),F(83,240))[i]
            D += a[0]-cut.mu[0]
    assert widths == [F(8,45), F(13,60), F(43,240)]
    assert widths[-1]/widths[0] == F(129,128)
    return widths


def verify(copies):
    weights = (11,) * (2 * copies) + (5,) * (3 * copies)
    slots = 2 * copies

    def cycle_cost(policy):
        ages = [1] * len(weights)
        total = 0
        history = {}
        for t in count():
            # For a cyclic policy include its clock. For the Whittle rule only
            # the two age histograms matter, even when a cohort is split.
            if policy == "balanced":
                key = (tuple(ages), t % 6)
            else:
                key = (tuple(sorted(ages[:slots])), tuple(sorted(ages[slots:])))
            if key in history:
                s, offset = history[key]
                return F(total - offset, (t - s) * copies), t - s
            assert t < 40
            history[key] = (t, total)
            total += sum(a * w for a, w in zip(ages, weights))
            if policy == "balanced":
                served = {i for i in range(slots) if i % 2 == t % 2}
                served.update(i for i in range(slots, len(weights)) if i % 3 == t % 3)
            else:
                def index(i):
                    return weights[i] * ages[i] * (ages[i] + 1) // 2
                served = set(sorted(range(len(weights)), key=index, reverse=True)[:slots])
            assert len(served) == slots
            ages = [1 if i in served else a + 1 for i, a in enumerate(ages)]

    whittle, period = cycle_cost("whittle")
    balanced, _ = cycle_cost("balanced")
    # At price 20, a deterministic length-n cycle costs w*(n+1)/2 + 20/n
    # per slot. Its successive difference changes sign at w*n*(n+1)/2 >= 20.
    price = 20
    dual = -slots * price
    for w in weights:
        n = next(i for i in count(1) if w * i * (i + 1) >= 2 * price)
        dual += F(w * (n + 1), 2) + F(price, n)
    assert balanced == dual / copies == 63
    assert period == 2 and whittle == F(131, 2)
    assert whittle / balanced - 1 == F(5, 126)
    return whittle, balanced


def main():
    print("PASS  Two-slot width increase outside the short test", *map(str,width_growth()))
    a,b,gap = witness()
    print(f"PASS  Slow class at slots 251 and 252, attempts {a:.10f} and {b:.10f}")
    print(f"      Earlier failed mass exceeding available slow service {gap:.10f}")
    direct = serial_example(25)
    assert direct == F(3645262903987, 2329089562800)
    print("PASS  Two users, one attempt, exact optimal total cost in slot 25", direct)
    for copies in (1, 3, 10, 97):
        w, opt = verify(copies)
        print(f"PASS  N={5 * copies}  per five users, Whittle {w}, optimum {opt}, gap 5/126")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    main()
