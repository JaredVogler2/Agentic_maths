ode = @ODEmodel(
    x1'(t) = -a*b*x1(t) + c*u(t),
    x2'(t) = x1(t) - k*x2(t),
    y1(t) = x2(t)
)
