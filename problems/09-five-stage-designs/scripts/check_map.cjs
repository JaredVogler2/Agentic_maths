// Recheck the published schedules by independent five-cohort convolution.
// Run in the problem directory. Print a local chart only after every check.
"use strict";
const fs=require("node:fs");
const need=(b,m)=>{if(!b)throw Error(m);};
const csv=fs.readFileSync("results/separate.csv","utf8").trim().split(/\r?\n/);
const header=csv.shift();
need(header==="p0_twentieths,search_end,role,schedule,EN0,alpha,beta","schema");
function evaluate(looks,p){
  const N=looks.at(-1)[1],d=20n**BigInt(N);
  let live=[1n],en=0n,t=0;
  const sum=xs=>xs.reduce((a,b)=>a+b,0n);
  for(const [cut,next] of looks){
    const size=next-t;
    en+=BigInt(size)*sum(live)*20n**BigInt(N-t);
    let choose=1n;
    const passed=Array(next+1).fill(0n);
    for(let j=0;j<=size;j++){
      const weight=choose*p**BigInt(j)*(20n-p)**BigInt(size-j);
      for(let i=Math.max(0,cut+1-j);i<=t;i++)passed[i+j]+=weight*live[i];
      choose=choose*BigInt(size-j)/BigInt(j+1);
    }
    live=passed;t=next;
  }
  return {d,reject:sum(live),en};
}
const groups=new Map();
let minRise=Infinity,minRoom=Infinity;
for(const row of csv){
  const [p,end,role,schedule,en,alpha,beta]=row.split(",");
  const looks=schedule.split(" ").map(z=>z.split("/").map(Number));
  need(looks.length===5&&looks.at(-1)[1]<=+end,"calendar");
  let prev=0,last=0;
  for(const [c,t] of looks){
    need(Number.isInteger(c)&&Number.isInteger(t)&&t>last&&c>=prev&&c-prev<=t-last,"look");
    minRise=Math.min(minRise,c-prev);minRoom=Math.min(minRoom,t-last-c+prev);
    prev=c;last=t;
  }
  const a=evaluate(looks,BigInt(p)),b=evaluate(looks,BigInt(p)+3n);
  for(const [str,n] of [[en,a.en],[alpha,a.reject],[beta,b.d-b.reject]]){
    const [u,v]=str.split("/").map(BigInt);
    need(v>0n&&u*a.d===v*n,"mismatched schedule metrics");
  }
  need(a.reject*5000n<=a.d*501n&&(b.d-b.reject)*5000n<=a.d*501n,"error");
  const key=p+"/"+end;
  if(!groups.has(key))groups.set(key,[]);
  groups.get(key).push({role,a:a.reject,b:b.d-b.reject,d:a.d,en:a.en});
}
need(minRise===3&&minRoom===1,'winner increments');
const keys=["6/69","10/72","8/116","10/114"];
need(groups.size===4&&keys.every(k=>groups.has(k))&&csv.length===26,"benchmarks");
const high=(x,y)=>x>y?x:y;
for(const [i,key] of keys.entries()){
  const [base,...rest]=groups.get(key);
  need(base.role==="incumbent"&&high(base.a,base.b)*10n<=base.d,"base");
  const caps=rest.map(v=>{
    need(v.en*base.d<base.en*v.d&&high(v.a,v.b)*10n>v.d,"rival");
    return {a:high(base.a*v.d,v.a*base.d),b:high(base.b*v.d,v.b*base.d),
            d:v.d*base.d,role:v.role};
  });
  const corners=caps.filter(v=>v.role==="corner");
  need(corners.length===[3,2,1,2][i],"count");
  const covers=(s,t)=>s.a*t.d<=t.a*s.d&&s.b*t.d<=t.b*s.d;
  for(const t of caps){
    need(corners.some(v=>covers(v,t)),"uncovered rival");
    if(t.role==="corner")need(!caps.some(v=>v!==t&&covers(v,t)&&!covers(t,v)),"not minimal");
  }
}

// Only rendering uses floating point. Coordinates are relative to 0.10.
const out=console.log;
const shades=["#e4e9ef","#64cbbd","#f7af6a"];
const label=(x,y,s,f=15,w=400,anchor="middle")=>
  out('<text x="'+x+'" y="'+y+'" font-size="'+f+'" font-weight="'+w+'" text-anchor="'+anchor+'">'+s+'</text>');
function rect(x,y,w,h,c){
  out('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>');
}
out('<svg xmlns="http://www.w3.org/2000/svg" width="974" height="838" viewBox="0 0 974 838" role="img" aria-labelledby="title desc">');
out('<title id="title">Stability of four five-stage benchmark schedules</title>');
out('<desc id="desc">Changes in the two error caps relative to 0.10 in units of 0.00001. In the lower right panel an improvement requires increasing both caps.</desc>');
rect(0,0,974,838,"#ffffff");
out('<g fill="#162e48" font-family="Arial, sans-serif">');
label(40,38,"When does a cheaper schedule become feasible?",27,700,"start");
label(40,68,"Both axes show changes from 0.10 in units of 0.00001. The dot marks the original limits.",17,400,"start");
["Incumbent infeasible","Incumbent optimal","Cheaper design feasible"].forEach((s,j)=>{
  rect(42+j*300,89,22,16,shades[j]);
  label(74+j*300,103,s,16,500,"start");
});
const titles=["Minimax · p₀ = 0.30 · N = 69","Minimax · p₀ = 0.50 · N = 72",
              "Minimum EN₀ · p₀ = 0.40","Minimum EN₀ · p₀ = 0.50"];
const unit=(n,d)=>Math.min(40,Math.max(0,20+10000*Number(10n*n-d)/Number(d)));
for(const [i,key] of keys.entries()){
  const x=94+460*(i%2),y=172+340*Math.floor(i/2),w=360,h=222;
  label(x+w/2,y-18,titles[i],18,700);
  rect(x,y,w,h,shades[0]);
  const [base,...rows]=groups.get(key);
  for(const v of [base,...rows.filter(v=>v.role==="corner")]){
    const cx=Math.max(unit(base.a,base.d),unit(v.a,v.d));
    const cy=Math.max(unit(base.b,base.d),unit(v.b,v.d));
    const left=+(w*cx/40).toFixed(3),height=+(h*(40-cy)/40).toFixed(3);
    rect(+(x+left).toFixed(3),y,+(w-left).toFixed(3),height,shades[v===base?1:2]);
  }
  for(let j=0;j<=4;j++){
    const t=10*j-20,a=x+j*w/4,b=y+(4-j)*h/4;
    label(a,y+h+21,t);label(x-12,b+5,t,15,400,"end");
    out('<path stroke="#16344d" stroke-opacity="'+(j===2?".45":".18")+'" d="M'+a+' '+y+'v'+h+'M'+x+' '+b+'h'+w+'"/>');
  }
  label(x+w/2,y+h+47,"Type I cap change",16);
  out('<g transform="translate('+(x-56)+' '+(y+h/2)+') rotate(-90)">');
  label(0,0,"Type II cap change",16);out("</g>");
  out('<circle cx="'+(x+w/2)+'" cy="'+(y+h/2)+'" r="5" stroke="white" stroke-width="2" fill="#162e48"/>');
}
label(40,819,"Local view only. Exact rational thresholds and the full parameter ranges are in the accompanying table.",15,400,"start");
out("</g></svg>");
