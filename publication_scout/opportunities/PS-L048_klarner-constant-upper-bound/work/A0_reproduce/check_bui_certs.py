"""Exact (Fraction) check of the rational certificates printed in Bui arXiv:2511.00461v2
(Theorem 4.63 in Sec. 2 and the 4.5238 theorem in Sec. 4), transcribed from the TeX source."""
from fractions import Fraction as Fr
def chk(name, ineqs):
    ok=True
    for lab,lhs,rhs in ineqs:
        s = lhs-rhs
        print(f"  {lab:3s} slack = {float(s):+.3e}  {'OK' if s>=0 else 'FAIL'}")
        ok &= s>=0
    print(name, "ALL OK" if ok else "FAILED", "checked", len(ineqs), "inequalities"); return ok
# Section 2 (6-type system), x = 100/463
x=Fr(100,463); e,f,g,h,l,m=Fr(34,67),Fr(139,103),Fr(67,82),Fr(101,155),Fr(95,126),Fr(106,177)
A=chk("Bui sec2 lambda<=4.63",[
 ("e",e,x+x*f),("f",f,x+x*f+x*g+x*g*l+g*h),("g",g,x+x*f+x*g+x*g*l),
 ("h",h,x+2*x*g+x*e*l),("l",l,x+x*f+x*h+x*g*m),("m",m,x+x*g+x*h+x*e*m)])
# Section 4 (17-type system), zeta = 10000/45238
z=Fr(10000,45238)
c,d,e,f,g,h=Fr(871,2500),Fr(2157,5000),Fr(2879,5000),Fr(1003,625),Fr(4757,5000),Fr(1851,2500)
p,q,r=Fr(3267,5000),Fr(939,2500),Fr(599,2500); s,t,u=Fr(309,1000),Fr(727,2500),Fr(633,1250)
v,w=Fr(621,5000),Fr(509,5000); X,y,Z=Fr(833,5000),Fr(689,5000),Fr(567,5000)
B=chk("Bui sec4 lambda<=4.5238",[
 ("c",c,z+z*e),("d",d,z+z*g),("e",e,z+z*f),("f",f,g+p),("g",g,e+q),("h",h,d+s),
 ("p",p,e*h+q*d+X*r+v*y+u*y*Z),("q",q,z*g+z*g*e+z*z*(u+t*g+r*u)),("r",r,y+w),
 ("s",s,z*g+z*e*e+z*z*t+z*z*X*g+z*z*y*u),("t",t,X+v),("u",u,d*h+s*d+y*r+w*y+u*Z*Z),
 ("v",v,z*s+z*z*(g*g+t*e+r*t)),("w",w,z*s+z*z*(e*g+X*e+y*t)),
 ("x",X,z*d+z*z*(g+u)),("y",y,z*c+z*z*(g+t)),("z",Z,z*c+z*z*(e+X))])
assert A and B
