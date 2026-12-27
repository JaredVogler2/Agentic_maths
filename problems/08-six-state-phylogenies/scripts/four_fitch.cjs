// Independent falsification test for the two-pair construction.
// Generate all labelled binary competitors by recursive bipartition at
// taxon 0. Use the Fitch score, avoiding split propagation and witnesses.
"use strict";
function verify(n) {
  function expect(x){if(!x)throw Error("check failed at n="+n);}
  const shapes=[[],["L"]];
  for(let i=2;i<=n-2;i++){
    const row=[];
    for(let j=1;2*j<=i;j++)for(const a of shapes[j])for(const b of shapes[i-j]){
      if(2*j<i || a<=b)row.push("("+a+b+")");
    }
    shapes.push(row);
  }
  const parts=new Map(), tests=[], balanced=[], controls=[];
  let traversals=0;
  for(const shape of shapes[n-2]){
    const parents=[-1], children=[[]], attached=[[0,1]];
    let pos=0,taxon=2;
    function read(p) {
      if(shape[pos++]==="L"){attached[p].push(taxon++);return;}
      const v=parents.length;
      parents.push(p);children.push([]);attached.push([]);children[p].push(v);
      read(v);read(v);expect(shape[pos++]===")");
    }
    read(0);
    const W=n-3;
    expect(parents.length===W+1 && taxon===n && pos===shape.length);
    function partition(cuts) {
      const m=new Int32Array(n), component=[0];let score=0;
      for(let v=0;v<=W;v++){
        if(v)component[v]=cuts[v]?++score:component[parents[v]];
        for(const i of attached[v])m[i]=1<<component[v];
      }
      const key=m.join(",");
      if(!parts.has(key))parts.set(key,{m,score,id:parts.size});
      return parts.get(key).id;
    }
    // Deleting a single binary split leaves an unresolved four-way
    // vertex and therefore exactly three distinct binary resolutions.
    controls.push(Array.from({length:W-1},(_,j)=>partition(parents.map((_,v)=>v===j+1))));
    const color=[-1,0];
    function extend(v) {
      if(v>W){
        traversals++;
        const loads=[0,0,0,0], local=[];
        for(let c=0;c<4;c++){
          const cuts=color.map(x=>x===c);
          loads[c]=cuts.filter(Boolean).length;
          if(loads[c])local.push(partition(cuts));
        }
        const even=Math.max(...loads)-Math.min(...loads)<=1;
        balanced.push(even);
        tests.push(local);return;
      }
      if(parents.length<=1)return;
      for(let c=0;c<4;c++){
        const p=parents[v];
        if(c===color[p])continue;
        const brother=children[p][0];
        if(brother!==v && (color[brother]>>1)===(c>>1))continue;
        color[v]=c;extend(v+1);
      }
    }
    const before=balanced.length;
    extend(2);
    expect(balanced.slice(before).some(Boolean));
  }
  const pList=[...parts.values()],pass=new Uint8Array(pList.length);
  const memo=[];
  // A non-leaf tree is a pair of two subtrees. Every unordered
  // partition occurs once by requiring the least leaf to be in A.
  function roots(mask){
    if(memo[mask])return memo[mask];
    if(!(mask&(mask-1)))return [31-Math.clz32(mask)];
    const out=[];
    split(mask,(x,y)=>out.push([x,y]));
    return memo[mask]=out;
  }
  function split(mask,fn){
    const bit=mask&-mask;
    for(let a=(mask-1)&mask;a;a=(a-1)&mask)if(a&bit){
      const right=roots(mask^a);
      for(const x of roots(a))for(const y of right)fn(x,y);
    }
  }
  const left=new Uint8Array(2*n),right=new Uint8Array(2*n);
  const tally=new Uint32Array(tests.length),neg=new Uint32Array(controls.length);
  let next=0,competitors=0;
  function flatten(t){
    if(typeof t==="number")return t;
    const a=flatten(t[0]),b=flatten(t[1]);
    left[next]=a;right[next]=b;return next++;
  }
  const active=new Uint32Array(2*n);
  function record(x,y){
    competitors++;next=n;
    const a=flatten(x),b=flatten(y);
    left[next]=a;right[next]=b;next++;
    // Last Fitch merge places taxon 0 on its incident edge.
    left[next]=0;right[next]=next-1;next++;
    expect(next===2*n-1);
    for(const part of pList){
      active.set(part.m);
      let changes=0;
      for(let v=n;v<next;v++){
        const l=active[left[v]],r=active[right[v]],s=l&r;
        if(!s)changes++;
        active[v]=s||(l|r);
      }
      expect(changes>=part.score);
      pass[part.id]=+(changes===part.score);
    }
    for(let i=0;i<tests.length;i++){
      const t=tests[i];let ok=true;
      for(let j=0;j<t.length;j++)if(!pass[t[j]]){ok=false;break;}
      if(ok)tally[i]++;
    }
    for(let i=0;i<controls.length;i++){
      const t=controls[i];let ok=true;
      for(let j=0;j<t.length;j++)if(!pass[t[j]]){ok=false;break;}
      if(ok)neg[i]++;
    }
  }
  split((1<<n)-2,record);
  let total=1;for(let j=3;j<=2*n-5;j+=2)total*=j;
  expect(competitors===total);
  expect(tally.every(x=>x===1)&&neg.every(x=>x===3));
  return [n,shapes[n-2].length,traversals,balanced.filter(Boolean).length,
          parts.size,total,neg.length].join(",");
}
console.log("leaves,rooted_shapes,colorings,balanced_colorings,cached_partitions,labelled_competitors,controls");
for(let n=4;n<=9;n++)console.log(verify(n));
