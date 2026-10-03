"""Decreasing speeds: for every zero-gap set Z (|Z| <= n-2) compute, symbolically, the linear part
of the n-step return map on the rotating face (no new glue created), restricted to the face's
direction space, and its characteristic polynomial.  Gap k (k=1..n) is x_{k+1}-x_k with x_1=0,
x_{n+1}=1.  One step maps zero gap k -> k+1 (k<n), n -> 1 (proved in F03)."""
import sympy as sp, itertools, sys
n=int(sys.argv[1]) if len(sys.argv)>1 else 4
r=list(sp.symbols('r1:%d'%n, positive=True))+[sp.Integer(1)]   # r_n = 1
m=n-1
def pattern(Z):
    # p_i (1-based worker i=1..n-1): i if gap i nonzero, else p_{i+1}; worker n is index n
    p=[None]*(n+1); p[n]=n
    for i in range(n-1,0,-1):
        p[i]= i if i not in Z else p[i+1]
    return p[1:n]
def linear_part(p):
    # x'_{i+1} = x_{p_i} + r_{p_i}(1 - x_n); state index k <-> x_{k+2}
    M=sp.zeros(m,m)
    for i,j in enumerate(p, start=1):  # new coordinate x'_{i+1} -> row i-1
        if j>=2: M[i-1,j-2]+=1
        M[i-1,m-1]-=r[j-1]
    return M
G=sp.zeros(n,m)   # delta gaps from delta x
for k in range(1,n+1):
    if k<=m: G[k-1,k-1]+=1          # +x_{k+1}
    if 2<=k: G[k-1,k-2]-=1          # -x_k
res={}
for size in range(0,n-1):
    for Z in itertools.combinations(range(1,n+1),size):
        Zs=set(Z); M=sp.eye(m)
        Zk=set(Zs)
        for step in range(n):
            M=linear_part(pattern(Zk))*M
            Zk={k+1 if k<n else 1 for k in Zk}
        assert Zk==Zs
        rows=[G[k-1,:] for k in Zs]
        B=sp.Matrix.vstack(*rows).nullspace() if rows else [sp.eye(m)[:,i] for i in range(m)]
        B=sp.Matrix.hstack(*B)
        MB=sp.simplify(M*B)
        C=sp.simplify((B.T*B).inv()*B.T*MB)
        assert sp.simplify(B*C-MB)==sp.zeros(*MB.shape), "face not invariant"
        lam=sp.Symbol('lam'); cp=sp.factor(sp.expand(C.charpoly(lam).as_expr()))
        res[Z]=cp
        print('Z=',Z,'dim',C.shape[0],' charpoly:',cp,flush=True)
