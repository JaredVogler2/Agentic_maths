"use strict";
// Sensitivity constants and three tilt tests. Node.js 18+ with no dependencies.
// This is a numeric cross-check. The inequalities used for the displacement
// estimate are proved separately in BRIDGE.md.
function check(ok) {
  if (!ok) throw Error("directional check failed");
}
const radii = [
  [40,   .69625, 2.78e-7],
  [135,  .20714, 7.15e-9],
  [320,  .13502, 8.26e-10],
  [625,  .06751, 1.08e-10],
  [1080, .03388, 1.81e-11]
];
for (const [sq, threshold] of [[4,2.025],[3,1.8975],[1,1.3275],[105,10]]) {
  check(.975*Math.sqrt(sq) + .002 < threshold);
  check(.975*Math.sqrt(sq+1) - .002 > threshold);
}
const coulomb = 1/.973**2 + 130*32/(3.8**2*31**2)
              + 52/7.8**2 * (2/3)*(16/9);
const buckingham = 17600/128 + 1050/1.94**7
                 + 26*(17600/16384 + 1050/3.89**7);
check(coulomb < 2.5 && buckingham < 200);
const lines = ["ions,grid_gap_eV,epsilon_A,retained_gap_eV"];
for (const [n, gap, eps] of radii) {
  check(eps<=.001 && 1600*n*(n-1)*eps<gap);
  lines.push([n, gap.toFixed(5), eps.toExponential(2), (gap/2).toFixed(6)].join(","));
}

// Oxygen basis directions are transverse to the local Ti-O bonds.
// Each phase alternates across exactly the axes marked by 1 in wave.
const sites = [[0,2,2], [2,0,2], [2,2,0], [0,0,0], [2,2,2]];
const spin = [[0,-1,0], [1,0,0], [0,0,0], [0,0,0], [0,0,0]];
const charges = [-2,-2,-2,2,4];
const bk = [[1388.77,.36262,175], [1952.39,.33685,19.22], [4590.7279,.261,0]];
const L = 7.8, pi = Math.PI, ke = 14.399645351950543;
const dot = (x,y) => x[0]*y[0]+x[1]*y[1]+x[2]*y[2];
const cosine = x => [1,0,-1,0][(x%4+4)%4];

// Positive power series for exp(z*z) erf(z). Truncate the small erfc tail
// beyond 6. This function is for the numerical experiment only.
function erfc(z) {
  if (z>6) return 0;
  let term=z, sum=z;
  for (let m=1; m<=160; ++m) {
    term *= 2*z*z/(2*m+1);
    sum += term;
  }
  return 1 - 2*Math.exp(-z*z)*sum/Math.sqrt(pi);
}

function curvature(wave, eta) {
  const alpha = eta/L;
  let direct=0, reciprocal=0, buck=0;
  for (let i=0; i<5; ++i) for (let j=0; j<5; ++j) {
    const weight=.5*charges[i]*charges[j]*ke;
    for (let shift=0; shift<8; ++shift) {
      const t=[shift>>2, (shift>>1)&1, shift&1];
      const sign=(-1)**dot(wave,t);
      const v=spin[j].map((z,k) => z*sign-spin[i][k]);
      const vv=dot(v,v);
      if (!vv) continue;
      // Minimum-image offset in quarter-cell units.
      const d=sites[j].map((z,k) => ((z-sites[i][k]+4*t[k]+12)%8-4)/2);
      for (let x=-2; x<=2; ++x) for (let y=-2; y<=2; ++y)
        for (let z=-2; z<=2; ++z) {
          const D=d.map((w,k) => w*1.95+L*[x,y,z][k]);
          const r=Math.sqrt(dot(D,D)), u=dot(D,v)**2/(r*r);
          const t0=alpha*r, E=Math.exp(-t0*t0);
          const P=erfc(t0)+2*t0*E/Math.sqrt(pi);
          direct+=weight*((3*u-vv)*P/r**3 + 4*alpha**3*E*u/Math.sqrt(pi));
          if (Math.min(i,j)<3 && r<=10) {
            const [A,rho,C]=bk[Math.max(0, Math.max(i,j)-2)];
            const T=A*Math.exp(-r/rho);
            buck+=.5*((T/rho**2-42*C/r**8)*u + (-T/rho+6*C/r**7)*(vv-u)/r);
          }
        }
      for (let x=-10; x<=10; ++x) for (let y=-10; y<=10; ++y)
        for (let z=-10; z<=10; ++z) {
          const k=[x,y,z], m=dot(k,k);
          if (!m) continue;
          reciprocal-=weight*4*pi/(L**3*m)*Math.exp(-m*(pi/eta)**2)
                      *cosine(dot(k,d))*dot(k,v)**2;
        }
    }
  }
  return [direct,reciprocal,buck,direct+reciprocal+buck];
}

lines.push("", "wave,alpha_L,direct,reciprocal,buckingham,total_per_formula_unit");
for (const wave of [[1,1,1],[1,1,0],[0,0,0]]) {
  const totals=[];
  for (const eta of [4,3.2]) {
    const record=curvature(wave,eta);
    lines.push([wave.join(""), eta, ...record.map(x => x.toFixed(8))].join(","));
    totals.push(record[3]);
  }
  check(totals[0]>0 && Math.abs(totals[0]-totals[1])<1e-8);
}
process.stdout.write(lines.join("\n")+"\n");
