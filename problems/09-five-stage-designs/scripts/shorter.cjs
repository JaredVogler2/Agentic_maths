function horizons(){
  const result=[];
  for(const [p,n] of [[6,68],[10,71]]){
    const D=20n**BigInt(n), cap=D*501n/5000n;
    const x=[],y=[],bin=[[1n]];
    for(let i=1;i<=n;i++) bin.push(Array.from({length:i+1},(_,k)=>(bin[i-1][k]||0n)+(bin[i-1][k-1]||0n)));
    for(let k=0;k<=n;k++){
      const mass=p=>BigInt(p)**BigInt(k)*BigInt(20-p)**BigInt(n-k);
      x.push(mass(p)); y.push(mass(p+3));
    }
    function impossible(paths){
      let budget=cap,target=D-cap;
      for(let k=n;k>=0;k--){
        if(budget<x[k]*paths[k])return target*x[k]>budget*y[k];
        budget-=x[k]*paths[k];target-=y[k]*paths[k];
      }
      return target>0n;
    }
    let live=[1n], cuts=[];
    for(let t=1;t<=n;t++){
      let paths=bin[n].slice(),r=0;
      for(;r<=t;r++){
        for(let j=0;j<=n-t;j++)paths[j+r]-=bin[t][r]*bin[n-t][j];
        if(impossible(paths))break;
      }
      cuts.push(r-1);
      live=Array.from({length:t+1},(_,k)=>k<r?0n:(live[k]||0n)+(live[k-1]||0n));
    }
    let lower=live.reduce((a,b,k)=>a+b*x[k],0n);
    if(lower<=cap)throw Error("horizon unresolved");
    result.push("p="+p+"/20 N="+n+" cap=501/5000","cutoffs "+cuts.join(" "),"null lower "+lower+"/"+D,"PASS");
  }
  return result.join("\n")+"\n";
}
process.stdout.write(horizons());
