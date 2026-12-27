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
        // Half-cell coordinates make the phase exactly +/-1.
        if(t)table.set(t,(table.get(t)||0)+(((i*x[0]+j*x[1]+k*x[2])/2)%2? -1:1));
    });
    const scale=div(pi,mul(alpha,a));
    for(const [t,n] of table){
        v=add(v,times(n,div(expNeg(times(t,mul(scale,scale))),times(t,mul(pi,a)))));
    }
    return add(v,error);
}
// Cost of replacing one Sr by Ti at the given displacement from one O orbit.
function difference(x){
    let v=I(0);
    for(const [t,n] of norms(x)){
        if(39*39*t>400*400)continue;
        const d=dist(t);
        const ti=mul(rat(45907279,10000),expNeg(div(d,rat(261,1000))));
        const sr=mul(rat(195239,100),expNeg(div(d,rat(33685,100000))));
        const dispersion=div(rat(1922,100),mul(mul(d,d),mul(mul(d,d),mul(d,d))));
        v=add(v,times(n,add(sub(ti,sr),dispersion)));
    }
    return v;
}
function report(name,[lo,hi]){
    const unit=U/1000000n;
    console.log(name+' in ['+floor(lo,unit)+', '+(-floor(-hi,unit))+'] micro-eV');
}
const X=[0,0,0],Y=[2,2,2],P=[0,2,2],Q=[0,0,2];
const buck=times(3,sub(difference(P),difference(Q)));
const A=rat(43,100);
const gaussian=mul(times(4,K),add(div(times(2,A),rootPi),direct(Y,A)));
const shellCost=div(times(8,K),dist(12));
report('Buckingham exchange',buck);
report('Shell cost ceiling',shellCost);
report('Ewald cost ceiling',gaussian);
const checks=[];
for(const alpha of [I(1),rat(4,5)]){
    const [g0,g1,g2,g3]=[X,Y,P,Q].map(x=>periodic(x,alpha));
    const coul=mul(times(2,K),add(times(2,sub(g1,g0)),times(6,sub(g3,g2))));
    const linear=add(buck,coul);
    const first=sub(linear,shellCost), second=sub(linear,gaussian);
    report('Coulomb linear term',coul);
    report('Linear total',linear);
    const reversed=add(linear,mul(times(4,K),sub(g0,g1)));
    report('Fully reversed exchange',reversed);
    assert(reversed[1]<36n*U);
    report('Shell bound',first);
    report('Ewald bound',second);
    assert(first[0]>31n*U && second[0]>317n*U/10n);
    checks.push(linear);
}
assert(checks[0][1]>=checks[1][0] && checks[1][1]>=checks[0][0]);
console.log("PASS");
