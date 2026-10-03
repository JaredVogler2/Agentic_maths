"""Port of the 'b2' branch of base_area / almost_compact_density_r_smaller / _r_greater from the authors'
c/search_for_denser_bin.sage (commit 9c0e7249), evaluated numerically.  Shows the formula gives 0.5999 for the
undeformed b2 packing (true value 0.9116), so b2-derived competitors could never win in their search."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A1_binary_flow_competitors'))
from binflows import *
area=lambda a,b,c: mp.sqrt((a+b+c)*(a+b-c)*(a-b+c)*(b+c-a))/4
d_area=lambda a,b,c: area(a+b,b+c,a+c)
ang=lambda a,b,c: mp.acos((b**2+c**2-a**2)/(2*b*c))
ta=lambda t: ang(t[0]+t[2],t[0]+t[1],t[1]+t[2])
r2=B['r2']; R=1
base=6*d_area(R,R,r2)+3*d_area(R,r2,r2)+d_area(r2,r2,r2)+3*d_area(R,R,R)
print('authors b2 formula at r=r2:', mp.nstr(mp.pi*(2+3*r2**2)/base,10), '   true b2 density:', mp.nstr(mp.pi*f_r2_1(r2),10))
for case,s in [(78,mp.mpf('0.5450691269332759')),(123,mp.mpf('0.5454801091844789'))]:
    if s<=r2:
        print(case,'authors r_smaller value:', mp.nstr(mp.pi*(2+3*s**2)/base,10))
    else:
        r=s; a=(2*mp.pi-ta((r,r,r))-ta((R,r,R))-2*ta((r,r,R)))/2
        print(case,'authors r_greater value:', mp.nstr(mp.pi*(R**2+2*r**2)/(4*d_area(R,R,r)+2*mp.sin(a)*mp.cos(a)*(r+R)**2),10))
