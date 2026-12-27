// Independent floating-point audit for MIXED.md in a single primitive cell.
// This computes energies directly, with no assignment of centers or contacts.
// The unchanged self images, self correction and cation terms cancel.
"use strict";
function test(ok){if(!ok)throw Error("primitive-cell check failed");}
const a=3.9,K=14.399645351950543,pi=Math.PI;
const X=[0,0,0],Y=[2,2,2],ref=[[0,2,2],[2,0,2],[2,2,0]];
const dist2=(u,v)=>u.reduce((s,c,i)=>{
    const t=Math.abs(c-v[i]);return s+Math.min(t,4-t)**2;
},0);
const sites=[];
for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++){
    const p=[i,j,k];
    if(.975*Math.sqrt(dist2(p,X))>=1.8975&&.975*Math.sqrt(dist2(p,Y))>=1.3275)
        sites.push(p);
}
const valid=[];
for(let i=0;i<sites.length;i++)for(let j=0;j<i;j++)for(let k=0;k<j;k++){
    const [x,y,z]=[i,j,k].map(n=>sites[n]);
    if(.975*Math.sqrt(Math.min(dist2(x,y),dist2(x,z),dist2(y,z)))>=2.025)
        valid.push([x,y,z]);
}
test(sites.length===30 && valid.length===476);
function erfc(x){
    if(x>6)return 0;
    let t=x,s=t;
    for(let i=1;i<=140;i++){t*=2*x*x/(2*i+1);s+=t;}
    return 1-2*Math.exp(-x*x)*s/Math.sqrt(pi);
}
function energyFunction(beta){
    const cache=new Map();
    function pair(u,v,q){
        const w=u.map((c,i)=>(c-v[i])/4),key=q+":"+w.join(",");
        if(cache.has(key))return cache.get(key);
        let energy=0;
        for(let i=-7;i<=7;i++)for(let j=-7;j<=7;j++)for(let k=-7;k<=7;k++){
            const d=a*Math.hypot(i+w[0],j+w[1],k+w[2]);
            const n=i*i+j*j+k*k;
            test(d>0);
            energy+=-2*q*K*erfc(beta*d)/d;
            if(n>0){
                const phase=2*pi*(i*w[0]+j*w[1]+k*w[2]);
                energy+=-2*q*K*Math.cos(phase)*Math.exp(-n*(pi/(beta*a))**2)/(pi*a*n);
            }
            if(d<=10){
                if(q===2)energy+=1952.39*Math.exp(-d/.33685)-19.22/d**6;
                if(q===4)energy+=4590.7279*Math.exp(-d/.261);
                if(q===-2)energy+=1388.77*Math.exp(-d/.36262)-175/d**6;
            }
        }
        cache.set(key,energy);return energy;
    }
    return function energy(oxygen,swap=false){
        let E=0;
        for(let i=0;i<3;i++){
            E+=pair(oxygen[i],X,swap?4:2)+pair(oxygen[i],Y,swap?2:4);
            for(let j=0;j<i;j++)E+=pair(oxygen[i],oxygen[j],-2);
        }
        return E;
    };
}
// Swapping a complete primitive cell preserves the cation pair product,
// sum of squared charges and cation self images.
const relevant=valid.filter(p=>p.every(u=>ref.some(v=>dist2(u,v)<=1)));
test(relevant.length===65);
const gaps=[.731,.956].map(beta=>{
    const E=energyFunction(beta),zero=E(ref);
    return relevant.map(p=>E(p,true)-zero);
});
const count=[0,0,0,0],min=count.map(()=>Infinity);
for(let i=0;i<relevant.length;i++){
    const g=gaps[0][i],alt=gaps[1][i];
    const m=relevant[i].filter(u=>!ref.some(v=>dist2(u,v)===0)).length;
    count[m]++;min[m]=Math.min(min[m],g);
    test(Math.abs(g-alt)<1e-8 && g>3.8+.67*m && alt>3.8+.67*m);
}
console.log("shifted,placements,min_gap_eV");
for(let m=0;m<=3;m++)console.log([m,count[m],min[m].toFixed(8)].join(","));
