// Node.js 18+, no dependencies. All certificate arithmetic uses BigInt.
const assert = require("node:assert/strict");
const U=10n**42n;
const point=x=>[x,x];
const I=x=>point(BigInt(x)*U);
const floor=(x,y)=>x>=0n?x/y:-((-x+y-1n)/y);
const add=([a,b],[c,d])=>[a+c,b+d];
const neg=([a,b])=>[-b,-a];
const sub=(x,y)=>add(x,neg(y));
function mul([a,b],[c,d]){
    const t=[a*c,a*d,b*c,b*d].sort((x,y)=>x<y?-1:x>y?1:0);
    return [floor(t[0],U),-floor(-t[3],U)];
}
function div(x,[a,b]){
    assert(a>0n);
    return mul(x,[U*U/b,(U*U+a-1n)/a]);
}
const rat=(p,q)=>div(I(p),I(q));
const times=(n,x)=>mul(I(n),x);
function isqrt(z){
    assert(z>=0n);
    if(z===0n)return 0n;
    let a=z, b=(a+1n)/2n;
    while(b<a){a=b;b=(a+z/a)/2n;}
    assert(a*a<=z && (a+1n)*(a+1n)>z);
    return a;
}
const sqrt=([a,b])=>[isqrt(a*U),isqrt(b*U)+1n];
const hull=([a,b],[c,d])=>[a<c?a:c,b>d?b:d];
function atanInv(n) {
    const z=rat(1,n), w=neg(mul(z,z));
    let term=z, sum=I(0);
    for(let i=0;i<48;i++){
        sum=add(sum,div(term,I(2*i+1)));term=mul(term,w);
    }
    return hull(sum,add(sum,div(term,I(97))));
}
const pi=sub(times(16,atanInv(5)),times(4,atanInv(239)));
const rootPi=sqrt(pi);
function expNeg(x){
    assert(x[0]>=0n && x[1]<=160n*U);
    const y=div(neg(x),I(16));
    let term=I(1), sum=I(1);
    for(let i=1;i<=96;i++){
        term=div(mul(term,y),I(i));sum=add(sum,term);
    }
    sum=hull(sum,add(sum,div(mul(term,y),I(97))));
    for(let i=0;i<4;i++)sum=mul(sum,sum);
    return sum;
}
function erfc(x){
    assert(x[0]>=0n && x[1]<=5n*U);
    const w=neg(mul(x,x));
    let term=x,sum=I(0);
    for(let i=0;i<180;i++){
        sum=add(sum,div(term,I(2*i+1)));
        term=div(mul(term,w),I(i+1));
    }
    sum=hull(sum,add(sum,div(term,I(361))));
    return sub(I(1),div(times(2,sum),rootPi));
}
const h=rat(39,40), a=rat(39,10), K=rat(14399645351950543n,1000000000000000n);
const error=[-U/100000000n,U/100000000n];
function shell(m,fn){
    for(let i=-m;i<=m;i++)for(let j=-m;j<=m;j++)
        for(let k=-m;k<=m;k++)fn(i,j,k);
}
const dist=t=>mul(h,sqrt(I(t)));
function norms(x){
    const table=new Map();
    shell(3,(i,j,k)=>{
        const t=(x[0]+4*i)**2+(x[1]+4*j)**2+(x[2]+4*k)**2;
        if(t)table.set(t,(table.get(t)||0)+1);
    });
    return table;
}
function direct(x,alpha){
    let v=I(0);
    for(const [t,n] of norms(x)){
        const d=dist(t), y=mul(d,alpha);
        if(y[0]>5n*U)continue;
        v=add(v,times(n,div(erfc(y),d)));
    }
    return add(v,error);
}
function periodic(x,alpha){
    let v=direct(x,alpha);
    if(x.every(i=>i===0))v=sub(v,div(times(2,alpha),rootPi));
    const table=new Map();
    shell(7,(i,j,k)=>{
        const t=i*i+j*j+k*k;
        const phase=[1,0,-1,0][Math.abs(i*x[0]+j*x[1]+k*x[2])%4];
        if(t && phase)table.set(t,(table.get(t)||0)+phase);
    });
    const scale=div(pi,mul(alpha,a));
    for(const [t,n] of table){
        v=add(v,times(n,div(expNeg(times(t,mul(scale,scale))),times(t,mul(pi,a)))));
    }
    return add(v,error);
}
const X=[0,0,0],Y=[2,2,2],oxygen=[[0,2,2],[2,0,2],[2,2,0]];
const alpha=rat(55,100);
const self=div(alpha,rootPi);
const offset=(u,v)=>u.map((p,i)=>Math.abs(p-v[i])).sort();
const code=u=>u.join('');
const sq=u=>u.reduce((a,b)=>a+b*b,0);
const sum=arr=>arr.reduce(add,I(0));
const v=u=>add(times(2,direct(offset(u,X),alpha)),times(4,direct(offset(u,Y),alpha)));
function buck(x,j){
    let total=I(0);
    for(const [t,n] of norms(x)){
        if(39*39*t>400*400)continue;
        const d=dist(t);
        const ti=mul(rat(45907279,10000),expNeg(div(d,rat(261,1000))));
        const sr=mul(rat(195239,100),expNeg(div(d,rat(33685,100000))));
        const dispersion=div(rat(1922,100),mul(mul(d,d),mul(mul(d,d),mul(d,d))));
        total=add(total,times(n,j===2?sub(sr,dispersion):ti));
    }
    return total;
}
function report(name,[lo,hi]){
    const unit=U/1000000n;
    console.log(name+' in ['+floor(lo,unit)+', '+(-floor(-hi,unit))+'] micro-eV');
}
function f(t){
    const d=dist(t);
    return mul(times(4,K),div(erfc(mul(alpha,d)),d));
}
for(const t of [1,4,9,12])report('f'+t,f(t));
const recovery=rat(11,10);
assert(f(1)[0]>recovery[1] && f(4)[0]>2n*recovery[1]);
assert(8n*f(9)[0]>recovery[1] && 8n*f(12)[0]>recovery[1]);
const allowable={2:[],4:[]};
for(let x=0;x<=2;x++)for(let y=x;y<=2;y++)for(let z=y;z<=2;z++){
    const u=[x,y,z];
    if(code(u)==='000'||code(u)==='222')continue;
    const d2=Math.min(...oxygen.map(o=>sq(offset(u,o))));
    for(const [j,radius] of [[2,118],[4,42]]){
        if(130**2*d2>=(135+radius)**2)allowable[j].push(u);
    }
}
assert(allowable[2].map(code).join()==='001,002');
assert(allowable[4].map(code).join()==='001,002,011,111,112');
const results=[];
for(const beta of [I(1),rat(4,5)]){
    const cache=new Map();
    function g(u){
        if(!cache.has(code(u)))cache.set(code(u),periodic(u,beta));
        return cache.get(code(u));
    }
    function W(j,u){
        const r=oxygen.map(o=>offset(u,o));
        const field=sub(add(times(2,g(offset(u,X))),times(4,g(offset(u,Y)))),times(2,sum(r.map(g))));
        return add(times(j,mul(K,field)),sum(r.map(d=>buck(d,j))));
    }
    const A=u=>sub(sub(W(2,u),W(2,X)),mul(K,add(times(8,self),times(2,v(u)))));
    const B=u=>sub(sub(W(4,u),W(4,Y)),mul(K,add(times(32,self),times(4,v(u)))));
    const C=add(sub(W(2,Y),W(2,X)),mul(K,times(8,self)));
    const D=sub(sub(W(4,X),W(4,Y)),mul(K,add(times(16,self),times(2,v(X)))));
    const rows=[['Sr on Y',C],['Ti on X',D]];
    for(const u of allowable[2]){
        const val=A(u);
        if(code(u)==='001')report('Sr 001 before correction',val);
        rows.push(['Sr '+code(u),code(u)==='001'?add(val,recovery):val]);
    }
    for(const u of allowable[4])rows.push(['Ti '+code(u),B(u)]);
    for(const [name,value] of rows){
        report(name,value);
        assert(value[0]*100n>56n*U);
    }
    results.push(rows);
}
for(let i=0;i<results[0].length;i++){
    const [x,y]=results.map(rows=>rows[i][1]);
    assert(x[0]<=y[1] && y[0]<=x[1]);
}
console.log("PASS");
