"""Read buckygen planar_code output (dual, -d: cubic plane graphs) and extract faces."""
import sys, struct

def read_planar_code(stream):
    """Yield adjacency (rotation) lists, 0-based, for each graph in a planar_code stream (1-byte entries)."""
    data = stream.read()
    hdr = b">>planar_code<<"
    pos = len(hdr) if data.startswith(hdr) else 0
    n_data = len(data)
    while pos < n_data:
        n = data[pos]; pos += 1
        if n == 0:  # 2-byte format (not expected for v<=255)
            raise ValueError("2-byte planar code not supported")
        adj = []
        for _ in range(n):
            row = []
            while True:
                x = data[pos]; pos += 1
                if x == 0: break
                row.append(x - 1)
            adj.append(row)
        yield adj

def faces_of(adj):
    """Trace faces of a plane graph given rotation system. Returns list of vertex cycles."""
    seen = set()
    faces = []
    pos = {}
    for u, row in enumerate(adj):
        for i, w in enumerate(row):
            pos[(u, w)] = i
    for u, row in enumerate(adj):
        for w in row:
            if (u, w) in seen: continue
            face = []
            a, b = u, w
            while (a, b) not in seen:
                seen.add((a, b))
                face.append(a)
                # next edge: at b, take the neighbour after a in b's rotation
                i = pos[(b, a)]
                c = adj[b][(i + 1) % len(adj[b])]
                a, b = b, c
            faces.append(face)
    return faces
