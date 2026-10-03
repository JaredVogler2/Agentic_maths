import sys, random
from gmpy2 import mpq
from interchange import coeffs12
N=int(sys.argv[1]) if len(sys.argv)>1 else 15
random.seed(3)
vals=[mpq(1,50),mpq(1,10),mpq(1,4),mpq(1,2),mpq(9,10),mpq(1),mpq(11,10),mpq(3,2),mpq(2),mpq(3),mpq(5),mpq(10),mpq(40)]
pairs=[(x,y) for x in vals for y in vals if x!=y]+[(mpq(random.randint(1,300),random.randint(1,40)),mpq(random.randint(1,300),random.randint(1,40))) for _ in range(40)]
stat={'a>b':[0,0],'a<b':[0,0]}; ex={'a>b':[],'a<b':[]}
for a,b in pairs:
    if a==b: continue
    k='a>b' if a>b else 'a<b'
    C=coeffs12(a,b,N); c=max(b/a,(b+1)/(a+1))
    for m,(A,B,A2,B2) in C.items():
        stat[k][0]+=1
        if not (A2>=0 and c*A2-B2>=0):
            stat[k][1]+=1
            if len(ex[k])<5: ex[k].append((float(a),float(b),m))
print('N',N,'(states, D12-fail at r=max(c0,c1))',stat); print(ex)
