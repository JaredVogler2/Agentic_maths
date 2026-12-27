function check(parents) {
  const report = ["parent vertices,flip subsets,strictly stronger bounds,certificates checked"];
  function requireTrue(x) { if (!x) throw new Error("Witness check failed"); }
  const side = (u,v) => u + "," + v;
  for (const {N,faces,edges} of parents) {
    const adj = Array.from({length:N}, () => new Set()), arcs = new Map();
    faces.forEach((f,i) => f.forEach((v,t) => {
      const w = f[(t+1)%f.length];
      requireTrue(!arcs.has(side(v,w)));
      arcs.set(side(v,w),i+N);
      adj[v].add(w);
    }));
    requireTrue(adj.every(ns => ns.size===3));
    // Choose a low-degree vertex first, backtracking when necessary.
    function choose(pool,need) {
      if (need===0) return [];
      if (pool.length<need) return null;
      let u,degree=4;
      for (const v of pool) {
        const d=pool.filter(w => adj[v].has(w)).length;
        if (d<degree) {u=v; degree=d;}
      }
      const rest=pool.filter(w => w!==u);
      const next=choose(rest.filter(w => !adj[u].has(w)),need-1);
      return next===null ? choose(rest,need) : [u,...next];
    }
    let checked=0, stronger=0;
    for (let mask=1; mask<(1<<edges.length); ++mask) {
      const touched=new Set(), flipped=new Set();
      edges.forEach(([u,v],i) => {
        if (!(mask&(1<<i))) return;
        const x=arcs.get(side(u,v)), y=arcs.get(side(v,u));
        requireTrue(faces[x-N].length===5 && faces[y-N].length===5);
        for (const w of [u,v,x,y]) {requireTrue(!touched.has(w)); touched.add(w);}
        flipped.add(side(Math.min(u,v),Math.max(u,v)));
      });
      const pool=adj.map((_,i) => i).filter(i => !touched.has(i));
      const bound=Math.ceil(3*pool.length/8);
      if (bound>Math.ceil(pool.length/3)) ++stronger;
      const chosen=choose(pool,bound);
      requireTrue(chosen && chosen.length===bound);
      // Each matched dual edge consists of two triangles sharing the marked side.
      const pairs=[];
      adj.forEach((neighbors,u) => {for (const v of neighbors) if (u<v) {
        const x=arcs.get(side(u,v)), y=arcs.get(side(v,u));
        pairs.push(flipped.has(side(u,v)) ? [[u,x,y],[v,x,y]] : [[u,v,x],[u,v,y]]);
      }});
      const triangles=pairs.flat(), covered=new Set();
      requireTrue(triangles.length===3*N);
      for (const v of chosen) {
        const ring=triangles.filter(t => t.includes(v));
        requireTrue(ring.length===6);
        for (const t of ring) {
          requireTrue(!covered.has(t)); covered.add(t);
          requireTrue(ring.filter(s => s!==t && t.filter(w => s.includes(w)).length===2).length===2);
        }
      }
      requireTrue(pairs.every(([a,b]) => covered.has(a)===covered.has(b)));
      requireTrue(covered.size===6*bound);
      if (3*N>=90) requireTrue(bound>=Math.ceil((3*N-20)/10));
      ++checked;
    }
    report.push([N,(1<<edges.length)-1,stronger,checked].join(","));
  }
  return report.join("\n")+"\n";
}

const fs = require("node:fs");
const path = require("node:path");
const parents = JSON.parse(fs.readFileSync(path.join(__dirname,"../results/flip_inputs.json"),"utf8"));
process.stdout.write(check(parents));
