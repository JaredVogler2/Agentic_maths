"use strict";
// Exact integer enclosures for the fixed SrTiO3 finite-grid certificates.
// Run node scripts/fixed_point.cjs from the problem directory.
function fixedPointAudit(read) {
  const requireTrue = (x,msg="check failed") => {if(!x) throw Error(msg);};
  const digits=48, S=10n**BigInt(digits);
  const floor=(x,d)=>x/d-(x%d<0n?1n:0n);
  const ceil=(x,d)=>-floor(-x,d);
  function decimal(raw) {
    const m=/^(-?)(\d+)(?:\.(\d+))?(?:[eE]([+-]?\d+))?$/.exec(raw);
    requireTrue(m);
    const n=BigInt(m[1]+m[2]+(m[3]||""));
    const e=digits+Number(m[4]||0)-(m[3]||"").length;
    requireTrue(e>=0 && e<100);
    const a=n*10n**BigInt(e);
    return [a,a];
  }
  function point(i) {const x=BigInt(i)*S;return [x,x];}
  const zero=point(0),one=point(1);
  const add=([a,b],[c,d])=>[a+c,b+d];
  const sub=([a,b],[c,d])=>[a-d,b-c];
  function scale([a,b],n) {
    n=BigInt(n);
    return n<0n?[b*n,a*n]:[a*n,b*n];
  }
  function over([a,b],n) {
    n=BigInt(n);
    requireTrue(n>0n);
    return [floor(a,n),ceil(b,n)];
  }
  function mul([a,b],[c,d]) {
    const ac=a*c,ad=a*d,bc=b*c,bd=b*d;
    const l=ac<bd?ac:bd,u=ac>bd?ac:bd;
    const p=ad<bc?ad:bc,q=ad>bc?ad:bc;
    return [floor(l<p?l:p,S),ceil(u>q?u:q,S)];
  }
  function inv([a,b]) {
    requireTrue(a>0n);
    return [S*S/b,ceil(S*S,a)];
  }
  function isqrt(y) {
    let x=y,step=(x+1n)/2n;
    while(step<x) {x=step;step=(x+y/x)/2n;}
    requireTrue(x*x<=y && (x+1n)*(x+1n)>y);
    return x;
  }
  function sqrt([a,b]) {
    return [isqrt(a*S),isqrt(b*S)+1n];
  }
  function atanInv(n) {
    let t=zero,den=BigInt(n);
    for(let i=0;i<48;i++) {
      const term=over(one,BigInt(2*i+1)*den);
      t=i%2?sub(t,term):add(t,term);
      den*=BigInt(n*n);
    }
    return add(t,[0n,over(one,97n*den)[1]]);
  }
  const pi=sub(scale(atanInv(5),16),scale(atanInv(239),4));
  function cos(x) {
    const xx=mul(x,x);
    let t=one,s=one;
    for(let i=1;i<=48;i++){
      t=over(mul(t,xx),2*i*(2*i-1));
      s=i%2?sub(s,t):add(s,t);
    }
    return add(s,[-t[1],t[1]]);
  }
  // degree-256 positive Taylor sum. Odd denominators give
  // sum_j (2x)^j / (2j+1)!!, the factor needed for erf(sqrt(x)).
  function series(x,odd) {
    requireTrue(x[0]>=0n && x[1]<=65n*S);
    let t=one,s=one;
    for(let j=1;j<=256;j++){
      t=over(mul(t,x),odd?2*j+1:j);
      if(odd)t=scale(t,2);
      s=add(s,t);
    }
    return [s[0],s[1]+t[1]];
  }
  const expMinus=x=>inv(series(x,false));
  const phi=[["1388.77","0.36262","175"],["1952.39","0.33685","19.22"],
             ["4590.7279","0.261","0"]].map(p=>p.map(decimal));
  const stride=decimal("0.975"),electric=decimal("14.399645351950543");
  const sq=x=>x[0]**2+x[1]**2+x[2]**2;
  const dot=(x,y)=>x[0]*y[0]+x[1]*y[1]+x[2]*y[2];
  const gvec=[-2,2,4];
  const show=n=> {
    const z=(n<0n?-n:n).toString().padStart(digits+1,"0");
    return (n<0n?"-":"")+z.slice(0,-digits)+"."+z.slice(-digits);
  };
  const output=[];
  for(let r=2;r<=6;r++) {
    const raw=read(r);
    // Preserve every numeric lexeme before parsing decimal multipliers.
    const cert=JSON.parse(raw.replace(/"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?/g,
      s=>s.startsWith('"')?s:'"'+s+'"'));
    requireTrue(cert.rep===String(r) && cert.version==="local-3");
    const g=4*r,b=r**3,L=scale(stride,g);
    const alpha=mul(decimal("3.2"),inv(L)),fac=scale(mul(alpha,inv(sqrt(pi))),2);
    const squareRatio=mul(mul(pi,pi),inv(decimal("10.24")));
    const recip0=inv(mul(pi,L));
    const C=Array.from({length:g},(_,i)=>cos(over(scale(pi,2*Math.min(i,g-i)),g)));
    const waves=[];
    for(let i=-10;i<=10;i++)for(let j=-10;j<=10;j++)for(let k=-10;k<=10;k++) {
      const v=[i,j,k],t=sq(v);
      if(!t)continue;
      if(!waves[t])waves[t]=[];
      waves[t].push(v);
    }
    const table=[];
    for(let t=1;t<waves.length;t++)if(waves[t]) {
      const x=scale(squareRatio,t);
      if(x[0]<=64n*S)table.push([waves[t],over(mul(recip0,expMinus(x)),t)]);
    }
    const radial=new Map();
    function radialData(t) {
      if(radial.has(t))return radial.get(t);
      const d=mul(stride,sqrt(point(t))),x=over(scale(decimal("10.24"),t),g*g);
      const a=x[0]>64n*S?zero:sub(inv(d),mul(fac,mul(expMinus(x),series(x,true))));
      const short=[zero,zero,zero];
      if(t*1521<=160000) {
        const d2=mul(d,d),d6=mul(mul(d2,d2),d2);
        for(let i=0;i<3;i++) {
          const [A,rho,H]=phi[i];
          short[i]=sub(mul(A,expMinus(mul(d,inv(rho)))),mul(H,inv(d6)));
        }
      }
      const ans=[a,...short];
      radial.set(t,ans);
      return ans;
    }
    function kernel(d) {
      const padding=10n**28n; // 1e-20 per Coulomb kernel
      const sums=[[-padding,padding],zero,zero,zero];
      if(!sq(d))sums[0]=sub(sums[0],fac);
      for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)for(let k=-3;k<=3;k++) {
        const t=(g*i+d[0])**2+(g*j+d[1])**2+(g*k+d[2])**2;
        if(!t || 256*t>64*25*g*g)continue;
        const data=radialData(t);
        for(let z=0;z<4;z++)sums[z]=add(sums[z],data[z]);
      }
      for(const [vectors,coef] of table) {
        let ct=zero;
        for(const v of vectors)ct=add(ct,C[(dot(d,v)%g+g)%g]);
        sums[0]=add(sums[0],mul(coef,ct));
      }
      return sums;
    }
    // Independently enumerate all displacements and group them by orbit.
    const D=[],orbits=new Map();
    for(let i=0;i<=g/2;i++)for(let j=i;j<=g/2;j++)for(let k=j;k<=g/2;k++){
      const d=[i,j,k];
      D.push(d);orbits.set(d.join(","),[]);
    }
    const fold=t=>Math.min(Math.abs(t)%g,g-Math.abs(t)%g);
    const shell=v=>v.map(fold).sort((x,y)=>x-y).join(",");
    for(let i=0;i<g;i++)for(let j=0;j<g;j++)for(let k=0;k<g;k++){
      const v=[i,j,k];
      orbits.get(shell(v)).push(v);
    }
    const size=D.map(d=>orbits.get(d.join(",")).length);
    const atoms=[[],[],[]];
    for(let i=0;i<g;i+=2)for(let j=0;j<g;j+=2)for(let k=0;k<g;k+=2){
      const v=[i,j,k],s=v.filter(z=>z%4===2).length;
      if(s!==1)atoms[[1,-1,0,2][s]].push(v);
    }
    const count=atoms.map(a=>a.length);
    requireTrue(count.join(",")===[3*b,b,b].join(","));
    const P=[[0,0],[0,1],[0,2],[1,1],[1,2],[2,2]];
    const W=D.map(()=>P.map(()=>zero));
    for(const [index,vec,u] of cert.cuts) {
      const h=Number(index)+1,weights=vec.map(decimal),amp=decimal(u);
      requireTrue(Number.isInteger(h) && h>0 && h<D.length && vec.length===3 && amp[0]>=0n);
      P.forEach(([i,j],p)=>{
        const a=scale(mul(amp,mul(weights[i],weights[j])),i===j?1:2);
        W[h][p]=add(W[h][p],a);
      });
    }
    const spectrum=D.map(d=>{
      const row=P.map(()=>zero);
      for(let h=1;h<D.length;h++){
        let total=zero;
        for(const v of orbits.get(D[h].join(",")))total=add(total,C[dot(d,v)%g]);
        const k=over(total,size[h]);
        for(let p=0;p<P.length;p++)row[p]=add(row[p],mul(W[h][p],k));
      }
      return row;
    });
    const endpoints=D.map(kernel);
    const q=orbits.get("0,0,4").length,m=4*b-2;
    const w=decimal(cert.packing),lambda=decimal(cert.penalty),nu=decimal(cert.boundary);
    requireTrue(w[0]>=0n && lambda[0]>=0n && nu[0]>=0n && cert.eq.length===6);
    const penalty=add(lambda,over(scale(nu,2*q),2*b*b-m));
    let bound=sub(sub(scale(penalty,m),scale(nu,(5*b-2)*q)),scale(w,6*b));
    let reference=zero;
    for(let p=0;p<P.length;p++){
      const [i,j]=P[p],mu=decimal(cert.eq[p]),n=count[i]*count[j];
      const counts=new Map();
      for(const x of atoms[i])for(const y of atoms[j]){
        const id=shell(x.map((v,k)=>v-y[k]));
        counts.set(id,(counts.get(id)||0)+1);
      }
      bound=add(bound,scale(mu,n));
      for(let h=0;h<D.length;h++){
        const d=D[h],t=sq(d),id=d.join(","),ref=counts.get(id)||0;
        let e=scale(mul(electric,endpoints[h][0]),gvec[i]*gvec[j]);
        if(i===0)e=add(e,endpoints[h][j+1]);
        if(i===j)e=over(e,2);
        reference=add(reference,scale(e,ref));
        let coeff=sub(sub(e,mu),spectrum[h][p]);
        if(!ref)coeff=sub(coeff,penalty);
        if(i===j && id==="0,0,4")coeff=add(coeff,nu);
        let pack=0;
        if(i===0 && j===2 && t>=3 && t<=5)pack=t===3?12:8;
        if(i===0 && j===0 && (t===5||t===6))pack=-2;
        if(i===2 && j===2 && (t===2||t===6))pack=t===2?-5:-4;
        coeff=add(coeff,over(scale(w,pack),8));
        if(h===0){
          requireTrue(ref===(i===j?count[i]:0));
          bound=add(bound,scale(coeff,ref));
        } else {
          // The three hard radii imply s>=5 (OO), s>=4 (OSr), s>=2 (OTi).
          const banned=i===0 && t<[5,4,2][j];
          const cap=banned?0:Math.min(n,size[h]*Math.min(count[i],count[j]));
          requireTrue(ref<=cap);
          const a=scale(coeff,cap);
          bound=add(bound,[a[0]<0n?a[0]:0n,a[1]<0n?a[1]:0n]);
        }
      }
    }
    const gap=sub(bound,reference);
    requireTrue(gap[0]>decimal(["0.69625","0.20714","0.13502","0.06751","0.03388"][r-2])[0]);
    output.push("side "+g+" upper reference eV "+show(reference[1]),
                "lower nontranslate eV "+show(bound[0]),
                "lower gap eV "+show(gap[0])+" PASS");
  }
  return output.join("\n")+"\n";
}

function packingAudit() {
  function insist(ok) {if(!ok)throw Error("local packing violated");}
  function cube(n) {
    return Array.from({length:n**3},(_,i)=>[Math.floor(i/(n*n)),Math.floor(i/n)%n,i%n]);
  }
  const data=[];
  const zero=[0,0,0];
  for(const g of [8,12,16,20,24]){
    function d2(a,b) {
      let t=0;
      for(let i=0;i<3;i++){
        const u=Math.abs(a[i]-b[i]);
        t+=Math.min(u,g-u)**2;
      }
      return t;
    }
    const all=cube(g), shell=all.filter(x=>[3,4,5].includes(d2(x,zero)));
    insist(shell.length===38);
    // For each half retain every internally legal 19-bit mask.
    function subsets(points) {
      const incompatible=points.map(x=>points.reduce((s,y,i)=>d2(x,y)<5?s|1<<i:s,0));
      const out=[];
      for(let bits=0;bits<2**points.length;bits++){
        let legal=true;
        for(let m=bits;m;m&=m-1){
          const i=31-Math.clz32(m&-m);
          if((m&(m-1))&incompatible[i]){legal=false;break;}
        }
        if(legal)out.push(points.filter((x,i)=>bits&(1<<i)));
      }
      return out;
    }
    const left=subsets(shell.slice(0,19)),right=subsets(shell.slice(19));
    function pairs(a,test) {
      let n=0;
      for(let i=0;i<a.length;i++)for(let j=0;j<i;j++)if(test(d2(a[i],a[j])))n++;
      return n;
    }
    let checked=0,tight=0;
    for(const a of left)for(const z of right){
      if(a.some(x=>z.some(y=>d2(x,y)<5)))continue;
      const oxygen=a.concat(z);
      const lhs=oxygen.reduce((t,x)=>t+(d2(x,zero)===3?6:4),0);
      const rhs=24+pairs(oxygen,t=>t===5||t===6);
      insist(lhs<=rhs);
      checked++;tight+=Number(lhs===rhs);
    }
    insist(checked===65994 && tight===1037);
    // Every orientation of each relevant displacement on the actual torus.
    let comparisons=0;
    for(const y of all) {
      const t=d2(zero,y);
      if(t!==2 && t!==5 && t!==6)continue;
      comparisons++;
      const common=shell.filter(x=>[3,4,5].includes(d2(x,y)));
      if(t===5){insist(common.length===2);continue;}
      if(t===6) {
        insist(common.length===8);
        for(let mask=0;mask<256;mask++) {
          const ti=common.filter((_,i)=>mask&(1<<i));
          insist(ti.length<=2+pairs(ti,s=>s===2||s===6));
        }
      }
      const peak=Math.max(...subsets(common).map(o=>pairs(o,s=>s===6)));
      insist(peak===(t===2?5:4));
    }
    insist(comparisons===60);
    data.push("side "+g+", subsets "+checked+", equalities "+tight+", oriented offsets "+comparisons+" PASS");
  }
  return data.join("\n")+"\n";
}

const fs=require("node:fs");
const read=r=>fs.readFileSync("results/local"+r+".json","utf8");
process.stdout.write(packingAudit());
process.stdout.write(fixedPointAudit(read));
for(const [name,edit] of [
  ["negative boundary",s=>s.replace(/"boundary": [0-9eE+.-]+/,'"boundary": -1')],
  ["negative packing",s=>s.replace(/"packing": [0-9eE+.-]+/,'"packing": -1')],
  ["no Fourier rows",s=>s.replace(/"cuts": \[\[.*\]\]/,'"cuts": []')]
]){
  let rejected=false;
  try {
    fixedPointAudit(r=>{
      if(r!==2)throw Error("control reached next grid");
      return edit(read(r));
    });
  } catch (e) {
    if(e.message!=="check failed")throw e;
    rejected=true;
  }
  if(!rejected)throw Error("accepted invalid certificate");
  process.stdout.write("side 8 control "+name+" rejected\n");
}
