"""Check that the two-layer lattice L (edge list as in work/common.py) embeds as a spanning subgraph of the
matching lattice S* (Z^2 with nearest + diagonal neighbours) via phi(x,y,0)=(x-y,x+y), phi(x,y,1)=(x-y,x+y+1),
and that open copies of one S-vertex are always connected (vertical edge) => eta-clusters = projections of L-clusters."""
R = 12
V = [(x, y, k) for x in range(-R, R) for y in range(-R, R) for k in (0, 1)]
def phi(v):
    x, y, k = v
    return (x - y, x + y + k)
E = []
for (x, y, k) in V:
    E.append(((x, y, k), (x + 1, y, k))); E.append(((x, y, k), (x, y + 1, k)))
    if k == 0: E.append(((x, y, 0), (x, y, 1)))
    else: E.append(((x, y, 1), (x + 1, y, 0))); E.append(((x, y, 1), (x, y + 1, 0)))
imgs = [phi(v) for v in V]
assert len(set(imgs)) == len(imgs), 'not injective'
bad = [e for e in E if max(abs(phi(e[0])[0] - phi(e[1])[0]), abs(phi(e[0])[1] - phi(e[1])[1])) != 1]
print(f'vertices checked {len(V)}, edges checked {len(E)}, injective True, non-S*-adjacent edges: {len(bad)}')
# surjectivity onto a window
win = {(a, b) for a in range(-5, 6) for b in range(-5, 6)}
print('window of S* covered:', win <= set(imgs))
