"""Red team 2026-10-03: sets E-G original (VNS-format, coordinates only) vs IOLab JSON distance matrices.
Usage: diff_vns.py <unzipped HHCRSP dir> <iolab instances dir>"""
import glob, json, math, os, sys
O, C = sys.argv[1], sys.argv[2]
mx = 0; n = tot = 0
for f in sorted(glob.glob(os.path.join(O, 'InstanzVNS_*.txt'))):
    L = open(f).read().split('\n')
    def sec(name):
        i = [k for k, l in enumerate(L) if l.strip() == name][0]; return [float(x) for x in L[i + 1].split()]
    cx, cy = sec('cx'), sec('cy')
    D = json.load(open(os.path.join(C, os.path.basename(f)[:-4] + '.json')))['distances']
    for i in range(len(D)):
        for j in range(len(D)):
            tot += 1; mx = max(mx, abs(D[i][j] - math.hypot(cx[i] - cx[j], cy[i] - cy[j])))
    n += 1
print('VNS instances', n, 'entries', tot, 'max |d_json - euclid(coords)| = %.6f' % mx)
