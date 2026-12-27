"use strict";
// Node 18+. Independent checks of the five-color construction on generated trees.
const assert = require("node:assert/strict");
let seed=47687;
function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0; return seed%n;}
const stats={instances:0, padded:0, originalEdges:0, consecutive:0, blockedUpper:0,
    noSwitch:0, switchAA:0, switchBB:0, components:0, tight:0};
const ints=n=>Array.from({length:n},(_,i)=>i);
const total=a=>a.reduce((x,y)=>x+y,0);
const take=(a,n)=>{assert(n>=0&&a.length>=n);return a.slice(0,n);};
function check(par,k) {
  stats.instances++; stats.originalEdges+=par.length-1;
  const old=par.length;
  const kids=par.map(()=>[]);
  for(let u=1;u<par.length;u++)kids[par[u]].push(u);
  if(par.length<5*k+1)stats.padded++;
  let end=kids.findIndex(a=>!a.length);
  while(par.length<5*k+1) {
    kids[end].push(par.length);par.push(end);kids.push([]);end=par.length-1;
  }
  const w=kids.map(a=>a.length), P=ints(par.length).filter(i=>w[i]);
  assert(w[0]===1 && Math.max(...w)<=2 && total(w)===5*k);
  const adj=kids.map((a,u)=>[...a,par[u]].filter(v=>w[v]));
  const side=par.map(()=>0);
  for(const u of P)if(u)side[u]=1-side[par[u]];
  const group=x=>P.filter(u=>side[u]===x);
  const load=x=>total(group(x).map(u=>w[u]));
  const flip=u=>{side[u]=1-side[u];for(const v of kids[u])if(w[v])flip(v);};
  if(load(0)<load(1))flip(0);
  let root=-1,forced=-1;
  const delta=load(0)-3*k;
  if(delta>0){
    assert(3*delta<=k+1);
    const diff=w.map((a,u)=>side[u]?-a:a);
    for(const u of [...P].reverse()){
      if(diff[u]>=delta+1){root=u;break;}
      diff[par[u]]+=diff[u];
    }
    assert(root>0);
    forced=par[root];flip(root);
  }
  const A=group(0),B=group(1),b=load(1)-2*k,s=A.length-k;
  assert(b>=0 && b<k);
  const chosen=new Set();
  const ordinaryNbr=v=>adj[v].filter(y=>side[y]!==side[v]);
  // If the switched edge joins two A vertices, take a connected prefix of B.
  if(root>=0 && !side[root]){
    stats.switchAA++;
    const order=[];
    const descendants=v=>{
      if(side[v])order.push(v);
      for(const z of kids[v])if(w[z])descendants(z);
    };
    descendants(root);
    for(const u of take(order,b))chosen.add(u);
    chosen.add(forced);
  } else {
    if(root<0)stats.noSwitch++;else stats.switchBB++;
    if(root>=0)chosen.add(forced);
    const eligible=B.filter(u=>u!==root && u!==forced);
    const byDegree=d=>eligible.filter(u=>adj[u].length===d);
    const leaves=byDegree(1), two=byDegree(2), three=byDegree(3);
    const beta=b-(root>=0?1:0);
    const t=s+(root>=0?1-ordinaryNbr(forced).length:0);
    const r=beta-leaves.length;
    if(r<=t){
      for(const u of take([...leaves,...two,...three],beta))chosen.add(u);
    } else {
      stats.components++;
      for(const u of leaves)chosen.add(u);
      const seen=new Set(), comps=[];
      function explore(u,edges) {
        seen.add(u);
        for(const v of adj[u])if(v!==root&&v!==forced&&adj[v].length===2){
          const z=adj[v].find(y=>y!==u);
          if(!seen.has(z)){edges.push(v);explore(z,edges);}
        }
      }
      for(const u of A)if(!seen.has(u)){
        const edges=[];explore(u,edges);comps.push(edges);
      }
      assert(t*two.length>=r*comps.length);
      comps.sort((a,b)=>b.length-a.length);
      for(const u of take(comps.slice(0,t).flat(),r))chosen.add(u);
    }
  }
  const needed=k-chosen.size;
  const left=A.filter(u=>!chosen.has(u) && u!==root && adj[u].every(y=>!chosen.has(y)));
  if(needed===left.length)stats.tight++;
  for(const u of take(left,needed))chosen.add(u);
  assert(chosen.size===k && A.filter(u=>chosen.has(u)).length===k-b);
  for(const u of chosen)assert(!adj[u].some(y=>chosen.has(y)));
  const col=par.map(()=>0);
  for(const u of chosen)col[u===forced?root:kids[u][rnd(w[u])]]=5;
  for(let z=0;z<2;z++){
    const free=[];
    const base=2*z+1;
    for(const u of group(z)){
      const a=kids[u].filter(y=>!col[y]);
      if(a.length===2){col[a[0]]=base;col[a[1]]=base+1;}
      else if(a.length===1){
        const sib=u?kids[par[u]].find(y=>y!==u):undefined;
        if(chosen.has(u) && chosen.has(sib) && w[sib]===2){
          col[a[0]]=base+(u<sib?0:1);
        }else free.push(a[0]);
      }
    }
    assert(free.length%2===0);
    free.forEach((u,i)=>col[u]=base+i%2);
  }
  for(let c=1;c<=5;c++)assert(col.filter(x=>x===c).length===k);
  // Discard padding. Build the actual character states independently.
  const active=ints(old);
  const real=active.map(u=>kids[u].filter(v=>v<old));
  for(const u of active){
    let incident=real[u].map(v=>col[v]);if(u)incident.push(col[u]);
    assert(new Set(incident).size===incident.length);
  }
  const states=[null];
  for(let c=1;c<=5;c++){
    const ids=[0], masks=[0n];
    for(const u of active){
      if(u){
        ids[u]=(col[u]===c?masks.length:ids[par[u]]);
        if(ids[u]===masks.length)masks.push(0n);
      }
      if(real[u].length+(u?1:0)<3)masks[ids[u]]|=1n<<BigInt(u);
    }
    assert(masks.length<=k+1&&masks.every(x=>x!==0n));
    states.push(ids.map(id=>masks[id]));
  }
  for(const u of active)if(u&&par[u]){
    const v=par[u],g=par[v],e=states[col[v]],f=states[col[u]];
    assert((e[g]&f[v])!==0n&&(e[v]&f[v])!==0n&&(e[v]&f[u])!==0n);
    stats.consecutive++;
    if(col[v]===5&&real[g].some(z=>col[z]===col[u]))stats.blockedUpper++;
  }
}
function exhaust(k) {
const ways=[[null]];
function shapes(j) {
 if(ways[j])return ways[j]; const out=[];
 for(let l=0;l*2<=j-1;l++){
   const X=shapes(l),Y=shapes(j-1-l);
   for(let i=0;i<X.length;i++)for(let t=X===Y?i:0;t<Y.length;t++)out.push([X[i],Y[t]]);
 }
 return ways[j]=out;
}
for(const tree of shapes(5*k)) {
 const par=[-1];
 function insert(t,p) { if(t){const a=par.length;par.push(p);insert(t[0],a);insert(t[1],a);} }
 insert(tree,0);check(par,k);
}
}
if(process.argv[2]==="--rooted"){
  const k=Number(process.argv[3]);
  assert(k===3||k===4);
  exhaust(k);
  console.log(JSON.stringify(stats,null,2));
} else {
// A positive root with one internal child. Expand that child's branch.
function sample(k,slack,h,mode) {
  const par=[-1,0], slots=[1];
  function select(){return slots.splice(mode===0?0:mode===1?slots.length-1:rnd(slots.length),1)[0];}
  for(let i=0;i<h;i++){
    const u=select();
    for(let j=0;j<2;j++){slots.push(par.length);par.push(u);}
  }
  // Insert remaining units on uniformly chosen edges or on terminal branches.
  const count=5*k-slack-1-2*h;
  for(let i=0;i<count;i++){
    if(mode===2){
      const v=1+rnd(par.length-1);
      const p=par[v];par.splice(v,0,p);
      par[v+1]=v;
      for(let x=v+2;x<par.length;x++)if(par[x]>=v)par[x]++;
    }else{
      const v=select();slots.push(par.length);par.push(v);
    }
  }
  check(par,k);
}
// Skewed trees in which each expansion adds two A vertices and one B vertex.
function skew(k,mode) {
  const par=[-1,0],slots=[1,1];
  for(let step=0;step<(5*k-3)/6;step++){
    const v=slots.splice(mode===0?0:mode===1?slots.length-1:rnd(slots.length),1)[0];
    const b=par.length;par.push(v);
    for(let j=0;j<2;j++){slots.push(par.length,par.length);par.push(b);}
  }
  for(const v of slots)par.push(v);
  check(par,k);
}
for(const k of [...ints(23).map(i=>i+3),32,43,65,97]){
  for(const slack of [0,1,k-1]){
    const h=Math.floor((5*k-slack-1)/2);
    for(const x of [0,1,Math.floor(h/2),h-1,h,rnd(h+1),rnd(h+1)])
      for(const mode of [0,1,2,3])sample(k,slack,x,mode);
  }
}
for(let k=3;k<=99;k+=6)for(let i=0;i<70;i++)skew(k,Math.min(i,2));
console.log(JSON.stringify(stats,null,2));
}
