"""Negative/positive controls for the exact enumerators in game.py."""
import random
from fractions import Fraction as Fr
from game import support_enum, vertex_enum, build, shift_pos
I4=[[1 if i==j else 0 for j in range(4)] for i in range(4)]
e=support_enum(I4,I4); print("4x4 coordination game: support-enum NE =",len(e),"(expected 2^4-1=15); vertex-enum",vertex_enum(I4,I4))
D=[[1]*6 for _ in range(4)]
print("4x6 constant (degenerate) game: vertex-enum degenerate flag =",vertex_enum(D,D)[2])
random.seed(20261004); counts=[]
for t in range(30):
    A=[[random.randint(1,1000) for _ in range(6)] for _ in range(4)]; B=[[random.randint(1,1000) for _ in range(6)] for _ in range(4)]
    s=len(support_enum(A,B)); nvP,nvQ,deg,pc=vertex_enum(A,B); counts.append((s,pc-1,deg))
print("30 random 4x6 games (support-enum NE, vertex-enum NE, degenerate):",counts)
print("all odd & agree:",all(a==b and a%2==1 for a,b,dg in counts if not dg))
A,B,npairs=build('id'); A,B=shift_pos(A,B)
print("identity labeling of Q (no swap): support-enum NE =",len(support_enum(A,B)),"vertex-enum",vertex_enum(A,B))
