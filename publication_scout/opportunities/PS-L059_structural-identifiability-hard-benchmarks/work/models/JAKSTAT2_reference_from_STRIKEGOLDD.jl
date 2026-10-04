# PS-L059: JAK-STAT 2 (Bachmann et al. 2011) re-transcribed by hand from the STRIKE-GOLDD input
# Benchmarking_files/StrikeGoldd/z_create_JAKSTAT2.m (sha256 24e1eba3...2e44), which agrees with ORC DF/JAKSTAT2_orcdf.m.
# Naming follows the benchmark's SI.jl file: states x1..x25 in the order of the STRIKE-GOLDD vector x,
# parameters t1..t27 in the order of the STRIKE-GOLDD vector p, inputs u1..u5 = [ActD CISoe SOCS3oe SHP1oe Epo].
# Constants nuc = 11/40 (0.275), cyt = 2/5 (0.4) as in the STRIKE-GOLDD/ObservabilityTest files.
# Outputs h1..h14 in the STRIKE-GOLDD order.
using StructuralIdentifiability
ode = @ODEmodel(
    x1'(t) = (x2(t)+x3(t)+x4(t)+x5(t))*x8(t)*t11/t26 - u5(t)*x1(t)*t10/(x25(t)*t17/t15+1),
    x2'(t) = u5(t)*x1(t)*t10/(x25(t)*t17/t15+1) - x2(t)*t7/(x25(t)*t17/t15+1) - 3*x2(t)*t7/((t8*x6(t)+1)*(x25(t)*t17/t15+1)) - x2(t)*x8(t)*t11/t26,
    x3'(t) = t7*x2(t)/(x25(t)*t17/t15+1) - t11*x8(t)*x3(t)/t26 - 3*t7*x3(t)/((t8*x6(t)+1)*(x25(t)*t17/t15+1)),
    x4'(t) = 3*x2(t)*t7/((t8*x6(t)+1)*(x25(t)*t17/t15+1)) - t7*x4(t)/(x25(t)*t17/t15+1) - t11*x8(t)*x4(t)/t26,
    x5'(t) = t7*x4(t)/(x25(t)*t17/t15+1) - t11*x8(t)*x5(t)/t26 + 3*t7*x3(t)/((t8*x6(t)+1)*(x25(t)*t17/t15+1)),
    x6'(t) = -x6(t)*(t9/t25)*(x5(t)+x3(t)),
    x7'(t) = t13*x8(t) - x7(t)*(t12/t25)*(x2(t)+x3(t)+x4(t)+x5(t)),
    x8'(t) = x7(t)*(t12/t25)*(x2(t)+x3(t)+x4(t)+x5(t)) - t13*x8(t),
    x9'(t) = (11/16)*t23*x11(t) - x9(t)*(t22/t25)*(x2(t)+x3(t)+x4(t)+x5(t))/(x25(t)*t17/t15+1) - x9(t)*(t21/t25^2)*(x5(t)+x3(t))^2/((x18(t)*t3/t1+1)*(x25(t)*t17/t15+1)),
    x10'(t) = x9(t)*(t22/t25)*(x2(t)+x3(t)+x4(t)+x5(t))/(x25(t)*t17/t15+1) - t24*x10(t) + x9(t)*(t21/t25^2)*(x5(t)+x3(t))^2/((x18(t)*t3/t1+1)*(x25(t)*t17/t15+1)),
    x11'(t) = (16/11)*t24*x10(t) - t23*x11(t),
    x12'(t) = -x12(t)*t4 - t5*x11(t)*(u1(t)-1)/t27,
    x13'(t) = x12(t)*t4 - x13(t)*t4,
    x14'(t) = x13(t)*t4 - x14(t)*t4,
    x15'(t) = x14(t)*t4 - x15(t)*t4,
    x16'(t) = x15(t)*t4 - x16(t)*t4,
    x17'(t) = (11/16)*x16(t)*t4 - x17(t)*t5,
    x18'(t) = x17(t)*t1*t6 - x18(t)*t6 + u2(t)*t6*t2*t1,
    x19'(t) = -x19(t)*t18 - t19*x11(t)*(u1(t)-1)/t27,
    x20'(t) = x19(t)*t18 - x20(t)*t18,
    x21'(t) = x20(t)*t18 - x21(t)*t18,
    x22'(t) = x21(t)*t18 - x22(t)*t18,
    x23'(t) = x22(t)*t18 - x23(t)*t18,
    x24'(t) = (11/16)*x23(t)*t18 - x24(t)*t19,
    x25'(t) = x24(t)*t15*t20 - x25(t)*t20 + u3(t)*t20*t16*t15,
    y1(t) = 2*(x2(t)+x3(t)+x4(t)+x5(t))/t25,
    y2(t) = 16*(x3(t)+x4(t)+x5(t))/t25,
    y3(t) = x25(t)/t15,
    y4(t) = (x9(t)+x10(t))/t27,
    y5(t) = x10(t)/t27,
    y6(t) = x9(t),
    y7(t) = x7(t)+x8(t),
    y8(t) = x18(t),
    y9(t) = x25(t),
    y10(t) = 100*x10(t)/(x10(t)+x9(t)),
    y11(t) = x24(t),
    y12(t) = x17(t),
    y13(t) = (x7(t)+x8(t))*(1+u4(t)*t14)/t26,
    y14(t) = x18(t)/t1
)
