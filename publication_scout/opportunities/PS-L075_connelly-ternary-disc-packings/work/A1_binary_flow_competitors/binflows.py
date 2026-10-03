"""Numerical port (mpmath) of the binary-disc lower-bound flows of
T. Fernique, 'Density of binary disc packings: lower and upper bounds', arXiv:2107.14079v3,
ancillary file lower_bound.sage.  Each flow returns density/pi as a function of the ratio x in (0,1),
valid on the interval where the flow is defined (we only use it there).

This is SEARCH code (floating point, 60 digits).  Nothing here is a certificate.
"""
import mpmath as mp
mp.mp.dps = 60

def stick(d1, d2, r3, direct=True):
    (x1, y1, r1), (x2, y2, r2) = d1, d2
    l = mp.sqrt((x2-x1)**2 + (y2-y1)**2)
    cosa = ((r1+r3)**2 + l**2 - (r2+r3)**2) / (2*(r1+r3)*l)
    if abs(cosa) > 1:
        raise ValueError("no stick")
    sina = (1 if direct else -1) * mp.sqrt(1-cosa**2)
    x3 = x1 + (cosa*(x2-x1) - sina*(y2-y1))*(r1+r3)/l
    y3 = y1 + (sina*(x2-x1) + cosa*(y2-y1))*(r1+r3)/l
    return (x3, y3, r3)

S3 = mp.sqrt(3)

# ---- flow functions: x -> density/pi ----
def f_hex(r): return 1/mp.sqrt(12)

def f_r1_1(r):
    d0=(0,0,r); d1=(2*r,0,r); d2=stick(d0,d1,1); d3=stick(d2,d1,1)
    return (1+r**2)/((d3[0]-r)*(d2[1]+d3[1]))
def f_r4_r1(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,r); d3=stick(d2,d1,1); d4=stick(d2,d3,1)
    return (1+r**2)/((d1[0]*d3[1]-d1[1]*d3[0])/2+(d3[0]*d4[1]-d3[1]*d4[0])/2)
def f_r8_r4(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,r); d3=stick(d0,d2,1)
    return (1+r**2)/(d1[0]*d3[1])
def f_0_r8_a(r): return (1+r**2)/(2*S3)
def f_r3_1(r):
    d0=(0,0,1); d1=(1+r,0,r); d2=stick(d0,d1,r); d3=stick(d2,d1,1); d4=stick(d2,d3,r); d5=stick(d2,d4,1)
    return (1+2*r**2)/(d3[0]*d5[1]-d3[1]*d5[0])
def f_r7_r3(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,r); d3=stick(d0,d2,r); d4=stick(d3,d2,1)
    return (1+2*r**2)/(d1[0]*d4[1]-d1[1]*d4[0])
def f_r8_r7(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,r); d3=stick(d0,d2,1)
    return (1+2*r**2)/(d1[0]*d3[1]-d1[1]*d3[0])
def f_0_r8_b(r): return (1+2*r**2)/(2*S3)
def f_r9_r6(r):
    d0=(0,0,1); d1=(1+r,0,r); d2=stick(d0,d1,r); d3=stick(d2,d1,r); d4=stick(d3,d1,1); d5=stick(d2,d3,1)
    return (1+6*r**2)/(d4[0]*d5[1]-d4[1]*d5[0])
def f_0_r9_a(r): return (1+6*r**2)/(2*S3)
def f_r2_1(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,1); d3=stick(d2,d1,r); d4=stick(d3,d1,r); d5=stick(d3,d4,r)
    d6=stick(d5,d4,1); d7=stick(d3,d5,1)
    return (3+3*r**2)/((d6[0]-d2[0])*d7[1]-(d6[1]-d2[1])*d7[0])
def f_r9_r2(r):
    d0=(0,0,1); d1=(1+r,0,r); d2=stick(d0,d1,r); d3=stick(d2,d1,r); d4=stick(d2,d3,1); d5=stick(d3,d1,1)
    d6=stick(d4,d5,1); d7=stick(d0,d4,1)
    return (3+3*r**2)/(d6[0]*(d7[1]-d5[1])-d6[1]*(d7[0]-d5[0]))
def f_r5_1(r):
    d0=(0,0,r); d1=(2*r,0,r); d2=stick(d0,d1,r); d3=stick(d0,d2,r); d4=stick(d2,d1,1); d5=stick(d3,d2,1)
    return (2+7*r**2)/(2*d4[0]*(d4[1]+d5[1]))
def f_0_r5(r):
    y=S3*r+mp.sqrt(2*r+1); x=mp.sqrt(4-(y-1)**2)
    return (2+7*r**2)/(x*(1+y)*2)
def f_ra_1(r):
    d0=(0,0,1); d1=(1+r,0,r); d2=stick(d0,d1,r); d3=stick(d0,d2,r); d4=stick((-1-r,0,r),d3,r,direct=True)  # Sage used direct=false because of canonicalize_radical sign flips; numerically direct=True is the continuous branch
    d5=stick(d2,d1,1)
    return (1+4*r**2)/abs(d5[0]*(d4[1]+d3[1])-d5[1]*(d4[0]+d3[0]))
def f_rb_ra(r):
    d0=(0,0,1); d1=(1+r,0,r); d2=stick(d0,d1,r); d3=stick(d2,d1,1); d4=stick(d0,d2,r); d5=stick(d2,d3,r)
    d6=stick(d4,d5,r,direct=True); d7=stick(d4,d6,1)  # see note in f_ra_1
    return (1+4*r**2)/abs(d3[0]*d7[1]-d3[1]*d7[0])
def f_rc_rb(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,r); d3=stick(d2,d1,r); d4=stick(d0,d2,r); d5=stick(d4,d3,r)
    d6=stick(d4,d5,1)
    return (1+4*r**2)/(d1[0]*d6[1])
def f_r9_rc(r):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,r); d3=stick(d0,d2,r); d4=stick(d0,d3,1)
    return (1+4*r**2)/(d1[0]*d4[1])
def f_0_r9_b(r): return (1+4*r**2)/(2*S3)
def f_0_r9_c(r): return (1+r**2)/(2*S3)

# ---- breakpoints (roots computed numerically from the defining contact conditions) ----
def _root(g, a, b):
    return mp.findroot(g, (mp.mpf(a), mp.mpf(b)), solver='anderson')

def breakpoints():
    B = {}
    B['r1'] = mp.mpf(mp.polyroots([1,0,-10,-8,9])[[i for i,z in enumerate(mp.polyroots([1,0,-10,-8,9])) if abs(mp.im(z))<1e-40 and 0<mp.re(z)<1][0]].real)
    def realroot(coeffs, lo, hi):
        rts=[mp.re(z) for z in mp.polyroots(coeffs, maxsteps=200, extraprec=200) if abs(mp.im(z))<mp.mpf(10)**-40 and lo<mp.re(z)<hi]
        assert len(rts)==1, (coeffs, rts)
        return rts[0]
    B['r1']=realroot([1,0,-10,-8,9],0.6,0.7)
    B['ra']=realroot([1,-12,-2,4,1],0.6,0.63)
    B['r2']=realroot([1,-8,-44,-232,-482,-24,388,-120,9],0.54,0.55)
    B['r3']=realroot([8,3,-2,-1],0.5,0.6)
    B['r4']=mp.sqrt(2)-1
    B['r5']=realroot([9,-12,-26,-12,9],0.38,0.39)
    B['rb']=realroot([1,-5,-1,1],0.36,0.37)
    B['r6']=realroot([1,-28,-10,4,1],0.34,0.35)
    B['r7']=(mp.sqrt(17)-3)/4
    B['rc']=realroot([1,-4,-2,-4,1],0.21,0.22)
    B['r8']=2/S3-1
    B['r9']=5-2*mp.sqrt(6)
    return B

B = breakpoints()

# NOTE: the implicit flows r6<->1 and rx<->r5 of lower_bound.sage are NOT ported (lower bound is therefore weaker there).

FLOWS = [  # (name, lo, hi, function)
    ('hex', 0, 1, f_hex),
    ('r1-1', B['r1'], 1, f_r1_1), ('r4-r1', B['r4'], B['r1'], f_r4_r1), ('r8-r4', B['r8'], B['r4'], f_r8_r4),
    ('0-r8 (b8 interstitial)', 0, B['r8'], f_0_r8_a),
    ('r3-1', B['r3'], 1, f_r3_1), ('r7-r3', B['r7'], B['r3'], f_r7_r3), ('r8-r7', B['r8'], B['r7'], f_r8_r7),
    ('0-r8 (b7-type)', 0, B['r8'], f_0_r8_b),
    ('r9-r6', B['r9'], B['r6'], f_r9_r6), ('0-r9 (b9-type)', 0, B['r9'], f_0_r9_a),
    ('r2-1', B['r2'], 1, f_r2_1), ('r9-r2', B['r9'], B['r2'], f_r9_r2), ('0-r9 (r2 family)', 0, B['r9'], f_0_r9_c),
    ('r5-1', B['r5'], 1, f_r5_1), ('0-r5 (shrunk b5)', 0, B['r5'], f_0_r5),
    ('ra-1', B['ra'], 1, f_ra_1), ('rb-ra', B['rb'], B['ra'], f_rb_ra), ('rc-rb', B['rc'], B['rb'], f_rc_rb),
    ('r9-rc', B['r9'], B['rc'], f_r9_rc), ('0-r9 (rc family)', 0, B['r9'], f_0_r9_b),
]

def best_binary_lower(x):
    """max over flows defined at x of pi*f(x); returns (density, flowname)."""
    x = mp.mpf(x)
    best = (mp.mpf(0), None)
    for name, lo, hi, f in FLOWS:
        if lo <= x <= hi:
            try:
                v = mp.pi*f(x)
            except (ValueError, ZeroDivisionError):
                continue
            if v > best[0]:
                best = (v, name)
    return best

if __name__ == '__main__':
    # sanity: densities at the 9 triangulated binary ratios (Bedaride-Fernique values, from c/search_for_denser_bin.sage)
    for k in ['r1','r2','r3','r4','r5','r6','r7','r8','r9']:
        print(k, mp.nstr(B[k], 12), mp.nstr(best_binary_lower(B[k])[0], 12), best_binary_lower(B[k])[1])
