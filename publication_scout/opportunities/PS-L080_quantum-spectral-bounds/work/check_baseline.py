from decimal import Decimal, getcontext
getcontext().prec = 40
reference = Decimal('-2.9037243770341196')
historical = Decimal('-2.9037474')
gap = reference - historical
ppm = gap / abs(reference) * Decimal(10)**6
print('gap', gap)
print('ppm', ppm)
assert Decimal('7.9287') < ppm < Decimal('7.9289')
