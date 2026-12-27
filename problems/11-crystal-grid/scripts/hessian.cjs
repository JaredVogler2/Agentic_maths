// Continuous local stability under fixed-period displacements. See HESSIAN.md.
// Exact fixed-point interval arithmetic. Node 18+ or another BigInt JavaScript engine.
// All endpoints are scaled integers. No library trigonometric or Ewald routines.
function stability(maxPeriod=24) {
  test(Number.isInteger(maxPeriod) && maxPeriod>=1 && maxPeriod<=24);
  const S=10n**60n;
  function test(b){if(!b)throw Error("certificate failure");}
  function floor(a,b){test(b>0n); return a/b-(a<0n && a%b?1n:0n);}
  const rat=(n,d=1)=>[floor(BigInt(n)*S,BigInt(d)),-floor(-BigInt(n)*S,BigInt(d))];
  const zero=rat(0),one=rat(1);
  const plus=([a,b],[c,d])=>[a+c,b+d];
  const neg=([a,b])=>[-b,-a];
  const sub=(x,y)=>plus(x,neg(y));
  function times([a,b],n){const m=BigInt(n);return m<0n?[b*m,a*m]:[a*m,b*m];}
  const div=([a,b],n)=>[floor(a,BigInt(n)),-floor(-b,BigInt(n))];
  function mul([a,b],[c,d]){
    const p=a*c,q=a*d,r=b*c,s=b*d;
    let l=p<q?p:q, u=p>q?p:q;
    if(r<l)l=r;if(r>u)u=r;if(s<l)l=s;if(s>u)u=s;
    return [floor(l,S),-floor(-u,S)];
  }
  const inv=([a,b])=>[floor(S*S,b),-floor(-S*S,a)];
  function sqrt([a,b]){
    function root(y){
      test(y>=0n); if(!y)return 0n;
      let z=y,t=(y+1n)/2n;while(t<z){z=t;t=(t+y/t)/2n;}return z;
    }
    return [root(a*S),root(b*S)+1n];
  }
  const sq=x=>mul(x,x), cube=x=>mul(sq(x),x);
  function atanInv(n){
    let a=zero,d=BigInt(n);
    for(let j=0;j<65;j++){
      a=plus(a,times(rat(1,d*BigInt(2*j+1)),j%2?-1:1));d*=BigInt(n*n);
    }
    return plus(a,[-1n,1n]);
  }
  const pi=sub(times(atanInv(5),16),times(atanInv(239),4));
  const invRootPi=inv(sqrt(pi));
  function expMinus(x){
    // x in [0,64], reduce to [0,1/16]. Taylor through degree 40.
    test(x[0]>=0n && x[1]<=64n*S);
    const y=neg(div(x,1024));let u=one;
    for(let j=40;j;j--)u=plus(one,div(mul(u,y),j));
    u=plus(u,[-1n,1n]);
    for(let j=0;j<10;j++)u=sq(u);
    return u;
  }
  function erfcRoot(n){
    let sum=zero,term=one;
    for(let j=0;j<=280;j++){
      sum=plus(sum,div(term,2*j+1));
      term=div(times(term,-n),j+1);
    }
    // The first omitted term bounds the alternating tail.
    test(term[0]>=-2n && term[1]<=2n);
    return sub(one,mul(times(sqrt(rat(n)),2),mul(invRootPi,plus(sum,[-2n,2n]))));
  }
  const cosCache=new Map();
  function cos(k,d){
    let a=Math.abs(k)%(2*d);a=Math.min(a,2*d-a);
    const key=a+"/"+d;
    if(!cosCache.has(key)){
      const t=neg(sq(div(times(pi,a),d)));let u=one;
      for(let j=55;j>=1;j--)u=plus(one,div(mul(u,t),2*j*(2*j-1)));
      cosCache.set(key,plus(u,[-1n,1n]));
    }
    return cosCache.get(key);
  }
  const L=rat(39,10), KE=rat(14399645351950543n,1000000000000000n);
  const basis=[[0,1,1],[1,0,1],[1,1,0],[0,0,0],[1,1,1]],Z=[-2,-2,-2,2,4];
  const pot=[[rat(138877,100),rat(36262,100000),rat(175)],
             [rat(195239,100),rat(33685,100000),rat(1922,100)],
             [rat(45907279,10000),rat(261,1000),zero]];
  const dot=(v,w)=>v[0]*w[0]+v[1]*w[1]+v[2]*w[2], norm=v=>dot(v,v);
  const axes=[[0,0],[0,1],[0,2],[1,1],[1,2],[2,2]];
  const empty=()=>Array(6).fill(zero);
  const grid=()=>Array.from({length:15},()=>Array(15).fill(zero));
  const parity=v=>Math.abs(v[0]%2)+2*Math.abs(v[1]%2)+4*Math.abs(v[2]%2);
  const pairs=[];
  const rad=new Map();
  function radial(i,j,n){
    const key=1000*(5*i+j)+n;
    if(rad.has(key))return rad.get(key);
    const x=sqrt(rat(n)),r=mul(div(L,2),x),rinv=inv(r),ex=mul(invRootPi,expMinus(rat(n)));
    const Q=times(KE,Z[i]*Z[j]), P=mul(cube(rinv),plus(erfcRoot(n),mul(times(x,2),ex)));
    let t=neg(mul(Q,P)),u=mul(Q,plus(times(P,3),times(mul(cube(inv(div(L,2))),ex),4)));
    if(i<3 && 1521*n<=40000){
      const [A,rho,C]=pot[Math.max(0,j-2)];
      const v=mul(mul(A,inv(rho)),expMinus(mul(r,inv(rho))));
      const W=mul(C,sq(sq(sq(rinv))));
      t=plus(t,sub(times(W,6),mul(v,rinv)));
      u=plus(u,sub(mul(v,plus(inv(rho),rinv)),times(W,48)));
    }
    rad.set(key,[t,u]);return [t,u];
  }
  for(let i=0;i<5;i++)for(let j=i;j<5;j++){
    let mask=parity(basis[j].map((v,d)=>v-basis[i][d])),real=[];
    for(let a=-6;a<=6;a++)for(let b=-6;b<=6;b++)for(let c=-6;c<=6;c++){
      const v=[a,b,c],n=norm(v);if(!n||n>=49||parity(v)!==mask)continue;
      const [t,u]=radial(i,j,n);
      real.push([v,axes.map(([a,b])=>plus(a===b?t:zero,div(times(u,v[a]*v[b]),n)))]);
    }
    pairs.push({i,j,mask,real});
  }
  const rscale=mul(times(pi,4),mul(KE,inv(cube(L))));
  const tails=[-S/10000000000n,S/10000000000n];
  function blocks(q,d){
    const fourier=Array.from({length:8},empty),cache=new Map();
    for(let a=-4;a<=4;a++)for(let b=-4;b<=4;b++)for(let c=-4;c<=4;c++){
      let h=[a,b,c],v=h.map((w,k)=>d*w+q[k]),n=norm(v);
      if(!n||n>=16*d*d)continue;
      if(!cache.has(n))cache.set(n,mul(rscale,expMinus(div(times(sq(pi),n),4*d*d))));
      const u=cache.get(n),row=fourier[parity(h)];
      axes.forEach(([s,t],k)=>{row[k]=plus(row[k],div(times(u,v[s]*v[t]),n));});
    }
    let M=grid();
    for(let {i,j,mask,real} of pairs){
      const row=empty();
      for(let a=0;a<8;a++){
        let z=mask&a,sign=((z^(z>>1)^(z>>2))&1)?-1:1;
        for(let k=0;k<6;k++)row[k]=plus(row[k],times(fourier[a][k],sign*Z[i]*Z[j]));
      }
      for(let [v,vals] of real){
        const w=cos(dot(q,v),d);
        for(let k=0;k<6;k++)row[k]=sub(row[k],mul(w,vals[k]));
      }
      axes.forEach(([a,b],k)=>{
        const entry=plus(row[k],tails);
        M[3*i+a][3*j+b]=M[3*i+b][3*j+a]=M[3*j+b][3*i+a]=M[3*j+a][3*i+b]=entry;
      });
    }
    return M;
  }
  const gamma=blocks([0,0,0],1);
  // Compare three unnormalized directions with the independent 2x2x2
  // supercell calculation in bridge.cjs. The basis phases of these
  // two moving oxygens coincide, so the common phase cancels.
  function compare(q,expected){
    const B=blocks(q,2);
    function element(i,j){
      let x=B[i][j];
      if(i===j)for(let t=0;t<5;t++)x=sub(x,gamma[i][3*t+j%3]);
      return x;
    }
    const val=sub(plus(element(1,1),element(3,3)),times(element(1,3),2));
    const diff=sub(val,rat(expected,100000000));
    test(diff[0]>-S/100000000n && diff[1]<S/100000000n);
  }
  compare([0,0,0],3657297063);
  compare([1,1,0],368714720);
  compare([1,1,1],349793534);
  function check(q,d){
    const atZero=norm(q)===0,M=atZero?gamma.map(row=>row.slice()):blocks(q,d);
    for(let i=0;i<15;i++)for(let j=0;j<15;j++){
      let v=M[i][j];
      if(Math.floor(i/3)===Math.floor(j/3))
        for(let t=0;t<5;t++)v=sub(v,gamma[i][3*t+j%3]);
      if(i===j)v=sub(v,rat(1,100));
      if(atZero && i%3===j%3)v=plus(v,rat(1,500));
      M[i][j]=v;
    }
    const size=atZero?12:15;
    for(let k=0;k<size;k++){
      test(M[k][k][0]>0n);
      let w=inv(M[k][k]);
      for(let i=k+1;i<size;i++){
        let factor=mul(w,M[k][i]);
        for(let j=i;j<size;j++)M[i][j]=sub(M[i][j],mul(factor,M[k][j]));
      }
    }
  }
  const gcd=(a,b)=>b?gcd(b,a%b):a;
  const report=["denominator,new_classes,cumulative_classes,verified_lower_eV_per_A2"];
  let total=0;
  for(let d=1;d<=maxPeriod;d++){
    let classes=0;
    for(let a=0;2*a<=d;a++)for(let b=a;2*b<=d;b++)for(let c=b;2*c<=d;c++){
      if(gcd(d,gcd(a,gcd(b,c)))!==1)continue;
      try {check([a,b,c],d);} catch(e){throw Error("Uncertified at "+[a,b,c]+"/"+d);}
      classes++;
    }
    total+=classes;report.push([d,classes,total,"0.01"].join(","));
  }
  return report.join("\n")+"\n";
}
process.stdout.write(stability(process.argv[2]===undefined?24:Number(process.argv[2])));
