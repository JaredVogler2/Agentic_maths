"use strict";
// Deterministic regression tests for the grouped-color construction.
// Run with node scripts/palette.cjs. No libraries or input files.
function check(b, what) { if (!b) throw new Error(what); }
let seed = 539177;
function rand(n) {
    seed = (Math.imul(seed,1664525) + 1013904223) >>> 0;
    return seed % n;
}
function shuffle(a) {
    for (let i=a.length-1; i>0; --i) {
        const j = rand(i+1);
        [a[i],a[j]] = [a[j],a[i]];
    }
    return a;
}
const range = n => Array.from({length:n}, (_,i)=>i);
const total = {singleton:0, reduced:0, oddRemainder:0, middle:0, trees:0, edges:0, corners:0, tripleH:0, tripleL:0, reroot:0,
               twoUnits:0, degreeFour:0, restarts:0};

// Internal subcubic tree. Vertex 0 starts as the root cherry parent.
// Grow a full binary tree with h forks, then subdivide l-1 edges.
function skeleton(h,l,mode) {
    const A = [[]];
    function attach(x) {
        const v=A.length;
        A.push([x]); A[x].push(v);
        return v;
    }
    const tips = [attach(0)];
    for (let i=0; i<h; ++i) {
        const j=mode===0 ? tips.length-1 : mode===1 ? 0 : rand(tips.length);
        const [v]=tips.splice(j,1);
        tips.push(attach(v),attach(v));
    }
    for (let i=1; i<l; ++i) {
        const x=mode===0 ? 0 : rand(A.length);
        const y=A[x][rand(A[x].length)];
        const v=A.length;
        A.push([x,y]);
        A[x][A[x].indexOf(y)]=v;
        A[y][A[y].indexOf(x)]=v;
    }
    return A;
}

// Concatenate paths (including isolates). Vertices from the same path
// are adjacent only when consecutive in this order.
function paths(U,A) {
    const live=new Set(U), seq=[];
    for (const x of U) {
        if (!live.has(x) || A[x].filter(y=>live.has(y)).length>1) continue;
        let v=x;
        while (v!==undefined) {
            seq.push(v); live.delete(v);
            v=A[v].find(w=>live.has(w));
        }
    }
    check(seq.length===U.length,"path forest");
    return seq;
}
function independent(U,A,n) {
    const live=new Set(U), sides=[[],[]];
    function visit(v,s) {
        live.delete(v); sides[s].push(v);
        for (const x of A[v]) if (live.has(x)) visit(x,1-s);
    }
    for (const v of U) if (live.has(v)) visit(v,0);
    const bigger=sides[0].length>sides[1].length ? sides[0] : sides[1];
    check(bigger.length>=n,"independent set");
    return bigger.slice(0,n);
}

function color(A,order,children,k,m,slack) {
    let p=m===9?3:(m-3*(m%2))/2;
    check(p>=3,"palette threshold");
    let special=3, reduced=false;
    let H=order.filter(v=>children[v].length===2);
    let L=order.filter(v=>children[v].length===1);
    for (let i=0; i<slack; ++i) { L.push(A.length); A.push([]); }
    check(2*H.length+L.length===m*k,"total weight");
    const bin=A.map(()=>-1);
    let designatedPairs=null;
    if(m===9) {
        const path=paths(L,A), U=new Set(L), R=[], S=[];
        let j=0;
        for(let i=0;i<path.length;i++){
            if(i===0||!A[path[i-1]].includes(path[i]))j=0;
            (j++%2?R:S).push(path[i]);
        }
        const s=S.length,b=R.length;
        const isolated=S.find(v=>!A[v].some(y=>U.has(y)));
        let chosen;
        if(s>=k){
            p=4;special=1;++total.singleton;
            if(L.length-k===2 && b===1){
                check(isolated!==undefined,"singleton isolate");
                chosen=S.filter(x=>x!==isolated);
            }else chosen=S.slice(0,k);
        }else{
            reduced=true;++total.reduced;
            let units=S.slice();
            if(b%2){
                ++total.oddRemainder;
                if(isolated!==undefined)units=units.filter(v=>v!==isolated);
                else if(b===1){
                    check(path.length===3,"small path");units=[path[1]];++total.middle;
                }else units.shift();
            }
            const alive=H.filter(v=>!A[v].some(y=>units.includes(y)));
            check(alive.length>=3*k-units.length,"available forks");
            chosen=units.concat(independent(alive,A,(3*k-units.length)/2));
        }
        check(new Set(chosen).size===chosen.length,"repeated vertex");
        for (const x of chosen) bin[x]=p;
        H=H.filter(x=>bin[x]===-1); L=L.filter(x=>bin[x]===-1);
        if(reduced){
            const remain=new Set(H.concat(L));
            const high=L.filter(x=>A[x].filter(y=>remain.has(y)).length>1);
            const low=L.filter(x=>!high.includes(x));
            check(high.length<=2 && low.length>=high.length,"degree pattern");

            designatedPairs=[];
            for(let x of high){
                const j=low.findIndex(y=>!A[x].includes(y));
                check(j>=0,"high partner");
                designatedPairs.push([x,low.splice(j,1)[0]]);
            }
            const line=paths(low,A);
            for(let j=0;j<line.length/2;j++)designatedPairs.push([line[j],line[j+line.length/2]]);
        }
    }else if (m%2) {
        // Protect a triple of colors by allocating an independent set.
        let chosen;
        if (H.length>=3*k) {
            ++total.tripleH;
            const units=paths(L,A);
            if (units.length===3 && k%2) {
                // Removing the middle leaves two nonadjacent units.
                [units[0],units[1]]=[units[1],units[0]];
            }
            const keep=units.slice(0,k%2);
            chosen=keep.concat(independent(H.filter(v=>!A[v].includes(keep[0])),
                                           A,Math.floor(3*k/2)));
        } else {
            ++total.tripleL;
            const forks=independent(H,A,Math.ceil(H.length/2));
            const selected=new Set(forks);
            const available=L.filter(v=>!A[v].some(y=>selected.has(y)));
            const needed=3*k-2*forks.length;
            check(available.length>=2*needed,"available units");
            chosen=forks.concat(independent(available,A,needed));
        }
        for (const x of chosen) bin[x]=p;
        H=H.filter(x=>bin[x]===-1); L=L.filter(x=>bin[x]===-1);
    }
    check(2*H.length+L.length===2*p*k,"residual weight");
    // Merge two nonadjacent unit vertices to a block of weight two.
    const blocks=H.map(x=>[x]), line=paths(L,A);
    if (L.length===2) ++total.twoUnits;
    if(designatedPairs){
        for(const [x,y] of designatedPairs){
            check(!A[x].includes(y),"paired neighbors");
            blocks.push([x,y]);
        }
    }else for (let j=0; j<line.length/2; ++j) {
        const x=line[j], y=line[j+line.length/2];
        check(!A[x].includes(y),"unit pair has an internal edge");
        blocks.push([x,y]);
    }
    const owner=A.map(()=>-1);
    blocks.forEach((block,i)=>block.forEach(x=>owner[x]=i));
    const G=blocks.map((block,i)=>{
        const neighbors=new Set();
        for (const x of block) for (const y of A[x]) {
            if (owner[y]>=0) neighbors.add(owner[y]);
        }
        check(!neighbors.has(i) && neighbors.size<=(reduced?3:4),"contraction");
        if (neighbors.size===4) ++total.degreeFour;
        return [...neighbors];
    });
    check(G.length===p*k,"number of blocks");

    // For the sampled graphs only, search for a proper balanced assignment.
    // Try high-degree blocks first, preferring the emptiest palette.
    // Every restart is deterministic. General existence uses the theorem.
    const shade=G.map(()=>-1);
    let done=false;
    for (let t=0; t<128 && !done; ++t) {
        const seq=shuffle(range(G.length));
        if (t%2===0) seq.sort((x,y)=>G[y].length-G[x].length);
        const cap=range(p).map(()=>k);
        shade.fill(-1);
        let visits=0;
        function fit(j) {
            if (j===seq.length) return true;
            if (++visits>5000) return false;
            const x=seq[j], forbidden=new Set(G[x].map(y=>shade[y]));
            const choices=shuffle(range(p)).sort((i,h)=>cap[h]-cap[i]);
            for (const i of choices) {
                if (cap[i]===0 || forbidden.has(i)) continue;
                --cap[i]; shade[x]=i;
                if (fit(j+1)) return true;
                ++cap[i]; shade[x]=-1;
            }
            return false;
        }
        done=fit(0);
        if (!done) ++total.restarts;
    }
    check(done,"balanced search exhausted");
    const count=range(p).map(()=>0);
    blocks.forEach((block,i)=>{
        check(shade[i]>=0 && shade[i]<p,"missing shade");
        ++count[shade[i]];
        for (const x of block) bin[x]=shade[i];
    });
    check(count.every(c=>c===k),"palette capacity");
    for (const v of A.keys()) if (bin[v]!==-1)
        check(!A[v].some(y=>bin[v]===bin[y]),"palette conflict");
    // Split each palette into actual colors, assigning distinct least-used
    // colors at each sibling set. Dummy units need no actual edge.
    const load=range(m).map(()=>0), incoming=A.map(()=>-1);
    for (const v of order) if (children[v].length) {
        const i=bin[v];
        check(i>=0 && i<=p,"missing palette");
        const choices=range(i===p ? special : 2).map(j=>2*i+j);
        choices.sort((x,y)=>load[x]-load[y] || x-y);
        children[v].forEach((w,j)=>{
            const c=choices[j];
            check(++load[c]<=k && incoming[v]!==c,"color or load");
            incoming[w]=c;
        });
    }
    return incoming;
}

// Form components for each color directly from the expanded leaf tree.
// A leaf mask for every component lets us test the three initial corners.
function splitCheck(A,order,children,parent,incoming,m) {
    const root=order[0], state=A.map(()=>0n);
    let tip=0n;
    for (const v of order) for (let i=A[v].length; i<3; ++i) {
        state[v]|=1n<<tip;
        ++tip;
    }
    check(tip===BigInt(order.length+2),"leaf count");
    const upper=A.map(()=>0n), lower=A.map(()=>0n);
    for (let c=0; c<m; ++c) {
        const part=A.map(()=>-1), masks=A.map(()=>0n);
        for (const v of order) {
            part[v]=(v===root || incoming[v]===c) ? v : part[parent[v]];
            masks[part[v]]|=state[v];
        }
        for (const v of order) if (incoming[v]===c) {
            lower[v]=masks[part[v]];
            upper[v]=masks[part[parent[v]]];
            check(lower[v] && upper[v] && !(lower[v]&upper[v]),"bad states");
        }
    }
    for (const w of order) {
        const v=parent[w];
        if (w===root || v===root) continue;
        check((upper[v]&upper[w]) && (lower[v]&upper[w]) && (lower[v]&lower[w]),
              "three occupied intersections");
        ++total.corners;
    }
}

function trial(m,k,slack,h,mode) {
    const l=m*k-slack-2*h;
    check(l>=1 && slack>=0 && slack<k,"size");
    const A=skeleton(h,l,mode);
    let root=0;
    if (l===2 && A[A[root][0]].length===2) {
        root=A.findIndex(row=>row.length===1 && A[row[0]].length!==2);
        check(root>=0,"reroot");
        ++total.reroot;
    }
    const order=[root], parent=A.map(()=>-1), children=A.map(()=>[]);
    for (const v of order) for (const y of A[v]) if (y!==parent[v]) {
        parent[y]=v; children[v].push(y); order.push(y);
    }
    const incoming=color(A,order,children,k,m,slack);
    splitCheck(A,order,children,parent,incoming,m);
    ++total.trees;
    total.edges+=order.length-1;
}

// Negative control. At the wrong root the two unit loads are adjacent,
// so pair contraction would create a self-loop. Rerooting fixes this.
const bad=skeleton(14,2,0);
check(bad[0].length===1 && bad[bad[0][0]].length===2,"expected adjacent units");
check(bad.filter(row=>row.length===2).length===1,"expected sole subdivision");
const before=total.reroot;
trial(10,3,0,14,0);
check(total.reroot===before+1,"negative control failed");
console.log("Adjacent unit control detected and rerooted.");

for (const m of [8,9,10,11,12,13,14,15,16,17,18,19,20,21,24,31]) {
    for (const k of [3,4,5,6,7,8,11,17]) {
        for (const slack of new Set([0,1,k-1])) {
            const top=Math.floor((m*k-slack-1)/2);
            const cases=new Set([0,1,top,top-1,3*k-1,3*k,3*k+1,Math.floor(top/2)]);
            for (let i=0; i<3; ++i) cases.add(rand(top+1));
            for (const h of cases) if (h>=0 && h<=top)
                for (const mode of [0,1,2]) trial(m,k,slack,h,mode);
        }
    }
}
for (const [name,value] of Object.entries(total)) console.log(name,value);
console.log("PASS. Tested loads, palettes, edge colors and three-corner conditions.");
