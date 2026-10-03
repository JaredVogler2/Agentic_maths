"""Task C: spiral-shift families through low-Clar fullerenes.
Family F(base spiral p_1..p_12, split s, shift d): member j has pentagons p_1..p_s unchanged and p_{s+1}..p_12 + j*d,
v_j = v_0 + 2*j*d (j*d hexagons inserted in the spiral run between pentagon s and s+1, i.e. a tube-like extension
when the spiral is helical there). A family is kept if members j = 1, 2, 3 all wind up into fullerenes (validated)
with pairwise distinct canonical spirals. Phase 1 (enumerate) writes results/families.json; phase 2 evaluates
members j = 0..J with v_j <= VMAX (resumable, results/families.jsonl)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from spiral_build import from_spiral
from goldberg import canonical_spiral

def bases():
    W = os.path.dirname(HERE)
    out = []
    for c in json.load(open(os.path.join(W, 'results/counterexample_certificates.json'))):
        out.append((c['label'], c['v'], c['spiral']))
    for c in json.load(open(os.path.join(W, 'results/case_labels.json'))):
        if c['v'] >= 80 and c['C'] * 10 == c['v'] - 20 and c['label'] not in [b[0] for b in out]:
            out.append((c['label'], c['v'], c['spiral']))
    return out

def enumerate_families(dmax=12):
    fams = []
    for label, v0, sp in bases():
        for s in range(1, 12):
            for d in range(1, dmax + 1):
                ok = True; cans = []
                for j in (1, 2, 3):
                    spj = sp[:s] + [p + j * d for p in sp[s:]]
                    g = from_spiral(v0 + 2 * j * d, spj)
                    if g is None: ok = False; break
                    cans.append(tuple(canonical_spiral(g)) if v0 + 2 * j * d <= 256 else tuple(spj))
                if ok and len(set(cans)) == 3:
                    fams.append({'base': label, 'v0': v0, 'spiral': sp, 'split': s, 'd': d,
                                 'member_spirals_j1_3': [list(c) for c in cans]})
    return fams

if __name__ == '__main__':
    fpath = os.path.join(HERE, 'results', 'families.json')
    if not os.path.exists(fpath):
        fams = enumerate_families()
        # dedupe families whose members j=1..3 have identical canonical spirals
        seen = {}; uniq = []
        for f in fams:
            key = tuple(map(tuple, f['member_spirals_j1_3']))
            if key in seen: seen[key]['aliases'].append([f['base'], f['split'], f['d']]); continue
            f['aliases'] = []; seen[key] = f; uniq.append(f)
        json.dump(uniq, open(fpath, 'w'), indent=0)
        print('families', len(fams), 'unique', len(uniq), flush=True)
    fams = json.load(open(fpath))
    from eval_core import evaluate, done_names
    out = os.path.join(HERE, 'results', 'families.jsonl')
    VMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    done = done_names(out)
    # breadth-first over j so that every family gets its first members early
    for j in range(0, 20):
        for fi, f in enumerate(fams):
            v = f['v0'] + 2 * j * f['d']
            if v > VMAX: continue
            name = f"fam{fi}_{f['base'].replace(':', '-')}_s{f['split']}_d{f['d']}_j{j}"
            if name in done: continue
            spj = f['spiral'][:f['split']] + [p + j * f['d'] for p in f['spiral'][f['split']:]]
            g = from_spiral(v, spj)
            r = evaluate(g, name, f"spiral-shift family {fi}", {'base': f['base'], 'split': f['split'], 'd': f['d'], 'j': j},
                         out, mip_tl=300, bb_tl=600, aut=(v <= 300), extra={'family_index': fi, 'input_spiral': spj})
            print(name, r['v'], r['C_lower'], r['bound'], r['cert'], r['sec'], flush=True)
