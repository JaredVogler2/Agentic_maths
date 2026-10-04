# PS-L059: Competition model (Coleman & Gomatam 1972) from Benchmarking_files/StrikeGoldd/z_create_competition.m
# x1' = x1*(a1 - b11*log(x1) - b12*log(x2)), x2' = x2*(a2 - b21*log(x1) - b22*log(x2)), y = x1, x1,x2 > 0.
# Exact change of variables z_i = log(x_i) (a bijection on the positive orthant): z_i' = x_i'/x_i, and y = x1 is
# observed iff z1 = log(y) is observed. Parameters and the identifiability question are unchanged.
using StructuralIdentifiability
ode = @ODEmodel(
    z1'(t) = a1 - b11*z1(t) - b12*z2(t),
    z2'(t) = a2 - b21*z1(t) - b22*z2(t),
    y1(t) = z1(t)
)
