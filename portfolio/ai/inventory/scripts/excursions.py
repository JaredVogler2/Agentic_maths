"""Checks for (R7) through (R12) in the bounded-demand supplement.

The experiments use exact arithmetic. All laws and order changes are
constructed below, and no modules from the other checks are imported.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
import json


def positive(x,y):
    """Exact sign test for x + y sqrt(2) > 0."""
    if y==0:
        return x>0
    if x==0:
        return y>0
    if x*y>0:
        return x>0
    return x*x>2*y*y if x>0 else x*x<2*y*y


def pell_words():
    u,v=1,0
    selected=[]
    for j in range(1,123):
        u,v=3*u+4*v,2*u+3*v
        assert u*u-2*v*v==1
        if j%6==0:
            assert (u%5,v%5)==(1,0)
        if j%6==2:
            k=u+2*v
            assert k%5==1 and positive(2*u,-2*v)
            assert positive(3-2*k*u,2*k*v)
            if selected:
                assert selected[-1][1]<k<=7**6*selected[-1][1]
            selected.append([j,k])
    assert selected[0]==[2,41]
    # Independent obstruction for every combination of step counts
    # through n=180. A positive sum must exceed 1/(4n).
    vectors=above_zero=0
    for n in range(1,181):
        for a in range(n+1):
            for b in range(n+1-a):
                x=2*a-3*b
                y=-(n-a-b)
                vectors+=1
                if positive(x,y):
                    above_zero+=1
                    assert positive(4*n*x-1,4*n*y)
    return dict(length_checks=len(selected),first_lengths=selected[:3],
                last_index=selected[-1][0],count_vectors=vectors,
                positive_vectors=above_zero)


def conditional_kernels(max_lead=92):
    # Numerators use denominator 6**n. The left implementation
    # advances a reflected chain. The right implementation reverses
    # the increments and kills on a strictly positive partial sum.
    jumps=((2,0,1),(-3,0,2),(0,-1,3))
    starts=(0,1,2,3,4,7,15,30,50,75,100,120)
    def next_row(row,reflect):
        out=defaultdict(int)
        for (x,y),mass in row.items():
            for a,b,w in jumps:
                c,d=x+a,y+b
                if reflect:
                    out[(c,d) if positive(c,d) else (0,0)]+=mass*w
                elif not positive(c,d):
                    out[c,d]+=mass*w
        return out

    reversed_row={(0,0):1}
    forward={b:{(b,0):1} for b in starts}
    records={b:[int(b==0)] for b in starts}
    count=0
    for n in range(1,max_lead+1):
        reversed_row=next_row(reversed_row,False)
        for b in starts:
            row=forward[b]=next_row(forward[b],True)
            num=sum(w for (x,y),w in reversed_row.items() if not positive(x+b,y))
            assert sum(row.values())==6**n
            assert row.get((0,0),0)==num
            records[b].append(num)
            count+=1

    # The reset probability uses L-k transitions. The eight disjoint
    # five-step return blocks use L-k+1, L-k+6, ..., L-k+36.
    compared=wrong=positive_mass=0
    k=41
    for L in range(k+1,max_lead+1):
        for b in starts:
            for offset in (0,*range(1,k,5)):
                n=L-k+offset
                num=records[b][n]
                compared+=1
                wrong+=int(num!=6*records[b][n-1])
                positive_mass+=int(num>0)
    assert 0<wrong<=compared and positive_mass>0
    return dict(max_lead=max_lead,zero_probability_checks=count,
                conditional_offsets=compared,positive_mass=positive_mass,
                wrong_offset_failures=wrong)


def excursion_residuals():
    # Stock in integer pairs, in units of 1/32. The comparison slope
    # at exact ties is 1/2. Store twice each residual in the same units.
    unit=32
    reset=(-3*unit,0)
    word=((2*unit,0),)*17+((0,-unit),)*24
    exact=((2*unit,0),)*3+(reset,)*2
    x=(34*unit,-24*unit)
    k=len(word)
    assert k==41 and positive(*x)
    knots=(-96,-3,-1,0,1,3,96)
    def path(j0,steps,changes):
        bx=by=jy=0
        jx=j0
        values=[]
        for (sx,sy),d in zip(steps,changes,strict=True):
            assert d>=-3*unit
            pre_x,pre_y=bx+sx,by+sy
            slope=2 if positive(pre_x,pre_y) else int(pre_x==pre_y==0)
            diff_x,diff_y=jx-bx+d,jy-by
            bx,by=(pre_x,pre_y) if slope==2 else (0,0)
            jx,jy=jx+sx+d,jy+sy
            if not positive(jx,jy):
                jx=jy=0
            val=(2*(jx-bx)-slope*diff_x,2*(jy-by)-slope*diff_y)
            assert not positive(-val[0],-val[1])
            values.append(val)
        return (bx,by),values

    windows=terminal_checks=missing_reset=missing_block=0
    positive_target=0
    for j0 in (0,4*unit,7*unit):
        for d1,d20,d40,d41 in product(knots,repeat=4):
            ds=[0]*(k+1)
            ds[1],ds[20],ds[40],ds[41]=d1,d20,d40,d41
            stock,res=path(j0,(reset,)+word,ds)
            assert stock==x
            rx=sum(a for a,b in res)
            ry=sum(b for a,b in res)
            assert not positive(-2*(x[0]+sum(ds[1:]))-rx,-2*x[1]-ry)
            paid=0
            for start in range(1,k,5):
                changes=ds[start:start+5]
                # On the return event J may be any nonnegative stock
                # at block start. Test the minimal starting stock zero.
                stock_tie,slacks=path(0,exact,changes)
                tx,ty=slacks[-1]
                assert stock_tie==(0,0) and ty==0
                assert tx>=max(0,sum(changes))
                paid+=2*tx
                terminal_checks+=1
            # R_near + (1/eta) sum R_tie >= (z-x)^+.
            # Subtract the negative of the desired RHS before clipping.
            px=rx+paid+2*(x[0]+d41)
            py=ry+2*x[1]
            assert not positive(-px,-py)
            positive_target+=int(positive(-x[0]-d41,-x[1]))
            missing_reset+=int(positive(res[0][0]-px,res[0][1]-py))
            missing_block+=int(positive(paid-px,-py))
            windows+=1
    assert missing_reset and missing_block and positive_target
    return dict(word_length=k,windows=windows,terminal_checks=terminal_checks,
                positive_target=positive_target,omit_reset_failures=missing_reset,
                omit_earlier_returns_failures=missing_block)


def mixture_test():
    # Conditional on the continuous component, X=U**d with U uniform.
    # For v=y**d in [0,1], the integral of (v-U**d)^+ equals
    # y*v-y**(d+1)/(d+1). On the reset pair use v=z-A.
    den=20
    slope_bound=Q(99,128)
    upper=Q(1,32)/(1-slope_bound)**2
    assert upper==Q(512,841)<Q(3,4)<1
    families=[]
    for d in (1,2,3,4,5,6,7,8,16):
        beta=Q(1,d)
        drift=Q(31,64)-Q(1,64*(d+1))
        assert drift>0
        # Every z is represented with its exact integral.
        grid=[]
        for i in range(den+1):
            y=Q(i,den)
            z=y**d
            integral=y*z-y**(d+1)/(d+1)
            assert integral==Q(d,d+1)*y*z
            grid.append((z,integral))
        for i in range(1,den+1):
            z=1+Q(i,den)
            integral=z-Q(1,d+1)
            assert integral>=z*z/4
            grid.append((z,integral))
        compared=wrong=0
        for z,base in grid:
            for v,now in grid:
                if v>z:
                    continue
                A=z-v
                assert A+now>=base
                wrong+=int(now<base)
                compared+=1
        # Optimize the normalized one-step cost by enumeration at
        # y multiples of 1/20. z=y**d belongs to the grid.
        for i in range(den+1):
            y=Q(i,den)
            best=max(y*z-integral for z,integral in grid)
            assert best==y**(d+1)/(d+1)
        assert wrong>0
        families.append(dict(beta=str(beta),drift=str(drift),
                             pair_checks=compared,missing_reset_failures=wrong,
                             optimizer_checks=den+1))
    return dict(upper_left=str(upper),lower_right="1",price="3/4",families=families)


def run():
    return dict(words=pell_words(),conditioning=conditional_kernels(),
                residuals=excursion_residuals(),mixed=mixture_test())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to keep verification active.')
    print(json.dumps(run(),indent=2))
