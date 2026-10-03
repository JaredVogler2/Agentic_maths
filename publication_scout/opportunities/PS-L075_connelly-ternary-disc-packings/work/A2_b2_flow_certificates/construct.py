"""Build explicit periodic packings for the b2-family flows of Fernique 2022 (lower_bound.sage):
  'r9-r2' (ratio x < r2) and 'r2-1' (ratio x > r2), discs of radius 1 and x,
at x = s of a ternary case, and write a rational certificate (lattice basis, centres, radii upper bound).
SEARCH/CONSTRUCTION code: floating point (mpmath 80 digits); the certificate is checked by ../../verification/verify_packing.py.
"""
import sys, os, json
import mpmath as mp
mp.mp.dps = 80
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A1_binary_flow_competitors'))
from binflows import stick, B

def flow_r2_1(x):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,1); d3=stick(d2,d1,x); d4=stick(d3,d1,x); d5=stick(d3,d4,x)
    d6=stick(d5,d4,1); d7=stick(d3,d5,1)
    u=(d6[0]-d2[0], d6[1]-d2[1]); v=(d7[0]-d0[0], d7[1]-d0[1])
    return [d0,d1,d2,d3,d4,d5], u, v
def flow_r9_r2(x):
    d0=(0,0,1); d1=(1+x,0,x); d2=stick(d0,d1,x); d3=stick(d2,d1,x); d4=stick(d2,d3,1); d5=stick(d3,d1,1)
    d6=stick(d4,d5,1); d7=stick(d0,d4,1)
    u=(d6[0]-d0[0], d6[1]-d0[1]); v=(d7[0]-d5[0], d7[1]-d5[1])
    return [d0,d1,d2,d3,d4,d5], u, v

def min_gap(discs, u, v, K=4):
    worst = None
    for i,a in enumerate(discs):
        for j,b in enumerate(discs):
            for k in range(-K,K+1):
                for l in range(-K,K+1):
                    if i==j and k==0 and l==0: continue
                    dx=b[0]+k*u[0]+l*v[0]-a[0]; dy=b[1]+k*u[1]+l*v[1]-a[1]
                    g = mp.sqrt(dx*dx+dy*dy)-(a[2]+b[2])
                    if worst is None or g < worst[0]: worst=(g,i,j,k,l)
    return worst

def contacts(discs,u,v,K=4,tol=mp.mpf(10)**-60):
    c=0
    for i,a in enumerate(discs):
        for j,b in enumerate(discs):
            for k in range(-K,K+1):
                for l in range(-K,K+1):
                    if i==j and k==0 and l==0: continue
                    dx=b[0]+k*u[0]+l*v[0]-a[0]; dy=b[1]+k*u[1]+l*v[1]-a[1]
                    if abs(mp.sqrt(dx*dx+dy*dy)-(a[2]+b[2]))<tol: c+=1
    return c//2

def to_rat(z, den=10**40):
    f = mp.floor(z*den+mp.mpf('0.5'))
    return f"{int(f)}/{den}"

def certificate(case, xstr_poly, x_approx, flowname, eps=mp.mpf('1e-9')):
    import sympy as sp
    X=sp.Symbol('x'); P=sp.Poly(sp.sympify(xstr_poly.replace('^','**')), X)
    coeffs=[int(c) for c in P.all_coeffs()]
    rts=[mp.re(z) for z in mp.polyroots(coeffs,maxsteps=800,extraprec=800) if abs(mp.im(z))<mp.mpf(10)**-60]
    x=min(rts,key=lambda z:abs(z-x_approx))
    discs,u,v = (flow_r2_1 if flowname=='r2-1' else flow_r9_r2)(x)
    g = min_gap(discs,u,v)
    area = abs(u[0]*v[1]-u[1]*v[0])
    dens = mp.pi*sum(d[2]**2 for d in discs)/area
    print(f"case {case} flow {flowname} x={mp.nstr(x,20)} min gap={mp.nstr(g[0],5)} at {g[1:]} contacts/cell={contacts(discs,u,v)} density={mp.nstr(dens,20)}")
    # dilate by (1+eps): centres and periods scaled, radii fixed -> every gap strictly positive
    sc = 1+eps
    cert = dict(case=case, flow=flowname, note="binary periodic packing, discs of radius 1 and s (s = the case's smallest radius)",
                minpoly_s=xstr_poly, s_approx=mp.nstr(x,30),
                s_upper=to_rat(x+mp.mpf(10)**-35), s_lower=to_rat(x-mp.mpf(10)**-35),
                u=[to_rat(sc*u[0]),to_rat(sc*u[1])], v=[to_rat(sc*v[0]),to_rat(sc*v[1])],
                discs=[dict(x=to_rat(sc*d[0]), y=to_rat(sc*d[1]), radius=('1' if d[2]==1 else 's')) for d in discs],
                dilation=str(eps), float_density_before_dilation=mp.nstr(dens,25))
    return cert

if __name__=='__main__':
    import csv
    rows={int(r['case']):r for r in csv.DictReader(open('/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'))}
    out=os.path.join(os.path.dirname(__file__),'certificates'); os.makedirs(out,exist_ok=True)
    # sanity: at x=r2 both flows should give b2 density 0.9116274775
    for f in (flow_r2_1, flow_r9_r2):
        d,u,v=f(B['r2']); print('b2 check', mp.nstr(mp.pi*sum(t[2]**2 for t in d)/abs(u[0]*v[1]-u[1]*v[0]),15), 'min gap', mp.nstr(min_gap(d,u,v)[0],5))
    for case, flow in [(78,'r9-r2'),(123,'r2-1')]:
        row=rows[case]
        c=certificate(case,row['minpoly s'].replace('s','x'),mp.mpf(row['s']),flow)
        json.dump(c,open(os.path.join(out,f'case{case}_{flow}.json'),'w'),indent=1)

# ---- positive control: the published counterexample for case 73 (b7 -> b8 flow, Pchelina thesis Fig. 3.16-3.17) ----
def flow_r8_r7(x):
    d0=(0,0,1); d1=(2,0,1); d2=stick(d0,d1,x); d3=stick(d0,d2,1)
    d2b=(d1[0]+d3[0]-d2[0], d1[1]+d3[1]-d2[1], x)   # point reflection of d2 through the cell centre (our reading)
    u=(d1[0]-d0[0], d1[1]-d0[1]); v=(d3[0]-d0[0], d3[1]-d0[1])
    return [d0,d2,d2b], u, v

def control73():
    import csv
    rows={int(r['case']):r for r in csv.DictReader(open('/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'))}
    row=rows[73]
    global flow_r2_1
    saved=flow_r2_1
    flow_r2_1=flow_r8_r7
    c=certificate(73,row['minpoly s'].replace('s','x'),mp.mpf(row['s']),'r2-1')
    flow_r2_1=saved
    c['flow']='r8-r7 (positive control, published counterexample of case 73)'
    json.dump(c,open(os.path.join(os.path.dirname(__file__),'certificates','control_case73_r8-r7.json'),'w'),indent=1)

if __name__=='__main__':
    control73()
