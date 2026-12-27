function check() {
  const rows=[
  [6,69,17,"4/22 8/32 13/45 19/59 25/69","5/24 9/35 13/45 17/55 25/69"],
  [10,72,83,"10/26 17/38 26/52 33/63 41/72","10/26 18/39 26/53 33/63 41/72"],
  [8,116,2,"6/20 11/30 18/44 27/62 39/86","6/20 11/30 18/44 26/60 39/86"],
  [10,114,3,"8/19 16/33 27/52 37/68 48/87","6/16 13/28 23/45 36/66 47/85"]
];
  const csv=["p0_twentieths,search_end,survivors,role,schedule,EN0,alpha,beta,cap"];
  const gcd=(a,b)=>b===0n?a:gcd(b,a%b);
  const ratio=(a,b)=>{const g=gcd(a,b);return (a/g)+"/"+(b/g);};
  const test=ok=>{if(!ok)throw Error("exact check failed");};
  function back(p,cuts,n){
    let accept=Array(n+1).fill(1n), cost=Array(n+1).fill(0n), unit=1n;
    const u=BigInt(p), v=20n-u;
    for(let t=n;t>=1;t--){
      for(let i=0;i<=(cuts.get(t)??-1);i++)accept[i]=cost[i]=0n;
      for(let i=0;i<t;i++){
        accept[i]=v*accept[i]+u*accept[i+1];
        cost[i]=v*cost[i]+u*cost[i+1]+20n*unit;
      }
      unit*=20n;
    }
    return [accept[0],cost[0],unit];
  }
  for(const [p,end,count,winner,rival] of rows){
    let previous;
    for(const code of [winner,rival]){
      const cuts=new Map(code.split(" ").map(z=>z.split("/").map(Number).reverse()));
      const n=Math.max(...cuts.keys());
      const [a,en,d]=back(p,cuts,n);
      const b=d-back(p+3,cuts,n)[0], cap=a>b?a:b;
      if(code===winner) {test(10n*cap<=d); previous=[en,d];}
      else test(10n*cap>d && 5000n*cap<=501n*d && en*previous[1]<previous[0]*d);
      csv.push([p,end,count,code===winner?"incumbent":"first improvement",code,
                ...[en,a,b,cap].map(x=>ratio(x,d))].join(","));
    }
  }
  return csv.join("\n")+"\n";
}
process.stdout.write(check());
