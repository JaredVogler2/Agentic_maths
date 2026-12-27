// All-wave stability. See ALL_WAVES.md. Interval Ewald kernel adapted from hessian.cjs.
// Exact fixed-point interval arithmetic. Node 18+ or another BigInt JavaScript engine.
// All endpoints are scaled integers. No library trigonometric or Ewald routines.
function allWaves() {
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
      if(!n||n>=16*d*d||(!a&&!b&&!c))continue; // Drop positive h=0 term.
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
  function absolute([a,b]){return a< -b?-a:b;}
  function power(x,p){
    let t=one;
    for(let j=0;j<p;j++)t=mul(t,x);
    return t;
  }
  // Direct-space operator derivative divided by p!, any real unit direction.
  function directBound(p){
    let rows=Array(5).fill(0n);
    for(let {i,j,real} of pairs){
      let value=0n;
      for(let [v,vals] of real){
        const [a,b,c,d,e,f]=vals.map(absolute);
        const u=[a+b+c,b+d+e,c+e+f].reduce((a,b)=>a>b?a:b);
        const factor=power(mul(pi,sqrt(rat(norm(v)))),p);
        value+=div(mul([u,u],factor),p===4?24:120)[1];
      }
      rows[i]+=value;if(i!==j)rows[j]+=value;
    }
    return rows.reduce((a,b)=>a>b?a:b)+S;
  }
  // Cauchy's estimate for the smooth reciprocal part.
  function reciprocalBound(p,m){
    let sum=0n;
    for(let a=-4;a<=4;a++)for(let b=-4;b<=4;b++)for(let c=-4;c<=4;c++){
      if(!a&&!b&&!c)continue;
      let n=norm([a,b,c].map(x=>x*m+(x<0?1:0)));
      const r2=rat(n,m*m),u=times(inv(sqrt(r2)),2);
      sum+=times(mul(power(u,p),expMinus(mul(rat(61,100),r2))),196)[1];
    }
    return sum+S;
  }
  test(times(rscale,32)[1]<98n*S);
  test(div(sq(pi),16)[0]>rat(61,100)[1]);
  const d4=directBound(4),d5=directBound(5);
  test(d4+reciprocalBound(4,8)<30000n*S);
  test(d5+reciprocalBound(5,4)<100000n*S);
  test(d5+reciprocalBound(5,2)<660000n*S);
  // Elementary interval checks on the one-dimensional interpolation constants.
  const LagrangeScale=1024n;
  for(let i=0n;i<LagrangeScale;i++){
    const r=LagrangeScale,fac=[0n,1n,2n,3n,4n].map(j=>{
      const v=i-r*j/4n;
      return v<0n?-v:v+1n;
    });
    const product=fac.reduce((x,y)=>x*y);
    test(250n*product<r**5n);
    const sum=[1n,4n,6n,4n,1n].reduce((v,c,j)=>v+c*(product/fac[j]),0n);
    test(10n*256n*sum<23n*24n*r**4n);
  }
  const T=[[36,0,0,0,0],[-39,144,-108,48,-9],[26,-128,240,-128,26],[-9,48,-108,144,-39],[0,0,0,0,36]];
  for(let i=0;i<=4;i++)for(let j=0;j<=4;j++){
    let n=0;
    for(let k=0;k<=4;k++)n+=T[i][k]*[1,4,6,4,1][j]*k**j*(4-k)**(4-j);
    test(n===(i===j?36*256:0));
  }
  const cache=new Map();
  function sample(q,d){
    const key=q.map(x=>x*(1024/d)).join(",");
    if(!cache.has(key)){
      const M=blocks(q,d),out=[];
      for(let i=0;i<15;i++)for(let j=i;j<15;j++){
        let v=M[i][j];
        if(Math.floor(i/3)===Math.floor(j/3)){
          for(let t=0;t<5;t++)v=sub(v,gamma[i][3*t+j%3]);
        }
        out.push(v);
      }
      cache.set(key,out);
    }
    return cache.get(key);
  }
  function check(entries,margin,size=15){
    const M=grid();
    let index=0;
    for(let i=0;i<15;i++)for(let j=i;j<15;j++){
      let v=entries[index++];
      M[i][j]=i===j?sub(v,margin):v;
    }
    for(let k=0;k<size;k++){
      test(M[k][k][0]>0n);
      const w=inv(M[k][k]);
      for(let i=k+1;i<size;i++){
        const factor=mul(w,M[k][i]);
        for(let j=i;j<size;j++)M[i][j]=sub(M[i][j],mul(factor,M[k][j]));
      }
    }
  }
  check(sample([0,0,0],1),zero,12);
  function box(a,b,c,n){
    let nodes=[];
    for(let k=0;k<=4;k++)for(let j=0;j<=4;j++)for(let i=0;i<=4;i++)
      nodes.push(sample([4*a+i,4*b+j,4*c+k],4*n));
    for(let stride of [1,5,25])nodes=nodes.map((A,i)=>{
      const slot=Math.floor(i/stride)%5;
      if(!slot||slot===4)return A;
      const row=Array(120).fill(zero);
      for(let k=0;k<5;k++){
        const v=nodes[i+(k-slot)*stride],t=T[slot][k];
        for(let l=0;l<120;l++)row[l]=plus(row[l],times(v[l],t));
      }
      return row.map(v=>div(v,36));
    });
    const upper=c+1, M=4*upper<=n?100000:660000;
    const error=rat(35*M,1000n*BigInt(n)**5n);
    const lower=n===256?12:upper*upper;
    for(const mat of nodes)check(mat,plus(error,rat(lower,n*n)));
    return [a,b,c,n,M,lower,n*n,nodes.length].join(",");
  }
  const rows=["a,b,c,n,derivative_bound,lower_num,lower_den,controls"];
  for(let n of [8,16,32,64,128,256]){
    for(let c=1;c<=(n===8?3:1);c++)for(let b=0;b<=c;b++)for(let a=0;a<=b;a++)
      rows.push(box(a,b,c,n));
  }
  test(cache.size===3230 && rows.length===35);
  test(12*256**2-18*30000>256**2);
  return rows.join("\n")+"\n";
}
process.stdout.write(allWaves());
