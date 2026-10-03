"""Does any failure in [2k+1, N'+50] depend on an exact tie I(i)==I(j)? (strict vs non-strict reading of >c)
For each n, compare failure with '<=' versus '<'."""
import json
def Nseq(k,M):
    N=[2**m for m in range(min(k,M+1))]
    for m in range(k,M+1): N.append(sum(N[m-k:m]))
    return N
tail={json.loads(l)['k']:json.loads(l) for l in open('tail_mp_3-40.log') if l.startswith('{')}
diff=0; cnt=0; ties=0
for k in range(3,41):
    Np=tail[k]['N_prime_A']; N=Nseq(k,Np+60)
    for conv in 'FC':
        for n in range(2*k+1, Np+51):
            h=n//2 if conv=='F' else (n+1)//2
            P=[N[i-1]*N[n-i] for i in range(1,h+1)]  # P[i-1]
            le=lt=False; best=None
            for i in range(1,h+1):
                p=P[i-1]
                if best is not None:
                    if p<=best: le=True
                    if p<best: lt=True
                    if p==best: ties+=1
                if i>=2*k+1 and (i-1)%k==0: best=p if best is None else max(best,p)
            cnt+=1; diff+=(le!=lt)
print(f"(k,conv,n) cases {cnt}; cases where strict/non-strict readings differ {diff}; exact ties with running max {ties}")
