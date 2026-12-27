// Exhaustive feasibility test for THREE_PAIRS.md. No use of the proof's
// bipartition, prefix or protected-neighborhood selection rules.
"use strict";
function checkCapacity(k) {
  const cap=2*k, target=3*cap, D=cap+1;
  const empty={weight:0, units:0, adjacent:false, options:[0],id:0};
  let id=1;
  const tables=[[empty]];
  let trials=0, controls=0, partial=0;
  for(let n=1;n<=target;n++){
    const signatures=new Map(), cache=new Map(), intern=new Map();
    function combine(w,x,y) {
      // The root has weight w. Its parent edge, if present, consumes
      // one degree. A unit can have one child and a fork can have two.
      const units=Math.min(3,x.units+y.units+(w===1));
      const adjacent=units===2 && (x.adjacent || y.adjacent ||
          (w===1 && (x.weight===1 || y.weight===1)));
      const key=[w,x.id,y.id].join(",");
      if(!cache.has(key)){
        const possible=new Set();
        for(const i of x.options)for(const j of y.options){
          // Fix this root to color 0. Its children may use either 1 or 2.
          const a=w+Math.floor(i/D)+Math.floor(j/D), b=i%D+j%D, c=n-a-b;
          if(Math.max(a,b,c)>cap)continue;
          if(n===target){ possible.add(0); break; }
          // Return the load pairs to a parent of color 0. Permute the
          // current root from color 0 to 1 or 2. The two non-root
          // loads have already been enumerated in both orders.
          possible.add(b*D+a);
          possible.add(b*D+c);
        }
        const options=[...possible].sort((u,v)=>u-v);
        const code=options.join(",");
        if(!intern.has(code))intern.set(code,{id:id++,options});
        cache.set(key,intern.get(code));
      }
      const row=cache.get(key);
      if(n===target) {
        if(adjacent)controls++;else trials++;
        if((row.options.length>0)===adjacent)throw Error("Unexpected feasibility at k="+k);
        return;
      }
      const state=[w,units,+adjacent,row.id].join(",");
      if(!signatures.has(state))signatures.set(state,{weight:w,units,adjacent,...row});
    }
    for(const x of tables[n-1])combine(1,x,empty);
    for(let i=0;i*2<=n-2;i++){
      const j=n-2-i;
      for(let a=0;a<tables[i].length;a++)
        for(let b=i===j?a:0;b<tables[j].length;b++)
          combine(2,tables[i][a],tables[j][b]);
    }
    tables.push([...signatures.values()]);
    partial+=signatures.size;
  }
  return [k,partial,trials,controls].join(",");
}
console.log("k,intermediate_signatures,admissible_merges_passed,adjacent_controls_failed_as_expected");
for(const k of [3,4,5])console.log(checkCapacity(k));
