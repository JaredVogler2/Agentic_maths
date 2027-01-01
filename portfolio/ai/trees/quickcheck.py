"""A five-label example. This check needs only the standard library."""
from fractions import Fraction as F


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    # At step 1 the masses are 1/3 and four copies of 1/6.
    # At step 2 they are 2/3 and 1/3. Later steps are deterministic.
    p = (F(1,3),)+(F(1,6),)*4
    q = (F(2,3),F(1,3))
    B = D = 25
    all_nodes = [((i,),x) for i,x in enumerate(p)]
    for t in range(2,D+1):
        for i,x in enumerate(p):
            for j,y in enumerate(q):
                all_nodes.append(((i,j)+(0,)*(t-2),x*y))
    tree = sorted(all_nodes,key=lambda pair:-pair[1])[:B]
    assert [v for v,_ in tree]==[(0,)*t for t in range(1,D+1)]
    # One possible dependence puts the entire leading row in column 2.
    coupling = [(i,int(i==0),x) for i,x in enumerate(p)]
    assert tuple(sum(x for _,j,x in coupling if j==c) for c in range(2))==q
    first_only = p[0]
    pressure = sum(x*(0 if i else (1 if j else D)) for i,j,x in coupling)
    assert first_only==pressure==F(1,3)
    # Protect every first label and extend its common child to depth five.
    depth = B//len(p)
    guaranteed = 1+(depth-1)*q[0]
    assert guaranteed/pressure==11
    print("PASS: 25 nodes. Product tree worst mean = 1/3. A feasible alternative guarantees 11/3.")


if __name__ == "__main__":
    main()
