// Red-team replication of F06 (independent; JavaScript + BigInt exact rationals).
// Claim: definition (33) of QUESTA 97 (t in R) makes <=_{2,2} imply mean order for X>=0,
// so Theorem 3 (37) is contradicted wherever E[W_n] is mis-ordered.
// Methods: E[W_n] by Spitzer's transient identity sum_{m<=n} E[S_m^+]/m (paper display after (2));
// full law of W_n by a forward DP over (S_k, max_{j<=k} S_j); exact sup_t of
// psi_1(t)-psi_2(t), psi_i(t)=E[((X_i-t)^+)^2], via piecewise-quadratic analysis.
import fs from 'fs';
const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b];}return a;};
class Q{constructor(n,d=1n){if(d<0n){n=-n;d=-d;}const g=gcd(n,d)||1n;this.n=n/g;this.d=d/g;}
 static of(s){s=String(s);if(s.includes('/')){const[a,b]=s.split('/');return new Q(BigInt(a),BigInt(b));}
   if(s.includes('.')){const[a,b]=s.split('.');const d=10n**BigInt(b.length);return new Q(BigInt(a+b),d);}return new Q(BigInt(s));}
 add(o){return new Q(this.n*o.d+o.n*this.d,this.d*o.d);} sub(o){return new Q(this.n*o.d-o.n*this.d,this.d*o.d);}
 mul(o){return new Q(this.n*o.n,this.d*o.d);} div(o){return new Q(this.n*o.d,this.d*o.n);}
 neg(){return new Q(-this.n,this.d);} cmp(o){const x=this.n*o.d-o.n*this.d;return x>0n?1:x<0n?-1:0;}
 sgn(){return this.n>0n?1:this.n<0n?-1:0;} key(){return this.n+'/'+this.d;} num(){return Number(this.n)/Number(this.d);}
 toString(){return this.d===1n?this.n.toString():this.n+'/'+this.d;}}
const Z=new Q(0n),ONE=new Q(1n);
// distributions: Map key -> [value Q, prob Q]
const dist=o=>{const m=new Map();for(const[k,p]of Object.entries(o)){const v=Q.of(k);m.set(v.key(),[v,Q.of(p)]);}return m;};
const addAtom=(m,v,p)=>{const k=v.key();if(m.has(k))m.get(k)[1]=m.get(k)[1].add(p);else m.set(k,[v,p]);};
const mom=(m,j)=>{let s=Z;for(const[v,p]of m.values()){let x=ONE;for(let i=0;i<j;i++)x=x.mul(v);s=s.add(x.mul(p));}return s;};
const total=m=>{let s=Z;for(const[,p]of m.values())s=s.add(p);return s;};
const diffVU=(G,F)=>{const m=new Map();for(const[v,p]of G.values())for(const[u,q]of F.values())addAtom(m,v.sub(u),p.mul(q));return m;};
const conv=(A,B)=>{const m=new Map();for(const[a,p]of A.values())for(const[b,q]of B.values())addAtom(m,a.add(b),p.mul(q));return m;};
// Spitzer: E[W_n] = sum_{m=1}^n E[S_m^+]/m
function spitzerMean(X,n){let S=X,tot=Z;for(let m=1;m<=n;m++){if(m>1)S=conv(S,X);let e=Z;for(const[v,p]of S.values())if(v.sgn()>0)e=e.add(v.mul(p));tot=tot.add(e.div(new Q(BigInt(m))));}return tot;}
// forward DP over (S_k, M_k) pairs, M_k = max(0,S_1..S_k); W_n =d M_n (paper, after (2))
function lawW(X,n){let st=new Map([['0/1|0/1',[Z,Z,ONE]]]);
 for(let k=1;k<=n;k++){const nx=new Map();for(const[s,M,p]of st.values())for(const[x,q]of X.values()){const s2=s.add(x);const M2=s2.cmp(M)>0?s2:M;const key=s2.key()+'|'+M2.key();
   if(nx.has(key))nx.get(key)[2]=nx.get(key)[2].add(p.mul(q));else nx.set(key,[s2,M2,p.mul(q)]);}st=nx;}
 const W=new Map();for(const[,M,p]of st.values())addAtom(W,M,p);return W;}
// psi(t)=E[((X-t)^+)^2]; on an interval between atoms it's a quadratic a t^2+b t+c
const psiExact=(m,t)=>{let s=Z;for(const[v,p]of m.values()){const d=v.sub(t);if(d.sgn()>0)s=s.add(d.mul(d).mul(p));}return s;};
function quadCoef(m,t){ // coefficients valid for t in the open interval containing t (t not an atom)
 let a=Z,b=Z,c=Z;for(const[v,p]of m.values())if(v.cmp(t)>0){a=a.add(p);b=b.sub(v.mul(p).mul(new Q(2n)));c=c.add(v.mul(v).mul(p));}return[a,b,c];}
// exact sup over t in R of D(t)=psi1(t)-psi2(t); returns {sup, argt, unbounded}
function supDiff(m1,m2){const pts=[...new Map([...m1.values(),...m2.values()].map(([v])=>[v.key(),v])).values()].sort((x,y)=>x.cmp(y));
 // left tail t<min: D(t)= (a)t^2+bt+c with a=0 (masses equal) => linear: b t + c
 const tl=pts[0].sub(ONE);const[a0,b0,c0]=quadCoef(m1,tl),[a1,b1,c1]=quadCoef(m2,tl);
 const A=a0.sub(a1),B=b0.sub(b1),C=c0.sub(c1);
 if(A.sgn()!==0)throw new Error('unequal total mass');
 if(B.sgn()<0)return{sup:null,unbounded:true,slope:B};  // D(t)-> +inf as t->-inf
 let best=null,arg=null;const consider=t=>{const d=psiExact(m1,t).sub(psiExact(m2,t));if(best===null||d.cmp(best)>0){best=d;arg=t;}};
 for(const p of pts)consider(p);
 if(B.sgn()===0)consider(tl); // flat tail value
 for(let i=0;i+1<pts.length;i++){const mid=pts[i].add(pts[i+1]).div(new Q(2n));const[x0,y0]=quadCoef(m1,mid),[x1,y1]=quadCoef(m2,mid);
   const a=x0.sub(x1),b=y0.sub(y1);if(a.sgn()<0){const tv=b.neg().div(a.mul(new Q(2n)));if(tv.cmp(pts[i])>0&&tv.cmp(pts[i+1])<0)consider(tv);}}
 // right of max atom: D=0
 if(best===null||best.sgn()<0){best=best===null?Z:(best.cmp(Z)>0?best:Z);}
 return{sup:best,argt:arg,unbounded:false};}
const F0of=(c2)=>{const m=new Map();addAtom(m,Z,c2.div(ONE.add(c2)));addAtom(m,ONE.add(c2),ONE.div(ONE.add(c2)));return m;};
const Fuof=(c2,M)=>{const m=new Map();const M1=M.sub(ONE);const den=c2.add(M1.mul(M1));addAtom(m,ONE.sub(c2.div(M1)),M1.mul(M1).div(den));addAtom(m,M,c2.div(den));return m;};
const fmt=x=>x.toString().length>60?x.num().toPrecision(12)+' (exact '+x.n.toString().length+'/'+x.d.toString().length+' digits)':x.toString()+' ~ '+x.num().toPrecision(10);
let counts={certs:0,P2checks:0,cx3checks:0,spitzerVsDP:0,meanViol:0,def33ViolExplicitT:0,t0checks:0,negControls:0,negControlFails:0,boundary:0};
const out=[];const log=s=>{out.push(s);console.log(s);};
const certPath=process.argv[2];const certs=JSON.parse(fs.readFileSync(certPath,'utf8')).certificates;
// 3-cx check X1<=_{3cx}X2: equal moments j=1,2 and sup_t (psi1-psi2) <= 0
const le3cx=(A,B)=>mom(A,1).cmp(mom(B,1))===0&&mom(A,2).cmp(mom(B,2))===0&&(()=>{const r=supDiff(A,B);return !r.unbounded&&r.sup.sgn()<=0;})();
for(const c of certs){counts.certs++;const c2=Q.of(c.c2),M=Q.of(c.M),rho=Q.of(c.rho),F=dist(c.F),G=dist(c.G);
 const F0=F0of(c2),Fu=Fuof(c2,M);
 const inP2=m=>total(m).cmp(ONE)===0&&mom(m,1).cmp(ONE)===0&&mom(m,2).cmp(ONE.add(c2))===0&&[...m.values()].every(([v,p])=>v.sgn()>=0&&v.cmp(M)<=0&&p.sgn()>0);
 const okP2=inP2(F)&&inP2(F0)&&inP2(Fu);counts.P2checks+=3;
 const okG=total(G).cmp(ONE)===0&&mom(G,1).cmp(rho)===0&&rho.cmp(ONE)<0&&[...G.values()].every(([v])=>v.sgn()>=0);
 const ok3=le3cx(F0,F)&&le3cx(F,Fu);counts.cx3checks+=2;
 log(`== ${c.id} (${c.side}, n=${c.n}, k=${c.k}) F,F0,Fu in P2(1,c2,[0,M]): ${okP2}; G ok (mean rho<1, >=0): ${okG}; F0<=3cx F<=3cx Fu (exact sup_t): ${ok3}`);
 // Theorem 3 with V1=V2=G: upper pair (W(F),W(F0)), lower pair (W(Fu),W(F)); predicted W_first <=_{2,2} W_second
 const [Uhi,Ulo]=c.side==='upper'?[F,F0]:[Fu,F];
 for(const n of [1,c.n]){
  const X1=diffVU(G,Uhi),X2=diffVU(G,Ulo);
  const W1=lawW(X1,n),W2=lawW(X2,n);
  const s1=spitzerMean(X1,n),s2=spitzerMean(X2,n);
  const agree=s1.cmp(mom(W1,1))===0&&s2.cmp(mom(W2,1))===0;counts.spitzerVsDP+=2;
  const d1=mom(W1,1).sub(mom(W2,1)),d2=mom(W1,2).sub(mom(W2,2));
  log(`  n=${n}: Spitzer==DP mean: ${agree}; E[W1]-E[W2] = ${fmt(d1)}; E[W1^2]-E[W2^2] = ${fmt(d2)}`);
  const r=supDiff(W1,W2);
  counts.t0checks++;const at0=psiExact(W1,Z).sub(psiExact(W2,Z));
  log(`    t=0: psi1-psi2 = ${fmt(at0)}  (>0 means (33) fails even under a t>=0 reading)`);
  if(d1.sgn()>0){counts.meanViol++;
   // explicit t*: D(t)=d2-2t d1 for t<=0 ; choose t* = min(0, d2/(2 d1)) - 1
   let tst=d2.div(d1.mul(new Q(2n)));if(tst.sgn()>0)tst=Z;tst=tst.sub(ONE);
   const D=psiExact(W1,tst).sub(psiExact(W2,tst));const D2=d2.sub(new Q(2n).mul(tst).mul(d1));
   if(D.sgn()>0)counts.def33ViolExplicitT++;
   log(`    mean mis-ordered -> t*=${fmt(tst)}: psi1(t*)-psi2(t*) = ${fmt(D)} (closed form d2-2t*d1 agrees: ${D.cmp(D2)===0}); sup_t unbounded: ${r.unbounded}`);
  } else log(`    means ordered; sup_t(psi1-psi2) = ${r.unbounded?'+inf':fmt(r.sup)}${r.unbounded?'':' at t='+r.argt}`);
 }
 // negative control: replace F by the extremal itself -> must give identical laws (sup = 0), no violation
 const Wa=lawW(diffVU(G,c.side==='upper'?F0:Fu),c.n),r0=supDiff(Wa,Wa);counts.negControls++;
 const nc=!r0.unbounded&&r0.sup.sgn()===0;if(!nc)counts.negControlFails++;
 log(`  neg control (F := ${c.side==='upper'?'F0':'Fu'}): sup_t D = ${r0.unbounded?'+inf':r0.sup} -> no violation: ${nc}`);
}
// synthetic negative/boundary controls for the supDiff machinery
{const A=dist({'0':'1/2','2':'1/2'}),B=dist({'1':'1/2','3':'1/2'}); // A <=_st B: (33) holds
 const r=supDiff(A,B);counts.negControls++;if(r.unbounded||r.sup.sgn()>0)counts.negControlFails++;log(`control A<=st B: sup D=${r.unbounded?'+inf':r.sup} (expect <=0)`);
 const r2=supDiff(B,A);counts.boundary++;log(`control B vs A (means 2>1): unbounded=${r2.unbounded} (expect true)`);
 // boundary: equal means, B more variable (A<=cx B) -> 3-icx holds, finite sup <= 0
 const C=dist({'1':'1'}),Dd=dist({'0':'1/2','2':'1/2'});const r3=supDiff(C,Dd);counts.negControls++;if(r3.unbounded||r3.sup.sgn()>0)counts.negControlFails++;
 log(`control point mass 1 vs {0,2}: sup D=${r3.unbounded?'+inf':r3.sup} (expect 0)`);
 // boundary: t>=0-only reading cannot see mean order: X1={0:1/2,3:1/2}? construct E X1>E X2 but psi ordered on t>=0
 const X1=dist({'1':'1'}),X2=dist({'0':'9/10','4':'1/10'}); // E X1=1>0.4, E X1^2=1<1.6
 let okPos=true;for(const t of ['0','1/2','1','2','3','4','5'])if(psiExact(X1,Q.of(t)).cmp(psiExact(X2,Q.of(t)))>0)okPos=false;
 const r4=supDiff(X1,X2);counts.boundary++;
 log(`boundary (t>=0 reading): X1=1, X2={0:.9,4:.1}: psi1<=psi2 at t>=0 grid pts: ${okPos}; over all t in R unbounded: ${r4.unbounded}`);}
log('COUNTS '+JSON.stringify(counts));
