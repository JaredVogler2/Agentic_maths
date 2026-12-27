"use strict";
const construct=require("./equitable.cjs");
const verify=require("./verify_equitable.cjs");
let seed=42063;
function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor((seed/4294967296)*n);}
// Grow the internal tree with h degree-three vertices, then subdivide
// edges until it has W internal edges. Attach taxa to reach degree three.
function sample(W,h,mode) {
  let edges=[[-1,-2]], tips=[-2],id=-2;
  for(let i=0;i<h;i++){
    const j=mode===0?0:mode===1?tips.length-1:rand(tips.length);
    const [x]=tips.splice(j,1);
    for(let t=0;t<2;t++){edges.push([x,--id]);tips.push(id);}
  }
  while(edges.length<W){
    const j=mode===0?0:rand(edges.length),[u,v]=edges[j];
    edges[j]=[u,--id];edges.push([id,v]);
  }
  let next=0;
  const d=new Map();
  for(const [u,v] of edges)for(const x of [u,v])d.set(x,(d.get(x)||0)+1);
  for(const [x,count] of d)for(let j=count;j<3;j++)edges.push([x,++next]);
  return edges;
}
const stats=new Map();
function trial(edges,params,kind){
  const a=construct({edges,...params});
  const actual=verify(edges,a.characters);
  if(2*a.n!==edges.length+3 || a.characters.length!==a.m ||
     (params.m!==undefined && a.m!==params.m) ||
     a.characters.some((c,i)=>c.length!==a.loads[i]+1))throw Error("size or load");
  if(params.r && (a.characters.some(c=>c.length>params.r) ||
    a.m!==Math.ceil((a.n-3)/(params.r-1))))throw Error("state bound");
  const k=kind+(a.removedCherryParents.length?"_lift":"_direct");
  if(!stats.has(k))stats.set(k,[0,0,0,0]);
  const t=stats.get(k); t[0]++;t[1]+=a.n-3;
  t[2]=Math.max(t[2],a.n);t[3]=Math.max(t[3],actual);
}
for(let W=4;W<36;W++)for(let h=0;2*h<W;h++)for(let m=4;m<=W;m++)
  trial(sample(W,h,2),{m},"sizes");
// Several topologies at and around the four/five/six-character boundaries.
for(const r of [4,5,6,7,8,9,10,12,13,17,20,25,31,50,75,100]){
  const k=r-1;
  for(const W of [3*k+1,4*k-1,4*k,4*k+1,5*k,5*k+1,6*k]){
    const a=Math.floor((W-1)/2);
    for(const h of [0,Math.floor(a/2),a])for(let mode=0;mode<3;mode++)
      trial(sample(W,h,mode),{r},"threshold");
  }
}
// Every binary shape below a designated cherry through 18 taxa at r=4.
const shapes=[[null]];
function build(k){
  if(shapes[k])return shapes[k];
  const out=[];
  for(let i=0;2*i<=k-1;i++){
    const A=build(i), B=build(k-i-1);
    for(let j=0;j<A.length;j++)for(let l=A===B?j:0;l<B.length;l++)out.push([A[j],B[l]]);
  }
  shapes[k]=out;return out;
}
function rooted(tree){
  let taxon=2,inner=-1;
  const edges=[[-1,1],[-1,2]];
  function visit(t,p){
    if(!t){edges.push([p,++taxon]);return;}
    const u=--inner;edges.push([p,u]);
    visit(t[0],u);visit(t[1],u);
  }
  visit(tree,-1);return edges;
}
for(let W=10;W<=15;W++){
  const all=build(W);
  if(all.length!==[207,451,983,2179,4850,10905][W-10])throw Error("shape count");
  for(const tree of all)trial(rooted(tree),{r:4},"rooted_n"+(W+3));
}
let controls=0;
function reject(f){
  try{f();}catch{controls++;return;}
  throw Error("negative control accepted");
}
const test=sample(12,5,1),x=construct({r:4,edges:test});
reject(()=>construct({r:5,edges:test}));
reject(()=>construct({m:3,edges:test}));
reject(()=>construct({m:4,r:4,edges:test}));
reject(()=>construct({m:4,edges:test.slice(1)}));
reject(()=>verify(test,x.characters.slice(1)));
reject(()=>verify(test,[x.characters[0],...x.characters]));
const damaged=JSON.parse(JSON.stringify(x.characters));
damaged[0][1].push(damaged[0][0][0]);
reject(()=>verify(test,damaged));
console.log("group,trials,internal_edges,max_taxa,max_closure_passes");
for(const [k,a] of stats)console.log([k,...a].join(","));
console.log("rejected_controls,"+controls+",,,");
