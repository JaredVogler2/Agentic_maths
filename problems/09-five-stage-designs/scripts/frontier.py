"""Exact audit of deterministic futility-only tests, Python 3.10+.
No external inputs required. To add one test, append e.g.
  0.30 6/27 10/37 15/50 19/59 25/69
to the command line. All decisions use integers or fractions.
"""
from fractions import Fraction as F
from math import comb
import sys

if not __debug__:
    raise ValueError('assertions must be enabled')

# p0 is measured in twentieths. Within each row the null success probability
# is p/20, the alternative is (p+3)/20. Cutoffs mean stop at or below.
ROWS = [
    (6, "minimax", "9/34 14/48 17/54 20/61 25/69", "6/27 10/37 15/50 19/59 25/69"),
    (10, "minimax", "17/37 18/40 27/54 36/67 41/72", "10/26 17/38 26/52 33/63 41/72"),
    (8, "EN0", "6/19 14/36 20/48 29/67 41/91", "6/20 11/30 18/44 27/62 39/86"),
    (10, "EN0", "9/21 16/33 25/48 37/68 49/89", "8/19 16/33 27/52 37/68 48/87")
]


def backward(p, cut, n):
    """Return rejection probability and expected sample size.
    At time t, each entry is scaled by 20**(n-t).
    """
    den = 1
    reject = [int(i > cut[n]) for i in range(n+1)]
    remain = [0]*(n+1)
    for t in range(n-1, -1, -1):
        den *= 20
        for i in range(t+1):
            if i <= cut.get(t, -1):
                reject[i] = remain[i] = 0
            else:
                reject[i] = p*reject[i+1] + (20-p)*reject[i]
                remain[i] = den + p*remain[i+1] + (20-p)*remain[i]
    return F(reject[0], den), F(remain[0], den)


def evaluate(name, p, code):
    stages = [tuple(map(int, t.split('/'))) for t in code.split()]
    assert len(stages) == 5
    r0 = n0 = 0
    for r, n in stages:
        assert n > n0 and 0 <= r-r0 <= n-n0
        r0, n0 = r, n
    cuts = {n:r for r, n in stages}
    alpha, en0 = backward(p, cuts, n0)
    power, en1 = backward(p+3, cuts, n0)
    print(f"{name} p0={p/20:.2f} {code}")
    print(f"  alpha {float(alpha):.12f} power {float(power):.12f} EN0 {float(en0):.12f} EN1 {float(en1):.12f}")
    assert alpha <= F(1,10) and power >= F(9,10)
    return alpha, power, en0


def survives(p,n,terminal,cuts):
    """Minimize null rejection for a fixed last cutoff in a relaxation.
    A cutoff c is moved to the earliest time it could pass the tests.
    Prune duplicate c. Additional distinct cutoffs can only reduce rejection.
    """
    times = [next(j for j in range(1,n) if cuts[j]>=c)
             for c in range(min(terminal-1,max(cuts[j] for j in range(1,n)))+1)]
    assert len(times)>=4
    # Null probability weights of ending above terminal given current
    # success count i at time t, scaled by 20**(n-t).
    tail = [[0]*(terminal+2) for _ in range(n+1)]
    tail[n][-1] = 1
    for t in range(n-1,-1,-1):
        tail[t][-1] = 20*tail[t+1][-1]
        for i in range(terminal+1):
            tail[t][i] = (20-p)*tail[t+1][i]+p*tail[t+1][i+1]
    den = 20**n
    best, arg, checked = den, None, 0
    fewer = den
    promising = []

    def visit(t, history, alpha, alive):
        nonlocal best,arg,checked,fewer
        first = history[-1]+1 if history else 0
        for c in range(first,len(times)):
            while t < times[c]:
                t += 1
                for i in range(min(terminal,t),first,-1):
                    alive[i] = p*alive[i-1]+(20-p)*alive[i]
                alive[first] *= 20-p
            # Remove paths newly stopped here that would have passed
            # the terminal cutoff. Already stopped paths have zero weight.
            a = alpha-sum(alive[i]*tail[t][i] for i in range(first,c+1))
            if len(history)==3:
                checked+=1
                if terminal==40 and 10*a<=den:
                    promising.append(history+(c,))
                if a<best:
                    best,arg = a,history+(c,)
            else:
                fewer=min(fewer,a)
                visit(t,history+(c,),a,[0]*(c+1)+alive[c+1:])
    visit(0,(),tail[0][0],[1]+[0]*terminal)
    assert checked==comb(len(times),4)
    trail = {times[c]:c for c in arg}
    trail[n]=terminal
    assert backward(p,trail,n)[0]==F(best,den)
    print(f"  final cutoff {terminal}, {checked} relaxed tuples, minimum null {best/den:.12f}, minimizer {arg}")
    if terminal==40:
        assert p==10 and n==72 and 10*fewer>den
        print(f"  up to three distinct interim cutoffs give null at least {fewer/den:.12f}")
        peak=F(0)
        for c in promising:
            def probability(ts,rate):
                # Later entries overwrite earlier ones at a shared time,
                # so a collision keeps the larger cutoff.
                return backward(rate,dict(zip(ts+[n],c+(terminal,))),n)[0]
            early=[times[h] for h in c]
            latest=early.copy()
            for j in range(4):
                trial=early.copy()
                for t in range(early[j]+1,n):
                    trial[j]=t
                    if probability(trial,p)>F(1,10):
                        break
                    latest[j]=t
            peak=max(peak,probability(latest,p+3))
        print(f"  {len(promising)} tuples reach the size constraint. Relaxed power at most {float(peak):.12f}")
        assert peak<F(9,10)
        return False
    return 10*best<=den


def frontier(p,n,check_minimum=False):
    """For each j, find the largest possible futility cutoff.
    Fix a cutoff at j. Among the allowed paths, fractional rejection
    maximizes power by spending null probability from high total counts
    downwards. Monotonicity in cutoff permits stopping at first failure.
    """
    D = 20**n
    w0 = [p**k*(20-p)**(n-k) for k in range(n+1)]
    w1 = [(p+3)**k*(17-p)**(n-k) for k in range(n+1)]

    def max_power(paths):
        room, gain = D//10, 0
        for k in range(n,-1,-1):
            cost = w0[k]*paths[k]
            if room < cost:
                return F(gain*w0[k] + room*w1[k], w0[k]*D)
            room -= cost
            gain += paths[k]*w1[k]
        return F(gain,D)

    all_paths = [comb(n,k) for k in range(n+1)]
    peak = max_power(all_paths)
    print(f"p0={p/20:.2f} N={n} unrestricted randomized maximum power {float(peak):.12f}")
    if peak < F(9,10):
        print("  Excluded even with arbitrary randomization.")
        return True

    cuts = {}
    for j in range(1,n+1):
        avail = all_paths.copy()
        suffix = [comb(n-j,k) for k in range(n-j+1)]
        for r in range(j+1):
            left = comb(j,r)
            for k, right in enumerate(suffix):
                avail[k+r] -= left*right
            if max_power(avail) < F(9,10):
                cuts[j] = r-1
                break
        assert j in cuts
    alpha_min, en_min = backward(p,cuts,n)
    print("  maximum admissible individual cutoffs", *cuts.values())
    print(f"  simultaneous null rejection {float(alpha_min):.12f} = {alpha_min}")
    print(f"  lower bound on EN0 for this fixed horizon {float(en_min):.12f}")
    if alpha_min > F(1,10):
        print("  Excluded by null rejection, including all shorter tests by padding.")
        return True
    if not check_minimum: return False
    rs = [i for i in range(cuts[n]+1) if backward(p,{t:min(i,r) for t,r in cuts.items()},n)[0] <= F(1,10)]
    print("  terminal cutoffs surviving necessary tests",rs)
    remaining = [i for i in rs if survives(p,n,i,cuts)]
    print("  terminal cutoffs surviving four-look relaxation",remaining)
    assert remaining==[25 if p==6 else 41]
    print("  Any feasible design at this horizon must use that terminal cutoff.")
    return False


def main():
    for p,objective,prior,new in ROWS:
        print(objective)
        before = evaluate('Table S2', p,prior)
        after = evaluate('Witness', p,new)
        print(f"  EN0 decrease {float(before[2]-after[2]):.12f}")
        assert before[2] > after[2]
        if objective == 'minimax':
            n = int(new.split('/')[-1])
            assert n == int(prior.split('/')[-1])
            assert frontier(p,n-1)
            assert not frontier(p,n,True)
            print(f"  PASS. Minimum terminal size {n}.")
    if len(sys.argv)>1:
        p = 20*F(sys.argv[1])
        assert len(sys.argv)==7 and p.denominator == 1 and 0<p<17
        ans = evaluate('Extra',int(p),' '.join(sys.argv[2:]))
        for key,val in zip(('alpha','power','EN0'),ans):
            print(f"  {key} = {val}")
    print('PASS. All listed designs meet the numerical constraints.')


if __name__ == "__main__":
    main()
