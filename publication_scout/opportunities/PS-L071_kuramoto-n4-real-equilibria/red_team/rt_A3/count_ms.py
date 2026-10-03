import sys
t=open(sys.argv[1]).read()
# solutions are at bracket depth 4 opening: [0, [1, [ [sol]...]]]  -> sol lists open at depth 4
d=0; n=0; boxes=[]
for ch in t:
    if ch=='[':
        d+=1
        if d==4: n+=1
    elif ch==']': d-=1
print("msolve real solutions:",n, "header:",t[:6])
