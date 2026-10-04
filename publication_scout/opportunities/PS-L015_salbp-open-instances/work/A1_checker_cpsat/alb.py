"""Minimal .alb reader (Otto et al. 2013 / Scholl format). Independent of any solver code."""
def read_alb(path):
    sec=None; n=c=None; t={}; prec=[]
    for line in open(path, encoding='latin-1'):
        s=line.strip()
        if not s: continue
        if s.startswith('<'):
            sec=s.lower(); 
            if sec=='<end>': break
            continue
        if sec=='<number of tasks>': n=int(s)
        elif sec=='<cycle time>': c=int(s)
        elif sec=='<task times>':
            a,b=s.split(); t[int(a)]=int(b)
        elif sec=='<precedence relations>':
            a,b=s.split(','); prec.append((int(a),int(b)))
    assert n is not None and c is not None and len(t)==n, (path,n,len(t))
    return n,c,[t[i] for i in range(1,n+1)],prec
