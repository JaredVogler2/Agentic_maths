// Exact local optimality maps for separate type I and II error limits.
// Node.js (BigInt). One common denominator, even between different horizons.
'use strict'
const scale = 20n ** 116n
const cap = scale * 501n / 5000n
const baseline = scale / 10n
const check = ok => { if (!ok) throw new Error('verification failed') }
const cells = (n, f) => Array.from({length:n}, (_,k)=>f(k))
const triangle = (n, f) => cells(n+1, t=>cells(t+1, k=>f(t,k)))
const min = (a,b) => a<b ? a : b
const max = (a,b) => a>b ? a : b
const total = row => row.reduce((a,b)=>a+b,0n)
function masses(p,n) {
    // Ordered histories, without binomial multiplicity.
    return triangle(n, (t,k) => BigInt(p)**BigInt(k) * BigInt(20-p)**BigInt(t-k)
                                * 20n**BigInt(116-t))
}
function forward(row) {
    return cells(row.length+1, k=>(row[k] || 0n)+(row[k-1] || 0n))
}
const choose = [[1n]]
while (choose.length<=116) choose.push(forward(choose.at(-1)))

// Remove a common set of histories, allow fractional rejection on the rest.
// The optimal likelihood ratio ordering is decreasing terminal count.
function shorter(p,n) {
    const x=masses(p,n)[n], y=masses(p+3,n)[n]
    function fails(counts) {
        let budget=cap, need=scale-cap
        for (let i=n;i>=0;i--) {
            const available=counts[i]*x[i]
            if (available>budget) return budget*y[i]<need*x[i]
            budget-=available
            need-=counts[i]*y[i]
        }
        return need>0n
    }
    if (fails(choose[n])) return 'fractional'
    let live=[1n]
    for(let t=1;t<=n;t++) {
        const counts=choose[n].slice()
        live=forward(live)
        for(let r=0;r<=t;r++) {
            for(let k=0;k<=n-t;k++) counts[r+k]-=choose[t][r]*choose[n-t][k]
            if(fails(counts)) break
            live[r]=0n
        }
    }
    const lower=total(live.map((a,k)=>a*x[k]))
    check(lower>cap)
    return String(lower)
}

// Exact continuation costs after each interim pass. 'ceiling' bounds
// the final cutoff, optionally fixed at that value. Set ceiling=n for a
// completely relaxed terminal decision, as in the free-horizon searches.
function penalties(x,y,n,u,v,ceiling,fixed) {
    const stop=triangle(n,(t,k)=>v*y[t][k])
    const C=cells(5,()=>[])
    const end=cells(n+1,k=>{
        const yes=u*x[n][k], no=stop[n][k]
        return k>ceiling ? yes : fixed ? no : min(yes,no)
    })
    for(let t=n-1;t>=4;t--) {
        const d=BigInt(n-t)
        C[4][t]=cells(t+1,k=>{
            end[k]+=end[k+1]
            return d*x[t][k]+end[k]
        })
    }
    for(let j=3;j>=1;j--) {
        for(let s=j+1;s<=n-4+j;s++) {
            const row=C[j+1][s].map((a,k)=>k>ceiling ? a : min(a,stop[s][k]))
            for(let t=s-1;t>=j;t--) {
                const d=BigInt(s-t)
                const next=C[j][t] ||= []
                for(let k=0;k<=t;k++) {
                    row[k]+=row[k+1]
                    const cost=row[k]+d*x[t][k]
                    if(t===s-1 || cost<next[k]) next[k]=cost
                }
            }
        }
    }
    return {C,stop}
}

function tail(p,n) {
    const x=masses(p,n), y=masses(p+3,n)
    const {C,stop}=penalties(x,y,n,0n,180n,n,false)
    let best=BigInt(n)*scale
    for(let t=1;t<=n-4;t++) {
        const future=total(choose[t].map((a,k)=>a*min(stop[t][k],C[1][t][k])))
        best=min(best,BigInt(t)*scale+future)
    }
    return best-180n*cap
}

// Search with exact counts of still-live ordered histories. All costs,
// errors and comparisons use BigInt. Times, indices and counters use Number.
function search(p,n,limit,u,v,ceiling=n,fixed=false,budget=cap) {
    const x=masses(p,n), y=masses(p+3,n)
    const {C,stop}=penalties(x,y,n,u,v,ceiling,fixed)
    const bound=limit+(u+v)*budget
    const retained=[], design=[], visits=[0,0,0,0,0]
    function finish(t,r,hist,expected,beta) {
        const end=hist.slice()
        for(let i=t+1;i<=n;i++) {
            end[i]=0n
            for(let k=i;k>r;k--) end[k]+=end[k-1]
        }
        let alpha=0n
        for(let k=n;k>r;k--) alpha+=end[k]*x[n][k]
        for(let k=r;k<=Math.min(r+n-t,ceiling,n-1);k++) {
            alpha-=end[k]*x[n][k]
            beta+=end[k]*y[n][k]
            if(beta>budget) break
            if(alpha<=budget && (!fixed || k===ceiling)) {
                retained.push({expected,alpha,beta,code:design.concat(k+'/'+n).join(' ')})
            }
        }
    }
    function visit(j,s,last,survive,reach,en,err) {
        visits[j]++
        const hist=survive.slice()
        for(let t=s+1;t<=n-5+j;t++) {
            const cost=en+BigInt(t-s)*reach
            if(cost>limit) break
            hist[t]=0n
            for(let k=t;k>0;k--) hist[k]+=hist[k-1]
            let alive=0n, future=0n, risk=err*v
            for(let k=0;k<=t;k++) {
                const count=hist[k]
                if(count===0n) continue
                alive+=count*x[t][k]
                future+=count*C[j][t][k]
            }
            // Try cutoffs upwards. The trial at a given r kills exactly
            // the remaining histories with k<=r. Earlier entries are zero.
            let beta=err
            const lo=Math.max(0,last,fixed ? ceiling-(n-t) : 0)
            const hi=Math.min(ceiling,Math.max(0,last)+t-s,t-1)
            for(let r=Math.max(0,last);r<=hi;r++) {
                const count=hist[r]
                if(count!==0n) {
                    beta+=count*y[t][r]
                    if(beta>budget) break
                    risk+=count*stop[t][r]
                    alive-=count*x[t][r]
                    future-=count*C[j][t][r]
                }
                if(r<lo || cost+risk+future>bound) continue
                const next=hist.slice()
                next.fill(0n,0,r+1)
                design.push(r+'/'+t)
                if(j===4) {
                    const expected=cost+BigInt(n-t)*alive
                    if(expected<=limit) finish(t,r,next,expected,beta)
                } else visit(j+1,t,r,next,alive,cost,beta)
                design.pop()
            }
        }
    }
    visit(1,0,-1,[1n],scale,0n,0n)
    return {retained,visits}
}

// Audit each witness by a second recursion on conditional probabilities
// with integer denominators 20^(n-t), without prefix path counts.
function backward(p,code) {
    const cuts=[]
    let r=0,n=0
    const pairs=code.split(' ')
    check(pairs.length===5)
    for (const pair of pairs) {
        const [k,t]=pair.split('/').map(Number)
        check(t>n && k>=r && k-r<=t-n && k<t)
        cuts[t]=k
        n=t
        r=k
    }
    let reject=cells(n+1,k=>BigInt(k>r)), sample=cells(n+1,()=>0n)
    const a=BigInt(20-p), b=BigInt(p)
    let unit=1n
    for(let t=n-1;t>=0;t--) {
        unit*=20n
        for(let k=0;k<=t;k++) {
            if(cuts[t]!==undefined && k<=cuts[t]) {
                reject[k]=sample[k]=0n
            } else {
                reject[k]=a*reject[k]+b*reject[k+1]
                sample[k]=unit+a*sample[k]+b*sample[k+1]
            }
        }
    }
    return [reject[0]*(scale/unit),sample[0]*(scale/unit)]
}
function validate(p,row) {
    const [alpha,expected]=backward(p,row.code)
    const [power]=backward(p+3,row.code)
    check(alpha===row.alpha && expected===row.expected && scale-power===row.beta)
}

// Compare the search with unpruned enumeration on a small nonempty case.
// Exercise unrestricted, bounded and fixed terminal cutoffs.
function tiny() {
    const n=8, p=8, budget=scale*43n/100n, limit=scale*7n
    const all=[], path=[]
    function extend(t,r) {
        if(path.length===5) {
            if(t===n) {
                const code=path.join(' ')
                const [alpha,cost]=backward(p,code)
                const [power]=backward(p+3,code)
                if(alpha<=budget && scale-power<=budget && cost<=limit) all.push({r,code})
            }
            return
        }
        for(let s=t+1;s<=n;s++) {
            for(let k=r;k<=Math.min(s-1,r+s-t);k++) {
                path.push(k+'/'+s)
                extend(s,k)
                path.pop()
            }
        }
    }
    extend(0,0)
    check(all.length>0)
    for(const [ceiling,fixed] of [[n,false],[2,false],[2,true],[3,true]]) {
        const wanted=all.filter(x=>fixed ? x.r===ceiling : x.r<=ceiling)
        const found=search(p,n,limit,13n,21n,ceiling,fixed,budget).retained
        for(const row of found) validate(p,row)
        const codes=rows=>rows.map(row=>row.code).sort().join('\n')
        check(codes(wanted)===codes(found))
    }
}

function fraction(value) {
    let a=value,b=scale
    while(b!==0n) [a,b]=[b,a%b]
    return (value/a)+'/'+(scale/a)
}
const csv=['p0_twentieths,search_end,role,schedule,EN0,alpha,beta']
const cmp=(a,b)=>a<b ? -1 : a>b ? 1 : 0
function summarize(p,n,limit,rows,count) {
    check(rows.length===count)
    for(const row of rows) {
        validate(p,row)
        check(row.expected<=limit && row.alpha<=cap && row.beta<=cap)
    }
    const feasible=rows.filter(d=>d.alpha<=baseline && d.beta<=baseline)
    check(feasible.length===1)
    const incumbent=feasible[0]
    const rivals=rows.filter(d=>d.expected<incumbent.expected)
    check(rivals.length===count-1)
    const A=d=>max(d.alpha,incumbent.alpha)
    const B=d=>max(d.beta,incumbent.beta)
    const covers=(x,y)=>A(x)<=A(y) && B(x)<=B(y)
    const winners=rivals.filter(d=>!rivals.some(t=>covers(t,d) && t.expected<d.expected))
    const corners=winners.filter(d=>!winners.some(t=>covers(t,d) && !covers(d,t)))
    check(new Set(winners.map(d=>d.expected)).size===winners.length)
    const order=(x,y)=>cmp(A(x),A(y)) || cmp(B(x),B(y))
    for(const d of [incumbent,...winners.sort(order)]) {
        const role=d===incumbent ? 'incumbent' : corners.includes(d) ? 'corner' : 'winner'
        csv.push([p,n,role,d.code,...[d.expected,d.alpha,d.beta].map(fraction)].join(','))
    }
}

function minimax(p,n,limit,count,groups) {
    shorter(p,n-1)
    const y=masses(p+3,n)[n], top=groups.at(-1)[0]
    const failure=total(y.slice(0,top+2).map((a,k)=>a*choose[n][k]))
    check(failure>cap) // Even terminal-only rejection fails for larger cutoffs.
    const rows=[]
    let previous=-1
    for(const [ceiling,fixed,u,v] of groups) {
        check(fixed ? ceiling===previous+1 : previous===-1)
        rows.push(...search(p,n,limit,u,v,ceiling,fixed).retained)
        previous=ceiling
    }
    summarize(p,n,limit,rows,count)
}
function free(p,first,truncate,limit,count,weights) {
    shorter(p,first-1)
    check(tail(p,truncate)>limit)
    const rows=[]
    for(let n=first;n<truncate;n++) {
        const [u,v]=weights.get(p+'/'+n)
        check(u>=0n && v>=0n)
        rows.push(...search(p,n,limit,u,v).retained)
    }
    summarize(p,truncate,limit,rows,count)
}
function run(input) {
    const weights=new Map(input.trim().split(/\n/).map(line=>{
        const [p,n,u,v]=line.trim().split(/\s+/)
        return [p+'/'+n,[BigInt(u),BigInt(v)]]
    }))
    tiny()
    const unit=scale/1000000n
    minimax(6,69,47737573n*unit,17,[
        [24,false,476181n,388187n],
        [25,true,30n,464n]])
    minimax(10,72,52632748n*unit,83,[
        [39,false,292194n,344381n],
        [40,true,22450n,21215n],
        [41,true,0n,982n]])
    free(8,70,116,46188982n*unit,2,weights)
    free(10,72,114,44784246n*unit,3,weights)
    return csv.join('\n')+'\n'
}
process.stdout.write(run(require('node:fs').readFileSync(process.argv[2],'utf8')))
