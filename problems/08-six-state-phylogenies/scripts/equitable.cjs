// Equitable defining characters for unrooted binary phylogenies.
// Use m for a requested collection size, or r for a state cap.
"use strict";
function construct({m,r,edges}) {
  function need(test,reason){if(!test)throw Error(reason);}
  need((m===undefined)!==(r===undefined),"supply exactly one of m and r");
  need(Array.isArray(edges)&&edges.length,"empty edge list");
  const adj=new Map();
  function link(u,v){
    if(!adj.has(u))adj.set(u,[]);
    const a=adj.get(u);
    need(a.length<3&&!a.includes(v),"duplicate edge or excessive degree");
    a.push(v);
  }
  for(const pair of edges){
    need(Array.isArray(pair)&&pair.length===2&&pair.every(Number.isSafeInteger)
      &&pair[0]!==pair[1],"invalid edge");
    link(pair[0],pair[1]);link(pair[1],pair[0]);
  }
  const vertices=[...adj.keys()], leaf=v=>adj.get(v).length===1;
  const seen=new Set([vertices[0]]);
  for(const u of seen)for(const v of adj.get(u))seen.add(v);
  need(seen.size===vertices.length && edges.length===vertices.length-1,"not a tree");
  need(vertices.every(v=>leaf(v)||adj.get(v).length===3),"tree must be binary");
  const taxa=vertices.filter(leaf).sort((a,b)=>a-b);
  const W=taxa.length-3;
  if(r!==undefined){
    need(Number.isSafeInteger(r)&&r>=4&&taxa.length>=3*r+1,"outside threshold theorem");
    m=Math.ceil(W/(r-1));
  }
  need(Number.isSafeInteger(m)&&4<=m&&m<=W,"require 4 <= m <= n-3");
  const q=Math.floor(W/m),s=W%m,a=Math.floor(m/2);
  const inner=vertices.filter(v=>!leaf(v)),tree=new Map();
  for(const u of inner)tree.set(u,adj.get(u).filter(v=>!leaf(v)));
  const H=inner.filter(v=>tree.get(v).length===3).length;
  const cuts=new Map(),key=(u,v)=>u<v?u+","+v:v+","+u;
  function cut(u,v,c){
    need(!cuts.has(key(u,v)),"edge assigned twice");cuts.set(key(u,v),c);
  }
  const removed=new Set(),occupied=new Set();
  let target=a*q+Math.floor(s/2);
  if(H>target){
    need(m%2===1&&m>=5,"unexpected lift");
    for(const u of inner){
      if(tree.get(u).length!==1)continue;
      const v=tree.get(u)[0];
      if(occupied.has(v))continue;
      removed.add(u);occupied.add(v);cut(u,v,m-1);
      if(removed.size===q)break;
    }
    need(removed.size===q,"insufficient separated cherries");
    // The reduced tree keeps a representative taxon at each attachment.
    // Record the q deleted stems in the last character on the full tree.
    for(const u of removed){
      const v=tree.get(u)[0];
      tree.set(v,tree.get(v).filter(w=>w!==u));tree.delete(u);
    }
    target=Math.floor((W-q)/2);
  }
  const count=m-Number(removed.size>0),width=[a,count-a];
  const root=[...tree.keys()].find(v=>tree.get(v).length===1);
  const order=[root],parent=new Map(),kids=new Map();
  for(const u of order){
    const next=tree.get(u).filter(v=>v!==parent.get(u));kids.set(u,next);
    for(const v of next){order.push(v);parent.set(v,u);}
  }
  const forks=order.filter(v=>kids.get(v).length===2).length;
  const family=new Map();
  let singles=target-forks;
  need(singles>=0&&singles<=order.length-1-2*forks,"excess single count");
  for(const u of order){
    const children=kids.get(u);
    if(children.length===2){
      family.set(children[0],0);family.set(children[1],1);
    }else if(children.length===1){
      family.set(children[0],singles>0?0:1);
      if(singles>0)singles--;
    }
  }
  const pos=[0,0];
  for(const v of order.slice(1)){
    const i=family.get(v);
    if(family.get(parent.get(v))===i)continue; // not the beginning of a path
    for(let w=v;w!==undefined;w=kids.get(w).find(z=>family.get(z)===i)){
      cut(parent.get(w),w,(i===0?0:a)+(pos[i]++%width[i]));
    }
  }
  need(cuts.size===W && pos[0]===target,"incomplete edge assignment");
  const loads=Array(m).fill(0);
  for(const c of cuts.values())loads[c]++;
  need(loads.every(t=>q<=t&&t<=q+1),"unbalanced color loads");
  const characters=loads.map((load,color)=>{
    const state=new Map([[root,0]]);
    let next=0;
    for(const u of state.keys()){
      for(const v of adj.get(u))if(!state.has(v)){
        state.set(v,cuts.get(key(u,v))===color?++next:state.get(u));
      }
    }
    const parts=Array.from({length:load+1},()=>[]);
    for(const x of taxa)parts[state.get(x)].push(x);
    need(parts.every(row=>row.length),"empty state");
    if(r!==undefined)need(parts.length<=r,"state limit");
    return parts;
  });
  return {n:taxa.length,m,edges,root,removedCherryParents:[...removed],loads,characters};
}
module.exports=construct;
if(require.main===module){
  const input=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
  process.stdout.write(JSON.stringify(construct(input),null,2)+"\n");
}
