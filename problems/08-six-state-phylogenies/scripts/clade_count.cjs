// Independent competitor count. Only construct() supplies the systems under test.
// Run with Node.js in the problem directory. See CLADE_CHECK.md.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const construct = require("./equitable.cjs");

function adjacency(edges) {
  const g = new Map();
  for (const [x,y] of edges) for (const [u,v] of [[x,y],[y,x]]) {
    if (!g.has(u)) g.set(u,[]);
    g.get(u).push(v);
  }
  return g;
}

// Anchor at taxon n. Test each edge by counting states on both sides.
// The input tree plays no role in the counting recurrence.
function count(n, characters, source) {
  assert(n>=3 && n<=22);
  const full = (1<<n)-1, top = (1<<(n-1))-1;
  const states = characters.map(parts => {
    let seen=0;
    const masks=parts.map(block => {
      let mask=0;
      assert(block.length>0);
      for(const x of block) {
        assert(Number.isInteger(x) && x>=1 && x<=n);
        const bit=1<<(x-1);
        assert.equal(seen & bit,0);
        seen |= bit; mask |= bit;
      }
      return mask;
    });
    assert.equal(seen,full);
    return masks.sort((a,b)=>a-b);
  });
  assert.equal(new Set(states.map(s=>s.join(","))).size,states.length);
  function allowed(A) {
    for (const chi of states) {
      let crossed=false;
      for (const mask of chi) {
        const inside=A&mask;
        if (inside && inside!==mask) {
          if (crossed) return false;
          crossed=true;
        }
      }
    }
    return true;
  }
  if (source) {
    const adj=adjacency(source);
    assert.equal(adj.size,2*n-2);
    assert.equal(source.length,adj.size-1);
    const seen=new Set([n]);
    function inspect(x,p) {
      assert(!seen.has(x)); seen.add(x);
      const children=adj.get(x).filter(z=>z!==p);
      if (!children.length) {assert(x>0 && x<n);return 1<<(x-1);}
      assert(x<0 && children.length===2);
      const out=inspect(children[0],x)|inspect(children[1],x);
      assert(allowed(out));
      return out;
    }
    assert.equal(adj.get(n).length,1);
    assert.equal(inspect(adj.get(n)[0],n),top);
    assert.equal(seen.size,adj.size);
  }
  const ways=new Map();
  for (let A=1; A<=top; ++A) {
    const bit=A&-A;
    if (A===bit) {ways.set(A,1n);continue;}
    if (!allowed(A)) continue;
    let total=0n;
    // B excludes the distinguished bit. Each unordered split occurs once.
    for(let B=A^bit; B; B=(B-1)&(A^bit)) {
      const u=ways.get(B);
      if (u) total+=u*(ways.get(A^B)||0n);
    }
    if (total) ways.set(A,total);
  }
  return ways.get(top)||0n;
}

// Generate free binary shapes by inserting a leaf on every edge and
// deduplicating via the least parenthesized code over all vertex roots.
function shape(edges) {
  const g=adjacency(edges);
  function enc(v,p) {
    return "("+g.get(v).filter(w=>w!==p).map(w=>enc(w,v)).sort().join("")+")";
  }
  return [...g.keys()].map(v=>enc(v,null)).sort()[0];
}
function grow(trees,n) {
  const next=new Map(),v=2-n;
  for (const edges of trees) for (let i=0;i<edges.length;i++) {
    const [a,b]=edges[i],e=edges.slice();
    e.splice(i,1,[a,v],[v,b],[v,n]);
    next.set(shape(e),e);
  }
  return [...next.values()];
}
function test(edges,n,m) {
  const t=construct({edges,m}),q=Math.floor((n-3)/m),s=(n-3)%m;
  const loads=t.characters.map(c=>c.length-1).sort((a,b)=>a-b);
  assert.deepEqual(loads,Array.from({length:m},(_,i)=>q+Number(i>=m-s)));
  assert.equal(count(n,t.characters,edges),1n);
  return Number(t.removedCherryParents.length>0);
}

let expected=1n;
for (let n=3;n<=12;n++) {
  expected*=BigInt(2*n-5);
  assert.equal(count(n,[]),expected);
}
const split=(a,b)=>[[a,b],[1,2,3,4].filter(x=>x!==a && x!==b)];
assert.equal(count(4,[split(1,2)]),1n);
assert.equal(count(4,[split(1,2),split(1,3)]),0n);
console.log("controls: unrestricted n=3..12, quartet, incompatible quartets passed");
let trees=[[[1,-1],[2,-1],[3,-1]]],cases=0,lifts=0;
console.log("taxa free_shapes systems lifted");
for(let n=4;n<=14;n++) {
  trees=grow(trees,n);
  if(n<7) continue;
  assert.equal(trees.length,[2,4,6,11,18,37,66,135][n-7]);
  let used=0;
  for(const edges of trees) for(let m=4;m<=n-3;m++) used+=test(edges,n,m);
  const k=trees.length*(n-6);
  cases+=k;lifts+=used;
  console.log(n,trees.length,k,used);
}
console.log("unique systems tested",cases,"including lifts",lifts);
for (const r of [5,4]) {
  const t=JSON.parse(fs.readFileSync("results/equitable_18_r"+r+".json","utf8"));
  assert.equal(count(18,t.characters,t.edges),1n);
  console.log("figure 2, m =",t.m,"realizations 1");
  const weaker=t.characters.map((_,i)=>count(18,t.characters.filter((_,j)=>j!==i)));
  assert(weaker.every(x=>x>1n));
  console.log("after omitting each character in file order",weaker.join(" "));
}
// Replace every taxon of an eleven-leaf tree by a cherry. This forces
// H=9, W=19, m=5, q=3, s=4, so every reduced color has load 4.
let tree=[[1,-1],[2,-1],[3,-1]];
for (let n=4;n<=11;n++) tree=grow([tree],n)[0];
const big=tree.map(e=>e.map(i=>i>0?-10-i:i));
for(let i=1;i<=11;i++)big.push([-10-i,2*i-1],[-10-i,2*i]);
assert.equal(test(big,22,5),1);
console.log("n=22, m=5, s=m-1 reduction, realizations 1");
