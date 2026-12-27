function run() {
  const out=["layers,parent,contractions,vertices,guarantee,chosen,target"];
  const ok = b=>{ if (!b) throw Error("Check failed"); };
  const edge = (u,v)=>u<v ? u+","+v : v+","+u;
  const five=[0,1,2,3,4];
  for (let r=1; r<=10; r++) {
    const faces=[], flips=new Set(), sites=[], touched=new Set();
    let n=0;
    const ring=()=>five.map(()=>n++);
    function cap() {
      const a=ring(), b=ring(), c=ring();
      faces.push(a);
      for (const i of five) {
        const j=(i+1)%5;
        faces.push([a[j],a[i],b[i],c[i],b[j]]);
      }
      for (const [u,v] of [[a[0],a[1]],[a[2],b[2]],[a[4],b[4]]]) {
        flips.add(edge(u,v)); touched.add(u); touched.add(v);
      }
      sites.push([a[1],a[2]]);
      return five.map(i=>[c[i],b[(i+1)%5],c[(i+1)%5]]);
    }
    function join(p,q) {
      for (const i of five) faces.push([...p[i], ...q[i].slice().reverse()]);
    }
    let ports=cap();
    for (let j=1; j<r; j++) {
      const x=ring(), y=ring();
      join(ports,five.map(i=>[x[i],y[i],x[(i+1)%5]]));
      ports=five.map(i=>[y[i],x[(i+1)%5],y[(i+1)%5]]);
    }
    join(ports,cap());
    ok(n===20+10*r);
    const incidence=new Map(), adj=Array.from({length:n},()=>[]);
    faces.forEach((f,i)=>f.forEach((u,j)=>{
      const e=edge(u,f[(j+1)%f.length]);
      if (!incidence.has(e)) incidence.set(e,[]);
      incidence.get(e).push(n+i);
    }));
    // Each row represents two matched triangles uvx, uvy sharing the first edge.
    let rows=[];
    for (const [e,centers] of incidence) {
      ok(centers.length===2);
      const [u,v]=e.split(",").map(Number), [x,y]=centers;
      adj[u].push(v); adj[v].push(u);
      rows.push(flips.has(e) ? [x,y,u,v] : [u,v,x,y]);
    }
    const color=new Map(), classes=[[],[]];
    for (let s=0; s<n; s++) if (!touched.has(s) && !color.has(s)) {
      const queue=[s];
      color.set(s,0);
      for (const u of queue) {
        classes[color.get(u)].push(u);
        for (const v of adj[u]) if (!touched.has(v)) {
          if (!color.has(v)) {color.set(v,1-color.get(u)); queue.push(v);}
          ok(color.get(v)!==color.get(u));
        }
      }
    }
    const chosen=classes[0].length>classes[1].length ? classes[0] : classes[1];
    ok(chosen.length>=4+5*r);
    for (let k=0; k<=2; k++) {
      const tri=rows.flatMap(([u,v,x,y])=>[[u,v,x],[u,v,y]]);
      const marked=new Set(rows.map(([u,v])=>edge(u,v)));
      const links=new Map();
      ok(marked.size===rows.length && tri.length===3*n-2*k);
      for (const t of tri) {
        ok(new Set(t).size===3);
        let count=0;
        for (let j=0; j<3; j++) {
          const a=t[j], b=t[(j+1)%3], c=t[(j+2)%3];
          if (marked.has(edge(a,b))) count++;
          if (!links.has(a)) links.set(a,new Map());
          const link=links.get(a);
          for (const [u,v] of [[b,c],[c,b]]) {
            if (!link.has(u)) link.set(u,new Set());
            ok(!link.get(u).has(v));
            link.get(u).add(v);
          }
        }
        ok(count===1);
      }
      function reachable(graph) {
        const seen=new Set([graph.keys().next().value]);
        for (const u of seen) for (const v of graph.get(u).keys()) seen.add(v);
        return seen.size===graph.size;
      }
      ok(reachable(links) && links.size-tri.length/2===2);
      let pent=0;
      for (const L of links.values()) {
        ok([5,6].includes(L.size) && reachable(L));
        ok([...L.values()].every(set=>set.size===2));
        if (L.size===5) pent++;
      }
      ok(pent===12);
      const covered=new Set();
      for (const u of chosen) {
        ok(links.get(u).size===6);
        ok([...links.get(u).keys()].filter(v=>marked.has(edge(u,v))).length===3);
        tri.forEach((t,i)=>{if (t.includes(u)) {ok(!covered.has(i)); covered.add(i);}});
      }
      ok(covered.size===6*chosen.length);
      rows.forEach((_,i)=>ok(covered.has(2*i)===covered.has(2*i+1)));
      const target=Math.ceil((tri.length-20)/10);
      ok(chosen.length>=target);
      out.push([r,n,k,tri.length,4+5*r,chosen.length,target].join(","));
      if (k===2) break;
      const [u,v]=sites[k];
      const site=rows.find(([a,b])=>edge(a,b)===edge(u,v));
      ok(site && site.every((w,i)=>links.get(w).size===(i<2?5:6)));
      rows=rows.filter(row=>row!==site).map(row=>row.map(w=>w===v?u:w));
    }
  }
  return out.join("\n")+"\n";
}
process.stdout.write(run());
