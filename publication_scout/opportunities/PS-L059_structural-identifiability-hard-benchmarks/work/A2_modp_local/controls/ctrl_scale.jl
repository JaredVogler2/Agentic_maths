ode = @ODEmodel(
    x1'(t) = -k1*x1(t) + u(t),
    x2'(t) = k1*x1(t) - k2*x2(t),
    y1(t) = s*x2(t)
)
