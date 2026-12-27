// Direct finite-cell Ewald check of the excess over the fully reversed ratio.
// Floating point diagnostic only. No sharp_exchange.cjs or theta functions.
"use strict";
const K=14.399645351950543, a=3.9, L=2*a, pi=Math.PI;
const verify=(b)=>{if(!b)throw Error("failed exchange check");};
function erfc(x){
  if(x>=9)return 0;
  const n=2048,h=(9-x)/n;
  let s=Math.exp(-x*x)+Math.exp(-81);
  for(let i=1;i<n;i++)s+=(i%2?4:2)*Math.exp(-((x+i*h)**2));
  return s*h*2/(3*Math.sqrt(pi));
}
// Offsets in units a/2. Sum the direct and reciprocal kernels of the cell.
function kernel(alpha,x,y,z){
  let g=(x||y||z)?0:-2*alpha/Math.sqrt(pi);
  for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)for(let k=-3;k<=3;k++){
    const r=L*Math.hypot(x/4+i,y/4+j,z/4+k);
    if(r>0)g+=erfc(alpha*r)/r;
  }
  for(let i=-14;i<=14;i++)for(let j=-14;j<=14;j++)for(let k=-14;k<=14;k++){
    const d=i*i+j*j+k*k;
    if(d)g+=Math.exp(-d*(pi/(L*alpha))**2)*Math.cos(pi*(i*x+j*y+k*z)/2)/(pi*L*d);
  }
  return K*g;
}
const site=Array.from({length:16},(_,i)=>[0,1,2].map(s=>2*((i>>s)&1)+(i>>3)));
const cells=Array.from({length:9},()=>[]);
for(let mask=0;mask<256;mask++){
  const subset=site.slice(0,8).map((_,i)=>i).filter(i=>(1<<i)&mask);
  cells[subset.length].push(subset);
}
function all(alpha){
  const cache=new Map();
  const G=site.map(u=>site.map(v=>{
    const key=u.map((x,i)=>Math.min(Math.abs(x-v[i]),4-Math.abs(x-v[i]))).sort();
    if(!cache.has(String(key)))cache.set(String(key),kernel(alpha,...key));
    return cache.get(String(key));
  }));
  function Q(left,right){
    const ids=left.concat(right.map(i=>8+i));
    let value=0;
    for(const u of ids)for(const v of ids)value+=((u^v)&8?-2:2)*G[u][v];
    return value;
  }
  const full=Q(cells[8][0],cells[8][0])/8,excess=[];
  for(let k=1;k<=8;k++){
    let low=Infinity,high=-Infinity,count=0;
    for(const l of cells[k])for(const r of cells[k]){
      const B=2*k*(8-k); // Each Sr site sees all eight Ti sites once.
      const diff=Q(l,r)-k*full;
      verify(k===8?Math.abs(diff)<1e-8:diff>0.09*B);
      low=Math.min(low,diff);high=Math.max(high,diff);
      count++;excess.push(diff);
    }
    console.log([alpha,k,count,2*k*(8-k),low.toFixed(6),high.toFixed(6)].join(","));
  }
  verify(excess.length===12869);
  return excess;
}
console.log("alpha,k,placements,boundary_edges,min_excess_eV,max_excess_eV");
const x=all(.55),y=all(.83);
verify(x.every((v,i)=>Math.abs(v-y[i])<1e-7));
