"""Independent Exp(1) controls for (S6), (S7) and the projected policy.

No random inputs other than a seeded inverse exponential transform. Numerical
estimates use common random numbers and are diagnostics, not certificates.
"""
from math import exp, log1p, comb, fsum
from random import Random
from statistics import mean, stdev
import json

r=.5
c=1-r
alpha=1.5
H=r*r/(2*c)
U=alpha*c


def check_S6():
    # M=4 is a valid clipping level at k=2.
    assert 1-5*exp(-4)>max(alpha/2,alpha/(1+alpha))
    # Conditional on B_{t-1}=0 and X_{t-1}<0. A=J_t >=0.
    counts=failed=0
    bound=exp(-4)/2
    worst=1e6
    max_error=0.
    for j in range(33):
        A=j/16
        for i in range(-8,57):
            d=i/16
            y=A+d
            if abs(y)<1e-15:
                raw=0.
            else:
                # Composite Simpson integration of the exact triangular
                # residual over the interval where the reflection differs.
                left=min(r,r+y)
                step=abs(y)/128
                def density(k):
                    D=left+k*step
                    return abs(D-r-y)*exp(-D)
                raw=step/3*fsum((1 if k in (0,128) else 2+2*(k%2))*density(k)
                                for k in range(129))
            exact=exp(-r)*(exp(-y)-1+y)
            max_error=max(max_error,abs(exact-raw))
            assert exact+A+1e-15>=bound*d*d
            if d: worst=min(worst,(A+exact)/(d*d))
            failed+=int(exact+1e-14<bound*d*d)
            counts+=1
    assert max_error<2e-7 and failed>0
    return dict(conditional_pairs=counts,omit_reset_failures=failed,
                max_integration_error=f"{max_error:.4g}",
                smallest_ratio=round(worst,8),certified_ratio=round(bound,8))


def forecast(y,pipeline):
    # Advance tilted moments of the stock under the known pipeline.
    # m[k]=E[exp(-J) J^k]. At each step one fewer moment is needed.
    m=[exp(-y)*y**k for k in range(len(pipeline))]
    for q in pipeline:
        damp=exp(-q)
        y+=q-1+damp*m[0]
        m=[damp*((m[0] if k==0 else 0)+
                 sum(comb(k+1,j)*q**(k+1-j)*m[j] for j in range(k+2))/(k+1))
           for k in range(len(m)-1)]
    return y


def make_g(L):
    # Repeated full orders, solved instead by a backward polynomial.
    # K_a[y+const+exp(-y)P(y)]=y+const+a-1
    #  +exp(-a-y)[1+P(0)+int_0^{a+y}P(x)dx].
    vals=[]
    for _ in range(L):
        v=[0.]*(1+len(vals))
        v[0]=1+(vals[0] if vals else 0)
        for k,x in enumerate(vals):
            for j in range(k+2):
                v[j]+=x*comb(k+1,j)*r**(k+1-j)/(k+1)
        vals=[exp(-r)*a for a in v]
    def g(y):
        z=0.
        for a in reversed(vals):
            z=y*z+a
        return (y-c*L+exp(-y)*z-H)/c
    for i in range(41):
        x=i/8
        assert abs(g(x)-(forecast(x,[r]*L)-H)/c)<1e-11
    return g


def path(L,g,seed,T):
    gen=Random(seed)
    # Loss units h=1, p=3/2. Reset both pipelines to the stated zero initialization.
    labels=["S7","wrong_sign"]+([] if L>4 else ["PIL"])
    J=dict.fromkeys(labels,0.)
    pipe={label:[0.]*L for label in labels}
    totals={label:[0.,0.,0.] for label in labels}
    B=0.
    burn=128
    for t in range(burn+T):
        raw=gen.random()
        D=-log1p(-raw)
        full=B+(r if t>=L else 0)
        B1=max(0.,full-D)
        fullcost=B1+alpha*max(0.,D-full)
        gB=g(B)
        for label in labels:
            y=J[label]
            seq=pipe[label]
            if label=="PIL":
                pred=forecast(y,seq)
                assert pred<=U+1e-11
                order=max(0.,U-pred)
                gain=(r-order)**2/(2*c)
            else:
                sign=1 if label=="S7" else -1
                next_reduction=.125*min(1.,max(0.,sign*g(y)))
                order=r-next_reduction
                V=B-y+r-seq[0]
                assert V>=-1e-10
                # Exact conditional residual with the full multiplier.
                expected=exp(-B-r)*((V-1)*exp(V)+1)/c
                gain=next_reduction*gB-expected
            z=r-seq[0]
            slot_bias=((y-H)*z-.5*z*z)/c
            available=y+seq.pop(0)
            seq.append(order)
            J[label]=max(0.,available-D)
            cost=J[label]+alpha*max(0.,D-available)
            if t>=burn:
                totals[label][0]+=fullcost-cost
                totals[label][1]+=gain
                totals[label][2]+=slot_bias
        B=B1
    return {label:[x/T for x in total] for label,total in totals.items()}


def diagnostics(seeds=12,T=16000,offset=0):
    records=[]
    for L in (1,2,4,8):
        g=make_g(L)
        observations=[path(L,g,1000003+12347*(j+offset),T) for j in range(seeds)]
        for label in observations[0]:
            direct,adjusted,bias=zip(*(trial[label] for trial in observations))
            diff=[x-y for x,y in zip(direct,adjusted)]
            diff2=[x-y for x,y in zip(bias,adjusted)]
            se=lambda v:stdev(v)/seeds**.5
            assert mean(adjusted)*(1 if label!="wrong_sign" else -1)>0
            records.append(dict(lead=L,policy=label,
                paired=round(mean(direct),10),paired_se=round(se(direct),10),
                conditional=round(mean(adjusted),10),conditional_se=round(se(adjusted),10),
                difference_in_se=round(mean(diff)/se(diff),5),
                arrival_bias=round(mean(bias),10),arrival_bias_se=round(se(bias),10),
                arrival_difference_in_se=round(mean(diff2)/se(diff2),5)))
    return dict(seeds=seeds,seed_offset=offset,slots_per_seed=T,records=records)


def run():
    return dict(reset=check_S6(),feedback=diagnostics(),
                extension=diagnostics(36,32768,12))


if __name__=="__main__":
    if not __debug__: raise SystemExit("Enable assertions.")
    print(json.dumps(run(),indent=2))
