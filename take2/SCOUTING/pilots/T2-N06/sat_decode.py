"""sat_decode.py n L cadical_output -> prints the word (letters 1..9, a=10, ...) from the model."""
import sys
n, L = int(sys.argv[1]), int(sys.argv[2])
vals = set()
for line in open(sys.argv[3]):
    if line.startswith('v '):
        vals.update(int(t) for t in line.split()[1:] if int(t) > 0)
w = []
for q in range(1, L + 1):
    for c in range(n):
        if (q - 1) * n + c + 1 in vals: w.append(c)
print(''.join(str(c + 1) if c < 9 else chr(ord('a') + c - 9) for c in w))
