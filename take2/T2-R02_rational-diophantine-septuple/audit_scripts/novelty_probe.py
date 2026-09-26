import sys, tempfile, json, os, glob
sys.path.insert(0, '/home/user/Agentic_maths')
from src.p02 import corpus as C, known as K
fam = K.family_sextuples(ks=(3,))
known = {C.key_of(s.elements) for s in K.known_sextuples()}
new = [s for s in fam if C.key_of(s) not in known]
root = tempfile.mkdtemp(dir=os.path.dirname(__file__))
c = C.Corpus(root); c.add_sextuple(new[0]); c.flush()
recs=[json.loads(l) for f in glob.glob(root+'/**/*.jsonl', recursive=True) for l in open(f) if 'sextuple' in f]
r=recs[0]
print('key', C.key_of(new[0])); print({k:r.get(k) for k in ('novel','known_as','public_as')})
