// Node.js 18+. Floating-point stress test only. Distances use primitive side a.
// C k is exactly the cation-oxygen change. Evaluate the remaining cation
// change directly at two splittings. Self and uniform background cancel.
'use strict'
const check = require('node:assert/strict')
const {PI,cos,exp,sqrt,abs} = Math
function erfc(x) {
  if (x > 6) return 0
  let t = 2*x/sqrt(PI), sum = t
  for (let j = 1; j <= 140; j++) {
    t *= x*x/(j+0.5)
    sum += t
  }
  return 1 - exp(-x*x)*sum
}
function cube(r,fn) {
  for (let i = -r; i <= r; i++)
    for (let j = -r; j <= r; j++)
      for (let k = -r; k <= r; k++) fn(i,j,k)
}
function coupling([x,y,z],s,alpha) {
  // Direct lattice columns (2,0,0), (s,2,0), (0,s,2).
  let g = 0, edges = 0
  cube(9,(i,j,k) => {
    const d2 = (x+2*i+s*j)**2 + (y+2*j+s*k)**2 + (z+2*k)**2
    if (d2 === 0.75) edges++
    const d = sqrt(d2)
    g += erfc(alpha*d)/d
  })
  cube(16,(i,j,k) => {
    if (!i && !j && !k) return
    const p = i/2, q = (j-s*p)/2, r = (k-s*q)/2
    const d2 = p*p+q*q+r*r
    g += cos(2*PI*(p*x+q*y+r*z))*exp(-((PI/alpha)**2)*d2)/(8*PI*d2)
  })
  return [g*14.399645351950543/3.9,edges]
}
function test(s) {
  const points = [], pairs = []
  for (let n = 0; n < 16; n++)
    points.push([0,1,2].map(j => ((n>>j)&1)+(n>>3)/2))
  for (let i = 0; i < 16; i++) for (let j = 0; j < i; j++) {
    const offset = points[i].map((v,k) => v-points[j][k])
    const [g,edges] = coupling(offset,s,2)
    const [h] = coupling(offset,s,2.5)
    pairs.push({i,j,g,h,edges})
  }
  check(pairs.reduce((n,e) => n+e.edges,0) === 64)
  let count = 0, min = Infinity, maxDiff = 0
  for (let mask = 0; mask < 65536; mask++) {
    const q = points.map((_,i) => 2+2*((mask>>i)&1))
    if (q.reduce((a,b) => a+b,0) !== 48) continue
    const ref = points.map((_,i) => i<8 ? 2 : 4)
    count++
    let E = 0, F = 0, B = 0
    for (const {i,j,g,h,edges} of pairs) {
      const diff = q[i]*q[j]-ref[i]*ref[j]
      E += diff*g
      F += diff*h
      if ((q[i] === ref[i]) !== (q[j] === ref[j])) B += edges
    }
    maxDiff = Math.max(maxDiff,abs(E-F))
    if (mask === 255 || mask === 65280) {
      check(!B && abs(E)<1e-8 && abs(F)<1e-8)
    } else {
      check(B>0 && E>0.09093844*B && F>0.09093844*B)
      min = Math.min(min,E/B,F/B)
    }
  }
  check(count === 12870 && maxDiff < 1e-8)
  console.log('shear='+s+' placements='+count+' min_excess_per_edge_eV='+min.toFixed(8))
}
test(0)
test(1)
console.log('PASS')
