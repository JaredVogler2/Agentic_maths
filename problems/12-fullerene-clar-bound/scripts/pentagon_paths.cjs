// Run under Node. The main check compares two different optimization problems.
function check(parents) {
  const out = ["parent,flips,matchings,min_p,max_p,max_transversal_search_nodes"];
  const ok = b => { if (!b) throw Error("Check failed"); };
  const edge = (x,y) => x<y ? x+","+y : y+","+x;
  for (const {N,faces,edges} of parents) {
    const n = N+faces.length, arcs = new Map();
    const ids = Array.from({length:n},(_,i)=>i);
    for (const [i,f] of faces.entries()) f.forEach((x,j)=>{
      const y = f[(j+1)%f.length];
      ok(!arcs.has(x+","+y));
      arcs.set(x+","+y,N+i);
    });
    const stats = Array.from({length:edges.length+1},()=>[]);
    for (let mask=0; mask<(1<<edges.length); mask++) {
      const flipped = new Set(edges.filter((_,i)=>mask&(1<<i)).map(e=>edge(...e)));
      const marked = new Set(), tri = [], sides = new Map();
      const adj = ids.map(()=>new Set());
      for (const [key,x] of arcs) {
        const [u,v] = key.split(",").map(Number);
        if (u>v) continue;
        const y = arcs.get(v+","+u);
        ok(Number.isInteger(y));
        if (flipped.has(key)) {
          marked.add(edge(x,y));
          tri.push([x,y,u],[x,y,v]);
        } else {
          marked.add(key);
          tri.push([u,v,x],[u,v,y]);
        }
      }
      tri.forEach((t,i)=>t.forEach((x,j)=>{
        const y = t[(j+1)%3], e = edge(x,y);
        adj[x].add(y); adj[y].add(x);
        if (!sides.has(e)) sides.set(e,[]);
        sides.get(e).push(i);
      }));
      ok(tri.length===3*N && [...sides.values()].every(v=>v.length===2));
      const pent = ids.filter(i=>adj[i].size===5);
      ok(pent.length===12 && adj.every(s=>[5,6].includes(s.size)));
      const alternating = x=>adj[x].size===6 &&
        [...adj[x]].filter(y=>marked.has(edge(x,y))).length===3;
      // Change the perfect matching twice, to test beyond the prescribed one.
      for (let round=0; round<3; round++) {
        const A = ids.filter(alternating), active = new Set(A);
        const pairs = [...marked].map(e=>sides.get(e));
        ok(pairs.flat().length===3*N && new Set(pairs.flat()).size===3*N);
        if (!round) ok(A.length===N-2*flipped.size);
        const J = adj.map(s=>[...s].filter(x=>active.has(x)));
        // Dijkstra on the full triangulation, with cost paid on entry.
        const paths = pent.map(s=>{
          const dist = ids.map(()=>Infinity), prev = ids.map(()=>-1);
          const pool = new Set(ids);
          dist[s]=0;
          while (pool.size) {
            let v;
            for (const x of pool) if (v===undefined || dist[x]<dist[v]) v=x;
            pool.delete(v);
            for (const w of adj[v]) {
              const d = dist[v]+Number(active.has(w));
              if (d<dist[w]) {dist[w]=d; prev[w]=v;}
            }
          }
          return pent.map(t=>{
            const path=[];
            for (let x=t; x!==-1; x=prev[x]) path.push(x);
            ok(path.at(-1)===s);
            return {path,cost:dist[t]};
          });
        });
        const memo = new Map([[0,{p:0,walks:[]}]]);
        function mate(bits) {
          if (memo.has(bits)) return memo.get(bits);
          const i = 31-Math.clz32(bits);
          let best = {p:Infinity};
          for (let j=0; j<i; j++) if (bits&(1<<j)) {
            const tail = mate(bits^(1<<i)^(1<<j));
            const {path,cost} = paths[i][j];
            if (tail.p+cost<best.p) best={p:tail.p+cost,walks:[...tail.walks,path]};
          }
          memo.set(bits,best);
          return best;
        }
        const {p,walks} = mate(4095);
        const used = walks.flat().filter(x=>active.has(x));
        ok(walks.length===6 && used.length===p && new Set(used).size===p);
        // Independent graph search. A valid deletion set must hit any odd cycle.
        function color(banned) {
          const depth = new Map(), parent = [];
          for (const s of A) if (!banned.has(s) && !depth.has(s)) {
            const queue=[s];
            depth.set(s,0);
            for (const x of queue) for (const y of J[x]) if (!banned.has(y)) {
              if (!depth.has(y)) {
                depth.set(y,depth.get(x)+1); parent[y]=x; queue.push(y);
              } else if (depth.get(x)===depth.get(y)) {
                const odd=[];
                let u=x,v=y;
                while (u!==v) {odd.push(u,v); u=parent[u]; v=parent[v];}
                odd.push(u);
                return {odd};
              }
            }
          }
          const classes = [[],[]];
          for (const [v,d] of depth) classes[d%2].push(v);
          return {classes};
        }
        const {classes} = color(new Set(used));
        ok(classes && classes.flat().length===A.length-p);
        const chosen = classes[0].length>classes[1].length ? classes[0] : classes[1];
        const gone = new Set();
        for (const x of chosen) tri.forEach((t,i)=>{
          if (t.includes(x)) {ok(!gone.has(i)); gone.add(i);}
        });
        ok(gone.size===6*chosen.length && chosen.length>=Math.ceil((A.length-p)/2));
        ok(pairs.every(([x,y])=>gone.has(x)===gone.has(y)));
        let nodes=0;
        function feasible(banned,left) {
          nodes++;
          const {odd} = color(banned);
          if (!odd) return true;
          if (!left) return false;
          return odd.some(x=>feasible(new Set([...banned,x]),left-1));
        }
        // The paths witness feasibility at p. Rule out every smaller transversal.
        if (p) ok(!feasible(new Set(),p-1));
        if (!round && flipped.size===6) ok(p===0);
        stats[flipped.size].push({p,nodes});
        if (round<2) {
          const x=A[(mask+round*17)%A.length];
          for (const y of adj[x]) {
            const e=edge(x,y);
            if (!marked.delete(e)) marked.add(e);
          }
        }
      }
    }
    stats.forEach((rows,k)=>{
      const values=rows.map(r=>r.p);
      out.push([N,k,rows.length,Math.min(...values),Math.max(...values),
                Math.max(...rows.map(r=>r.nodes))].join(","));
    });
  }
  return out.join("\n")+"\n";
}

const fs = require("node:fs");
const path = require("node:path");
const parents = JSON.parse(fs.readFileSync(path.join(__dirname,"../results/flip_inputs.json"),"utf8"));
process.stdout.write(check(parents));
