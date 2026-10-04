# PS-L059: A. thaliana circadian clock (Locke et al. 2005) from Benchmarking_files/SIAN/Arabidopsis.mpl and
# StrikeGoldd/z_create_Arabidopsis.m (identical equations). The Hill term n1*x6^a/(g1^a + x6^a) has a symbolic
# exponent a. Rational lift: w = x6^a, G = g1^a, so w' = a*w*x6'/x6 and the term becomes n1*w/(G + w).
# The lift forgets the constraint w(0) = x6(0)^a (w(0) is a free extra unknown), so: a parameter that is
# identifiable in the lifted model is identifiable in the original (generic-IC) model; the converse need not hold.
# g1 is recovered from (a, G) on g1 > 0. Generic unknown initial conditions (SIAN/SI.jl setting), p2 unknown.
using StructuralIdentifiability
ode = @ODEmodel(
    x1'(t) = n1*w(t)/(G + w(t)) - m1*x1(t)/(k1+x1(t)) + q1*x7(t)*u1(t),
    x2'(t) = p1*x1(t) - r1*x2(t) + r2*x3(t) - m2*x2(t)/(k2+x2(t)),
    x3'(t) = r1*x2(t) - r2*x3(t) - m3*x3(t)/(k3+x3(t)),
    x4'(t) = n2*g2^2/(g2^2+x3(t)^2) - m4*x4(t)/(k4+x4(t)),
    x5'(t) = p2*x4(t) - r3*x5(t) + r4*x6(t) - m5*x5(t)/(k5+x5(t)),
    x6'(t) = r3*x5(t) - r4*x6(t) - m6*x6(t)/(k6+x6(t)),
    x7'(t) = p3 - m7*x7(t)/(k7+x7(t)) - (p3+q2*x7(t))*u1(t),
    w'(t) = a*w(t)*(r3*x5(t) - r4*x6(t) - m6*x6(t)/(k6+x6(t)))/x6(t),
    y1(t) = x1(t),
    y2(t) = x4(t)
)
