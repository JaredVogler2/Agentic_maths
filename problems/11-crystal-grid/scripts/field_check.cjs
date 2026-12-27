// Floating-point cross-check only. The integer verifiers provide the enclosures.
function cross(){
  const pi=Math.PI, a=3.9, K=14.399645351950543, sr=[0,0,0],ti=[2,2,2];
  const O=[[2,2,0],[0,2,2],[2,0,2]], inv=1/Math.sqrt(pi);
  function erfc(x){
    if(x>6)return 0;
    let t=x,s=t;
    for(let j=1;j<=140;j++){t*=2*x*x/(2*j+1);s+=t;}
    return 1-2*inv*Math.exp(-x*x)*s;
  }
  // Signed, unfolded coordinates. Scan images without orbit reduction.
  function field(u,v,source,probe,alpha,onlyDirect=false) {
    const q=u.map((x,i)=>(x-v[i])/4);
    let D=0,F=0,B=0;
    for(let i=-7;i<=7;i++)for(let j=-7;j<=7;j++)for(let k=-7;k<=7;k++){
      const r=a*Math.hypot(q[0]+i,q[1]+j,q[2]+k);
      if(r===0){if(!onlyDirect)D-=2*alpha*inv;}
      else{
        D+=erfc(alpha*r)/r;
        if(source===-2&&r<=10)B+=probe===2?1952.39*Math.exp(-r/.33685)-19.22/r**6:4590.7279*Math.exp(-r/.261);
      }
      const l=i*i+j*j+k*k;
      if(!onlyDirect&&l)F+=Math.cos(2*pi*(q[0]*i+q[1]*j+q[2]*k))*Math.exp(-l*(pi/(a*alpha))**2)/(pi*a*l);
    }
    return source*probe*K*(D+F)+B;
  }
  function W(u,z){
    return [sr,ti,...O].reduce((w,v,i)=>w+field(u,v,[2,4,-2,-2,-2][i],z,.72),0);
  }
  const diff=(u,z)=>W(u,z)-W(z===2?sr:ti,z);
  const L=diff(ti,2)+diff(sr,4);
  const logs=[];
  function log(name,n){logs.push(name+' '+n.toFixed(8));}
  log('exchange linear',L);
  log('exchange lower',L-8*K*.43*inv-field(sr,ti,2,2,.43,true));
  log('fully reversed',L+field(sr,sr,2,2,.72)-field(sr,ti,2,2,.72));
  for(let [z,sites] of [[2,['222','001','002']],[4,['000','001','002','011','111','112']]]){
    for(let name of sites){
      const u=name.split('').map(Number);
      const delta=name==='222'?0:name==='000'?2:z;
      const square=name==='222'?-8:name==='000'?16:2*z*z;
      let E=diff(u,z)-K*.55*inv*square-field(u,sr,2,delta,.55,true)-field(u,ti,4,delta,.55,true);
      if(z===2&&name==='001')E+=1.10;
      log((z===2?'Sr ':'Ti ')+name,E);
    }
  }
  return logs.join('\n')+'\n';
}
const report=cross();
const intervals=[[65170099,65170118],[31749915,31749936],[35110113,35110137],[11941330,11941358],[561547,561579],[4128610,4128642],[14915990,14916049],[6015574,6015637],[599171,599234],[11060858,11060921],[2889463,2889526],[15103581,15103644]];
const rows=report.trim().split("\n");
if(rows.length!==intervals.length)throw Error("unexpected row count");
rows.forEach((row,i)=>{
  const x=Number(row.split(" ").pop())*1e6;
  if(!(intervals[i][0]<=x && x<=intervals[i][1]))throw Error(row);
});
process.stdout.write(report);
