// Node.js 18+. Independent interval evaluation for SHARP_EXCHANGE.md.
// All physical quantities use integer endpoints in units of 10^-45.
'use strict'
const check = require('node:assert/strict')
const S = 10n ** 45n
function lower(a, b) {
  check(b > 0n)
  return a >= 0n ? a / b : -((-a + b - 1n) / b)
}
function rational(n, d = 1) {
  const v = BigInt(n) * S
  return [lower(v, BigInt(d)), -lower(-v, BigInt(d))]
}
const plus = ([a,b],[c,d]) => [a+c,b+d]
const minus = ([a,b],[c,d]) => [a-d,b-c]
// Product and ratio below are only used for nonnegative operands.
function times([a,b],[c,d]) {
  check(a >= 0n && c >= 0n)
  return [a*c/S, -lower(-b*d,S)]
}
function over([a,b],[c,d]) {
  check(a >= 0n && c > 0n)
  return [a*S/d, -lower(-b*S,c)]
}
function rootFloor(x) {
  check(x >= 0n)
  let l = 0n, h = 1n
  while (h*h <= x) h *= 2n
  while (h-l > 1n) {
    const m = (l+h)/2n
    if (m*m <= x) l = m
    else h = m
  }
  return l
}
const sqrt = ([a,b]) => [rootFloor(a*S),rootFloor(b*S)+1n]
const one = rational(1), zero = rational(0)
function piBBP() {
  let p = zero
  for (let n = 0; n < 40; n++) {
    const j = 8*n
    const term = minus(minus(rational(4,j+1),rational(2,j+4)),
                       plus(rational(1,j+5),rational(1,j+6)))
    p = plus(p,over(term,rational(16n ** BigInt(n))))
  }
  // Absolute tail at most 8 * 16^-40 / (1 - 1/16).
  return plus(p,[-1n,1n])
}
const pi = piBBP()
check(pi[0] > 3n*S && pi[1] < 4n*S)
function decay(x) {
  check(x[0] >= 0n && x[1] < 70n*S)
  let t = one, e = one
  for (let j = 1; j <= 300; j++) {
    t = over(times(t,x),rational(j))
    e = plus(e,t)
  }
  // Terms after index 300 decrease by factors below 1/2.
  return over(one,plus(e,[0n,t[1]]))
}
function erfc(x) {
  check(x[0] >= 0n && x[1] <= 2n*S)
  const x2 = times(x,x)
  let t = x, v = x
  for (let n = 1; n <= 100; n++) {
    t = over(times(t,x2),rational(n))
    const y = over(t,rational(2*n+1))
    v = n%2 ? minus(v,y) : plus(v,y)
  }
  // The remaining alternating sum starts with a negative term.
  v = plus(v,[-t[1],0n])
  return minus(one,over(times(rational(2),v),sqrt(pi)))
}

check(decay(rational(3))[1] < S/20n)
check(decay(rational(3,4))[1]*15n < 8n*S)
check(decay(rational(3,4))[1]*2n < S)
const r = rational(1,8000)
const den = minus(one,r)
const integerLoss = times(rational(12*21*21,19*19),
  over(plus(one,r),times(den,times(den,den))))
check(integerLoss[1] < 15n*S)

const K = rational(14399645351950543n,10n**15n)
const a = rational(39,10)
const edge = times(over(K,times(rational(4),a)),
  minus(times(over(rational(16),sqrt(rational(3))),erfc(rational(3,2))),
        times(rational(15),erfc(sqrt(rational(3))))))
check(edge[0]*100n > 9n*S)

// Two-dimensional Fourier sum for 12 K [g(200) - g(220)].
let sum = zero
for (let m = -15; m <= 15; m += 2) {
  for (let n = -15; n <= 15; n++) {
    const rho = sqrt(rational(m*m+n*n))
    const u = decay(times(pi,rho))
    const csch = over(times(rational(2),u),minus(one,times(u,u)))
    sum = plus(sum,over(csch,rho))
  }
}
const tail = rational(24*20,19n*20n**16n)
const coul = times(over(times(rational(24),K),a),plus(sum,[0n,tail[1]]))

// Signed sum of Ti-O minus Sr-O Buckingham potentials at both offsets.
let buck = zero
for (let i = -10; i <= 10; i += 4) {
  for (let j = -10; j <= 10; j += 2) {
    for (let k = -8; k <= 8; k += 4) {
      const n = i*i+j*j+k*k
      if (39*39*n > 400*400) continue
      const d = times(rational(39,40),sqrt(rational(n)))
      const d2 = rational(39*39*n,40*40)
      const ti = times(rational(45907279,10000),decay(over(d,rational(261,1000))))
      const sr = times(rational(195239,100),decay(over(d,rational(33685,100000))))
      const disp = over(rational(1922,100),times(d2,times(d2,d2)))
      const diff = minus(plus(ti,disp),sr)
      buck = j%4 ? plus(buck,diff) : minus(buck,diff)
    }
  }
}
buck = times(rational(3),buck)
const C = plus(coul,buck)
function report(name,[lo,hi]) {
  const unit = S / 10n**12n
  console.log(name+' in ['+lower(lo,unit)+', '+(-lower(-hi,unit))+'] 10^-12 eV')
}
report('Coulomb',coul)
report('Buckingham',buck)
report('Sharp exchange cost',C)
report('Boundary coefficient',edge)
check(C[0] > rational(35110124948144n,10n**12n)[1])
check(C[1] < rational(35110124948145n,10n**12n)[0])
console.log('PASS')
