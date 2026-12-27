// Verify only the tree and the resulting taxon partitions, independently
// of the construction, its root, its edge colors and its lifting decisions.
"use strict";
function verify(edges,characters) {
  function check(b,m){if(!b)throw Error(m);}
  const G=new Map();
  for(const [x,y] of edges)for(const [u,v] of [[x,y],[y,x]]){
    if(!G.has(u))G.set(u,[]);
    G.get(u).push(v);
  }
  const leaf=u=>G.get(u).length===1;
  const taxa=[...G.keys()].filter(leaf);
  const bit=new Map(taxa.map((u,i)=>[u,1n<<BigInt(i)]));
  const all=(1n<<BigInt(taxa.length))-1n;
  const root=[...G.keys()].find(v=>!leaf(v)),parent=new Map(),order=[root];
  parent.set(root,null);
  for(const u of order)for(const v of G.get(u))if(!parent.has(v)){
    parent.set(v,u);order.push(v);
  }
  check(order.length===G.size&&edges.length+1===G.size,"tree");
  const sub=new Map(bit);
  for(const u of order.slice().reverse())if(u!==root){
    const p=parent.get(u);sub.set(p,(sub.get(p)||0n)|sub.get(u));
  }
  const inner=order.filter(x=>!leaf(x));
  const sides=new Map(inner.map(u=>[u,G.get(u).map(v=>
    parent.get(u)===v?all^sub.get(u):sub.get(v))]));
  const split=new Map(),loads=[];
  for(const parts of characters){
    loads.push(parts.length-1);
    let used=0n;
    const masks=parts.map(part=>{
      let state=0n;
      for(const x of part){
        const t=bit.get(x);check(t&&!(t&used),"taxa");used|=t;state|=t;
      }
      check(state!==0n,"empty state");
      return state;
    });
    check(used===all,"missing taxon");
    // The character span at a vertex must meet at least two arms.
    const at=new Map();
    for(const u of inner){
      const [a,b,c]=sides.get(u);check(G.get(u).length===3,"degree");
      for(const x of masks)if(((x&a)&&((x&b)||(x&c)))||((x&b)&&(x&c))){
        check(!at.has(u),"overlapping spans");at.set(u,x);
      }
      check(at.has(u),"uncovered vertex");
    }
    let changes=0;
    for(const u of inner)if(u!==root&&at.get(u)!==at.get(parent.get(u))){
      check(!split.has(u),"duplicate distinguished edge");
      const near=at.get(parent.get(u)),far=at.get(u);
      check(!(near&sub.get(u))&&!(far&~sub.get(u)),"state crosses cut");
      split.set(u,[near,far]);changes++;
    }
    check(changes===parts.length-1,"wrong number of changes");
  }
  check(split.size===taxa.length-3,"undistinguished edge");
  check(Math.max(...loads)-Math.min(...loads)<=1,"unequal loads");
  const links=[];
  for(const u of inner){
    const arms=G.get(u).filter(v=>!leaf(v)).map(v=>
      parent.get(u)===v?[split.get(u),0]:[split.get(v),1]);
    for(let i=0;i<arms.length;i++)for(let j=0;j<i;j++)links.push([...arms[i],...arms[j]]);
  }
  let more=true,passes=0;
  while(more){
    more=false;passes++;
    for(const [x,i,y,j] of links){
      if((x[i]&y[1-j])&&(y[j]&x[1-i])&&(x[1-i]&y[1-j])){
        const X=x[1-i]|y[j],Y=y[1-j]|x[i];
        if(X!==x[1-i]||Y!==y[1-j]){
          x[1-i]=X;y[1-j]=Y;more=true;
        }
      }
    }
  }
  for(const [u,[a,b]] of split){
    check(b===sub.get(u)&&a===(all^b),"incomplete split closure");
  }
  return passes;
}
module.exports=verify;
if(require.main===module){
  const {edges,characters}=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
  console.log("All internal splits verified in "+verify(edges,characters)+" passes.");
}
