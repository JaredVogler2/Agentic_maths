"""Exact checks of the leading phase factors in N8 through N11."""
from fractions import Fraction as F
import json


def leading(a, r, start, steps):
    """Limiting E_{start+steps}/E_{start} for this phase, any signed steps."""
    k = ((start+steps)*a.numerator)//a.denominator - (start*a.numerator)//a.denominator
    return ((1-r)/(1-a))**(steps-k)*(r/a)**k


def max_factor(a,r,n):
    return max(leading(a,r,p,n) for p in range(a.denominator))


def run():
    checks = 0
    examples = []
    for alpha, bound in [(F(1,2),F(1,4)),(F(2,5),F(1,4)),(F(7,11),F(1,3))]:
        q = alpha.denominator
        rho0 = bound*(1-alpha)/alpha/(1-bound)
        tau0 = (1-bound)/(1-alpha)
        R = max_factor(alpha,bound,q)
        assert R<1
        K = 2*q / (rho0*(1-R))
        for periods in (40,60):
            T = q*periods
            eps = K*R**periods
            assert 0<eps<1
            w = {0:1-eps}
            w.update({i:eps/q for i in range(T-q,T)})
            assert sum(w.values())==1
            assert sum(j*v for j,v in w.items())==eps*(T-F(q+1,2))
            # e^(qH0)=1/R. Lower-bound the contribution in (N11)
            # using the smallest positive delay in the rule.
            assert eps/R**(periods-1) >= w[0]*rho0*(tau0-1)
            for r in (bound/3,bound/2,bound*F(9,10),bound):
                ratios=[]
                max_q = max_factor(alpha,r,q)
                max_T = max_factor(alpha,r,T)
                assert max_q<=R and max_T<=R**periods/rho0
                for n in range(q):
                    cost = sum(w[j]*leading(alpha,r,n,-j) for j in w)
                    after = sum(w[j]*leading(alpha,r,n,1-j) for j in w)
                    diff = (after-cost)/leading(alpha,r,n,1-T)
                    assert diff<=max_T-eps/q*(1-max_q)<0
                    assert diff==(1-eps)*(leading(alpha,r,n,1)-1)/leading(alpha,r,n,1-T) + eps/q*(leading(alpha,r,n+1-T,q)-1)
                    ratios.append(cost)
                    checks+=1
                if alpha==F(1,2) and r==F(1,8):
                    b = F(16,7)**(periods-1)
                    assert set(ratios)=={1-eps+eps*b/2*(1+v) for v in (F(4),F(4,7))}
                    examples.append(dict(T=T, mean_discard=str(eps*(T-F(q+1,2))),
                                         min_cost_factor_floor=int(min(ratios)),
                                         max_cost_factor_floor=int(max(ratios))))
    # Equal mass in the two residues alone does not suffice for alpha=1/2.
    a,r = F(1,2),F(1,10)
    v0 = leading(a,r,1,-3)
    inc = (leading(a,r,1,1)-1+leading(a,r,1,-2)-v0)/(2*v0)
    assert 1/v0==F(81,125) and inc==F(88,625)
    return dict(signs_checked=checks, examples=examples, delayed_residue_failure=str(inc))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
