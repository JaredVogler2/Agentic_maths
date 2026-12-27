// Node.js 18+, no dependencies. All certificate arithmetic uses BigInt.
const assert = ok => { if (!ok) throw Error("certificate failure"); };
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
const alpha=rat(61,100);
const self=div(alpha,rootPi);
const offset=(u,v)=>u.map((p,i)=>Math.abs(p-v[i])).sort();
const code=u=>u.join('');
const sq=u=>u.reduce((a,b)=>a+b*b,0);
const sum=arr=>arr.reduce(add,I(0));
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

// Oxygen certificate. The common interval primitives above come from cations.cjs.
const plus=(u,v)=>u.map((x,i)=>x+v[i]);
const minus=(u,v)=>u.map((x,i)=>x-v[i]);
const dot=(u,v)=>u.reduce((s,x,i)=>s+x*v[i],0);
const residue=u=>u.map(x=>Math.abs(x)%4);
const orbit=u=>code(residue(u).map(x=>Math.min(x,4-x)).sort());
const isCentre=u=>orbit(u)==="022";
const sites=new Set();
for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++){
    const u=[i,j,k], xx=residue(u).map(t=>Math.min(t,4-t));
    if(sq(xx)*39**2*100**2>= 7590**2 &&
       sq(minus(u,Y))*39**2*100**2>= 5310**2)sites.add(orbit(u));
}
assert([...sites].sort().join()==="002,012,022,112");
const F=new Map();
const zero=I(0);
function pair(t) {
    assert(t>=5);
    if(t>105)return zero;
    if(!F.has(t)){
        const r=dist(t), q=mul(alpha,r);
        const e=q[1]<=5n*U?erfc(q):[0n,15n*U/1000000000000n];
        if(q[1]>5n*U)assert(q[0]>=5n*U);
        const electro=mul(times(4,K),div(e,r));
        const rep=mul(rat(138877,100),expNeg(div(r,rat(36262,100000))));
        const r2=mul(r,r), attr=div(I(175),mul(mul(r2,r2),r2));
        F.set(t,add(electro,sub(rep,attr)));
    }
    return F.get(t);
}
for(let t=16;t<=105;t++)assert(pair(t)[1]<0n);
const O=oxygen[0], P=[0,1,2], J=[0,0,2], L=[1,1,2];
function shifts(u){
    assert(isCentre(u));
    const out=[];
    for(let i=0;i<3;i++)if(Math.abs(u[i])%4===2){
        for(const n of [-1,1]){
            const w=[0,0,0];w[i]=n;
            assert(orbit(plus(u,w))==="012"); out.push(w);
        }
    }
    assert(out.length===4);return out;
}
const stay=div(pair(8),I(2)), toward=rat(390,1000),
      away=rat(-296,1000), neutral=rat(34,1000), vacant=neg(toward);
function weight(delta,direction){
    if(!delta)return vacant;
    if(!sq(delta))return stay;
    const d=dot(delta,direction);
    assert(d===-2||d===0||d===2);
    return d===2?toward:d===-2?away:neutral;
}
let nn=0,checked=0;
shell(2,(i,j,k)=>{
    const v=[i,j,k], y=plus(O,v);
    if(sq(v)!==8||!isCentre(y))return;
    nn++;
    for(const a of [null,X,...shifts(O)])for(const b of [null,X,...shifts(y)]){
        if(a&&b&&!sq(a)&&!sq(b))continue; // Exact equality by definition.
        const t=a&&b?sq(minus(plus(v,b),a)):null;
        if(t!==null&&t<5)continue;
        const rhs=add(weight(a,v),weight(b,minus(X,v)));
        const lhs=t===null?zero:pair(t);
        assert(lhs[0]>=rhs[1]);
        checked++;
    }
});
assert(nn===8);
console.log("neighbors "+nn+", contact checks "+checked);
const farTail=rat(1,10000000000);
const min0=(a,b)=>a[0]<b[0]?a:b;
function remote(){
    let bound=zero;
    shell(12,(i,j,k)=>{
        const v=[i,j,k], y=plus(O,v), t=sq(v);
        if(!isCentre(y)||t<=8)return;
        assert(t>=16);
        const old=pair(t), r=minus(y,P);
        let m=min0(zero,sub(pair(sq(r)),old));
        for(const b of shifts(y)){
            const q=sq(plus(r,b));
            if(q>=5)m=min0(m,div(sub(pair(q),old),I(2)));
        }
        bound=add(bound,m);
    });
    return bound;
}
function cubes(u){
    let bound=zero;
    shell(11,(i,j,k)=>{
        let m=zero;
        for(let x=i-1;x<=i;x++)for(let y=j-1;y<=j;y++)for(let z=k-1;z<=k;z++){
            const v=[x,y,z],t=sq(v);
            if(t>=5&&t<=105&&sites.has(orbit(plus(v,u))))m=min0(m,pair(t));
        }
        bound=add(bound,m);
    });
    return div(bound,I(8));
}
const costs=[
    [J,add(times(8,sub(vacant,stay)),cubes(J))],
    [P,add(sub(sum([times(2,toward),times(2,away),times(4,neutral)]),times(8,stay)),remote())],
    [L,add(times(8,sub(vacant,stay)),cubes(L))]
];
const cert=[];
for(const beta of [I(1),rat(4,5)]){
    const cache=new Map();
    function g(w){
        if(!cache.has(code(w)))cache.set(code(w),periodic(w,beta));
        return cache.get(code(w));
    }
    function W(u){
        const x=offset(u,X),y=offset(u,Y),os=oxygen.map(o=>offset(u,o));
        const field=sub(add(times(2,g(x)),times(4,g(y))),times(2,sum(os.map(g))));
        let val=add(times(-2,mul(K,field)),add(buck(x,2),buck(y,4)));
        val=sub(val,times(4,mul(K,sum(os.map(w=>direct(w,alpha))))));
        if(isCentre(u))val=add(val,times(8,mul(K,self)));
        return val;
    }
    const ref=W(O), rows=[];
    for(const [u,c] of costs){
        const raw=sub(W(u),ref),bound=sub(add(raw,c),farTail);
        report(code(u)+" linear",raw);report(code(u)+" lower",bound);
        assert(bound[0]*100n>67n*U);
        rows.push(bound);
    }
    cert.push(rows);
}
for(let i=0;i<3;i++){
    const [x,y]=cert.map(r=>r[i]);
    assert(x[0]<=y[1] && y[0]<=x[1]);
}
console.log('PASS');

// Mixed defects. Reuse oxygen bound and nearest-contact endpoint weights.
const dMap=new Map();
function swap(t) {
    if(t>105)return zero;
    if(!dMap.has(t)){
        const r=dist(t),q=mul(alpha,r);
        const e=q[1]<=5n*U?erfc(q):[0n,15n*U/1000000000000n];
        if(q[1]>5n*U)assert(q[0]>=5n*U);
        const electro=mul(times(4,K),div(e,r));
        const ti=mul(rat(45907279,10000),expNeg(div(r,rat(261,1000))));
        const sr=mul(rat(195239,100),expNeg(div(r,rat(33685,100000))));
        const d2=mul(r,r);
        const dispersion=div(rat(1922,100),mul(mul(d2,d2),d2));
        dMap.set(t,add(sub(sub(ti,sr),electro),dispersion));
    }
    return dMap.get(t);
}
function extra(p,isX) {
    let s=zero;
    shell(11,(i,j,k)=>{
        const v=[i,j,k],u=plus(v,p);
        if(!isCentre(u)||(isX&&sq(v)===8))return;
        const base=swap(sq(v));
        let m=zero;
        for(const x of shifts(u)){
            const delta=sub(swap(sq(plus(v,x))),base);
            m=min0(m,isX?delta:neg(delta));
        }
        s=add(s,m);
    });
    return sub(s,times(2,farTail));
}
const extraX=extra(X,true),extraY=extra(Y,false);
report("X residual",extraX);report("Y residual",extraY);
const exchange=sub(rat(65170099,1000000),mul(times(4,K),add(times(2,self),direct(Y,alpha))));
report("swap bound",exchange);

// Enumerate the 12 oxygen slots around one Sr site, allowing each
// to stay or shift by one step. All search bounds use integer milli-eV.
const slots=[];
shell(2,(i,j,k)=>{if(i*i+j*j+k*k===8)slots.push([i,j,k]);});
assert(slots.length===12);
const variants=slots.map(s=>[X,...shifts(s)]);
function milli(x){
    const m=Number(floor(1000n*x[0],U));
    assert(Number.isSafeInteger(m)&&Math.abs(m)<100000);
    return m;
}
const weights=slots.map((s,i)=>variants[i].map(x=>milli(sub(swap(sq(plus(s,x))),swap(8)))));
const contacts=slots.map((s,i)=>slots.map((p,j)=>variants[i].map(x=>variants[j].map(y=>{
    const v=minus(p,s),t=sq(minus(plus(p,y),plus(s,x)));
    if(t<5)return -1;
    if(sq(v)!==8||(!sq(x)&&!sq(y)))return 0;
    const slack=sub(sub(pair(t),weight(x,v)),weight(y,minus(X,v)));
    const m=milli(div(slack,I(2)));assert(m>=0);
    return m;
}))));
const suffix=weights.map((_,i)=>weights.slice(i+1).reduce((a,w)=>a+Math.min(...w),0));
const selected=[];
const nearby=slots.map((s,i)=>slots.map((p,j)=>j).filter(j=>j<i&&sq(minus(s,slots[j]))<=16));
let visits=0;
function search(i,v){
    assert(i<12);visits++;
    for(let j=0;j<5;j++){
        let t=v+weights[i][j];
        for(const a of nearby[i]){
            const penalty=contacts[i][a][j][selected[a]];
            if(penalty<0){t=Infinity;break;}
            t+=penalty;
        }
        if(t+suffix[i]>=-6600)continue;
        selected[i]=j;search(i+1,t);
    }
}
search(0,0);
console.log("X search visits "+visits);
const combined=add(sub(exchange,rat(66,10)),add(extraX,extraY));
report("combined exchange lower",combined);
assert(combined[0]*10n>38n*U);
console.log("PASS");
