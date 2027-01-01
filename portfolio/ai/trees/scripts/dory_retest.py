"""Independently reproduce all six post-anchor ranks on four Dory 2.0 inputs.

Run with Python 3.11+ and NumPy using
    python -B dory_retest.py CHECKPOINT_DIRECTORY [EVIDENCE_DIRECTORY]

To compare just the archived NumPy and primary rank tables, without weights
    python -B dory_retest.py --check-archive [EVIDENCE_DIRECTORY]

The evidence directory contains dory_retest.json and, in the full study,
dory_ranks.csv. By default it is located beside this file or in ../evidence/dory.
Source checkpoint nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16, revision
ce8aed8438f7c3a6987c39e6fe1f75744dbc2d36.

This script has no model-library or accelerator dependency. It checks the pinned
weights, runs four target loops autoregressively, then one teacher-forced draft
loop. No completions, generated token IDs or model parameters are exported.
"""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS',
             'BLIS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[name]='1'

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryFile
import json
import math
import sys

import numpy as np

# Fixed input fixtures. Only example zero of each synthetic template is used.
# Apply the pinned tokenizer to the complete prompt without extra special tokens.
# No generated tokens are present in this table.
PROMPTS = {
    'sort': [
        10, 25708, 1010, 11, 1010, 10, 3263, 1010, 24346, 2576, 6854, 5213,
        1562, 61166, 1317, 36598, 1046, 49287, 2342, 1278, 2951, 1046, 1032, 1049,
        1052, 1044, 1032, 1051, 1054, 1044, 1032, 1054, 1055, 1044, 1032, 1057,
        1051, 1044, 1032, 1052, 1048, 1044, 1032, 1052, 1055, 1046, 11, 1010,
        10, 1503, 19464, 1010, 12, 13,
    ],
    'total': [
        10, 25708, 1010, 11, 1010, 10, 3263, 1010, 1065, 3110, 11110, 1032,
        1049, 1052, 1044, 1032, 1051, 1054, 1044, 1032, 1054, 1055, 1044, 1032,
        1057, 1051, 1044, 1032, 1052, 1048, 1321, 1032, 1052, 1055, 9639, 2136,
        5946, 34195, 1046, 12085, 1278, 3988, 1321, 1278, 3788, 1046, 11, 1010,
        10, 1503, 19464, 1010, 12, 13,
    ],
    'json': [
        10, 25708, 1010, 11, 1010, 10, 3263, 1010, 11186, 1925, 11748, 3481,
        1454, 1278, 3300, 9399, 1349, 1044, 1398, 1321, 1359, 1394, 3542, 19732,
        1032, 1049, 1052, 1044, 1032, 1051, 1054, 1321, 1032, 1054, 1055, 1046,
        11, 1010, 10, 1503, 19464, 1010, 12, 13,
    ],
    'dispatch': [
        10, 25708, 1010, 11, 1010, 10, 3263, 1010, 18746, 1420, 12276, 1394,
        1420, 12180, 1046, 26551, 1032, 1049, 1052, 8262, 70270, 1044, 1032, 1051,
        1054, 1722, 3964, 1044, 1321, 1032, 1054, 1055, 17135, 6230, 37243, 1046,
        11, 1010, 10, 1503, 19464, 1010, 12, 13,
    ],
}

SHARDS = {
    'model-00001-of-00002.safetensors':
        (5344557240, '70f5fb2adc2f8669d6911e2c8c0cc727cd71d9de1add331210d93b37776a04d5'),
    'model-00002-of-00002.safetensors':
        (2887939272, '8c114c5b2c4ea0a2b40894339b61589da09624ce678a693e006e6163cd5da478'),
}
CONFIGS = {
    'config.json':'7fb26c7c33532b8274c150c00b412e771c2d8cd051cf92dbd269efbda3ee8105',
    'tokenizer.json':'623c34567aebb18582765289fbe23d901c62704d6518d71866e0e58db892b5b7',
    'model.safetensors.index.json':'5af39daa3a27f1f9faa1f59aa29c1780faf7e579b9ccaf734714b713e878c23f',
}

FP=np.float32
MAX_BLOCK=1<<19

def digest(path):
    h = sha256()
    with path.open('rb') as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def unpack(raw, dtype):
    if dtype == 'BF16':
        bits = np.frombuffer(raw, dtype='<u2')
        return np.left_shift(bits, 16, dtype='<u4').view('<f4')
    if dtype == 'F32':
        return np.frombuffer(raw, dtype='<f4')
    raise ValueError(dtype)


class Reader:
    """Validate completeness, parse standard safetensors headers, use bounded reads."""
    def __init__(self, directory):
        self.registry = {}
        self.files = []
        self.bytes = 0
        self.max_chunk = 0
        self.used = set()
        idx = json.loads((directory/'model.safetensors.index.json').read_bytes())
        # Check both finished paths before opening either weight file.
        for name, (size, expected) in SHARDS.items():
            path = directory/name
            if (not path.is_file() or path.stat().st_size != size or
                    (directory/(name + '.part')).exists()):
                raise FileNotFoundError(f"Missing or incomplete local shard: {name}")
        for name, (size, expected) in SHARDS.items():
            path = directory/name
            if digest(path) != expected:
                raise ValueError(f"Digest failure for {name}")
            f = path.open('rb')
            self.files.append(f)
            length = int.from_bytes(f.read(8), 'little')
            assert 1 <= length <= 2_000_000
            table = json.loads(f.read(length))
            intervals = []
            for key, row in table.items():
                if key == '__metadata__':
                    continue
                a, b = row['data_offsets']
                dims, dt = tuple(row['shape']), row['dtype']
                width = {'F32':4, 'BF16':2}[dt]
                assert key not in self.registry and idx['weight_map'][key] == name
                assert a >= 0 and b-a == math.prod(dims)*width
                self.registry[key] = (f, 8+length+a, dt, width, dims)
                intervals.append((a,b))
            offset = 0
            for a,b in sorted(intervals):
                assert a == offset
                offset = b
            assert offset + 8 + length == size
        assert self.registry.keys() == idx['weight_map'].keys()
        assert sum(w*math.prod(s) for f,o,d,w,s in self.registry.values()) == idx['metadata']['total_size']

    def get(self,key,start=0,stop=None):
        file, offset, dtype, width, shape = self.registry[key]
        if stop is None:
            stop = shape[0]
        assert 0 <= start < stop <= shape[0]
        stride = math.prod(shape[1:]) * width
        n = (stop-start)*stride
        if n > 4*MAX_BLOCK:
            raise ValueError(f"Excessive block size on {key}")
        file.seek(offset+start*stride)
        raw = file.read(n)
        assert len(raw) == n
        self.used.add(key)
        self.bytes += n
        self.max_chunk = max(self.max_chunk, n)
        return unpack(raw,dtype).reshape((stop-start,)+shape[1:])

    def linear(self, x, prefix, bias=False):
        key = prefix + '.weight'
        out, inner = self.registry[key][-1]
        assert x.shape[1] == inner and x.dtype == FP
        y = np.empty((len(x), out), dtype=FP)
        # These physical projections have output counts divisible by powers of
        # two, so aligned blocks avoid a separate calculation on a tiny tail.
        block = 1 << (max(1, MAX_BLOCK // inner).bit_length()-1)
        for start in range(0, out, block):
            stop = min(out,start+block)
            w = self.get(key,start,stop)
            y[:,start:stop] = x @ w.T
            del w
        if bias:
            y += self.get(prefix+'.bias')
        return y


def sigmoid(x):
    with np.errstate(over='ignore'):
        return 1 / (1 + np.exp(-x))


def silu(x):
    return x * sigmoid(x)


def rms(x, eps):
    return x / np.sqrt(np.mean(x*x,axis=-1,keepdims=True)+eps)


def unit(x):
    return x / np.sqrt(np.sum(x*x,axis=-1,keepdims=True)+FP(1e-6))


def conv(x, w):
    """Per-component causal cross-correlation. Last column applies to current row."""
    taps = w.reshape(x.shape[1],-1)
    y = np.zeros_like(x)
    for lag in range(min(len(x),taps.shape[1])):
        y[lag:] += x[:len(x)-lag] * taps[:, -(lag+1)]
    return silu(y)


class Cache:
    """Keep task histories in an ephemeral file to bound the resident set.

    Each target step creates a replacement history. During the draft pass
    every sequence starts empty, with no persistent history required.
    """
    def __init__(self,stream):
        self.stream=stream
        self.keys={}

    def get(self,key):
        if key not in self.keys:
            return None
        offset,shape=self.keys[key]
        self.stream.seek(offset)
        x=np.empty(shape,dtype=FP)
        if self.stream.readinto(x)!=x.nbytes:
            raise EOFError("Incomplete temporary history")
        return x

    def put(self,key,x):
        if self.stream is None:
            return
        assert key not in self.keys and x.dtype==FP
        self.keys[key]=(self.stream.tell(),x.shape)
        self.stream.write(np.ascontiguousarray(x))


def delta(q,k,v,beta,decay,state):
    """Direct state updates, value by key. Three writes and one read per token."""
    T,m,H,V=v.shape
    G,K=q.shape[1:]
    group=np.arange(H)//(H//G)
    if state is None:
        state=np.zeros((H,V,K),dtype=FP)
    out=np.empty((T,H,V),dtype=FP)
    for t in range(T):
        state*=decay[t,:,None,None]
        for j in range(m):
            key=k[t,j,group]
            predicted=(state@key[:,:,None])[:,:,0]
            error=(v[t,j]-predicted)*beta[t,j,:,None]
            state += error[:,:,None]*key[:,None,:]
        out[t] = (state@q[t,group,:,None])[:,:,0]/FP(math.sqrt(K))
    return out,state


class Verifier:
    def __init__(self,w,cfg):
        self.w=w
        self.cfg=cfg
        self.eps=FP(cfg['rms_norm_eps'])
        assert cfg['model_type']=='dory2' and cfg['loop_input_mixing']
        assert cfg['hidden_act']=='relu2' and cfg['n_recurrent_loops']==4
        dims=('n_input_layers','n_recurrent_layers','n_output_layers')
        assert [cfg[k] for k in dims]==[14,24,14]

    def condition(self, step, loops):
        half = self.cfg['loop_conditioning_hidden_size']//2
        frequency = np.exp(-FP(math.log(100.0))*np.arange(half,dtype=FP)/half)
        values = []
        for ratio in ((step+1)/loops, loops/4):
            angle = FP(ratio)*frequency*100
            values += [np.cos(angle),np.sin(angle)]
        raw = np.concatenate(values)[None,:]
        stem = 'model.loop_conditioner.mlp.'
        return self.w.linear(silu(self.w.linear(raw,stem+'0',True)),stem+'2',True)

    def attention(self,x,p):
        # No rotary encoding. Every loop uses its own prefix.
        q,k,v=[self.w.linear(x,p+s+'_proj').reshape(len(x),-1,128) for s in 'qkv']
        out=np.empty_like(q)
        for b,sl in enumerate(self.spans):
            key=(self.step,p,b)
            prev=self.prev.get(key)
            kv=np.stack((k[sl],v[sl]))
            if prev is not None:
                kv=np.concatenate((prev,kv),axis=1)
            self.next.put(key,kv)
            kh,vh=(np.repeat(z.transpose(1,0,2),3,axis=0) for z in kv)
            scores=q[sl].transpose(1,0,2)@kh.transpose(0,2,1)/FP(math.sqrt(128))
            t,n=scores.shape[-2:]
            scores[:,np.triu(np.ones((t,n),bool),n-t+1)]=-np.inf
            weights=np.exp(scores-scores.max(axis=-1,keepdims=True))
            weights/=weights.sum(axis=-1,keepdims=True)
            out[sl]=(weights@vh).transpose(1,0,2)
        return self.w.linear(out.reshape(len(x),-1),p+'o_proj')

    def gdp(self,x,p):
        # Dory 2.0 4B physical dimensions from the pinned configuration.
        proj=lambda role:self.w.linear(x,p+role+'_proj')
        mixed=np.concatenate([proj(r) for r in 'vkq'],axis=1)
        taps=self.w.get(p+'conv1d.weight')
        a=proj('a')+self.w.get(p+'dt_bias')
        decay=np.exp(-np.exp(self.w.get(p+'A_log'))*np.logaddexp(FP(0),a))
        beta=sigmoid(proj('b')).reshape(len(x),3,96)
        out=np.empty((len(x),96,32),dtype=FP)
        for b,sl in enumerate(self.spans):
            key=(self.step,p,b)
            history=self.prev.get((key,'conv'))
            z=mixed[sl]
            n=len(z)
            if history is not None:
                z=np.concatenate((history,z))
            self.next.put((key,'conv'),z[-3:])
            u=conv(z,taps)[-n:]
            values,keys,queries=np.split(u,[9216,10752],axis=1)
            v=values.reshape(n,3,96,32)
            k=unit(keys.reshape(n,3,8,64))
            q=unit(queries.reshape(n,8,64))
            out[sl],state=delta(q,k,v,beta[sl],decay[sl],self.prev.get((key,'gdp')))
            self.next.put((key,'gdp'),state)
        y=out.reshape(len(x),-1)*silu(proj('z'))
        y=rms(y.reshape(len(x),8,-1),self.eps).reshape(len(x),-1)
        return self.w.linear(y*self.w.get(p+'norm.weight'),p+'out_proj')

    def layer(self, x, i, c):
        p = f'model.layers.{i}.'
        z = rms(x,self.eps)*self.w.get(p+'norm.weight')
        gate = 1
        if c is not None:
            u = p+'loop_conditioning.'
            coeff = lambda name: self.w.linear(c,u+name,True)
            z = z*(1+coeff('gamma_head'))+coeff('beta_head')
            gate = 1+coeff('gate_head')
            h = self.w.linear(z,u+'down_proj')
            z += self.w.linear(h*coeff('adapter_gate'),u+'up_proj')
        mode = self.cfg['layer_types'][i]
        v = p+'mixer.'
        if mode == 'full_attention':
            y = self.attention(z,v)
        elif mode == 'linear_attention':
            y = self.gdp(z,v)
        else:
            assert mode=='mlp'
            h = self.w.linear(z,v+'up_proj')
            y = self.w.linear(np.maximum(0,h)**2,v+'down_proj')
        out = x + gate*y
        return out

    def forward(self,batch,loops,prev,nxt,keep):
        ends=np.cumsum(list(map(len,batch)))
        self.spans=[slice(i,j) for i,j in zip([0]+list(ends[:-1]),ends)]
        self.prev,self.next=prev,nxt
        self.step=-1
        ids=[j for row in batch for j in row]
        e = 'model.embed_tokens.weight'
        hidden = np.concatenate([self.w.get(e,j,j+1) for j in ids],axis=0)
        for layer in range(14):
            hidden = self.layer(hidden,layer,None)
        base = state = hidden
        u = 'model.loop_seam.'
        for step in range(loops):
            self.step=step
            c = self.condition(step,loops)
            enter = lambda name:self.w.linear(c,u+name,True)
            loop_in = state + base
            h = loop_in
            if step:
                h = rms(loop_in,self.eps)*self.w.get(u+'entry_norm.weight')
                h = h*(1+enter('entry_gamma'))+enter('entry_beta')
                h += base*enter('input_mix')
            for i in range(14,38):
                h = self.layer(h,i,c)
            prefix = 'model.state_update.'
            alpha = np.logaddexp(FP(0),self.w.get(prefix+'base_alpha_raw'))
            beta = sigmoid(self.w.linear(loop_in,prefix+'proj',True))*alpha
            proposal = state + beta*(h-state)
            state = state + (enter('exit_gate')+int(step==0))*(proposal-state)
        self.step=-2
        for i in range(38,52):
            state = self.layer(state,i,c)
        state=np.concatenate([state[j-keep:j] for j in ends])
        norm = rms(state,self.eps)*self.w.get('model.norm_f.weight')
        out = self.w.linear(norm,'lm_head')
        assert out.dtype==FP and np.isfinite(out).all()
        return out.reshape(len(batch),keep,-1)


def rank(logits,token):
    level=logits[token]
    return 1+int(np.count_nonzero(logits>level))+int(np.count_nonzero(logits[:token]==level))


def measure(directory):
    for name,value in CONFIGS.items():
        if digest(directory/name)!=value:
            raise ValueError("Unexpected configuration or tokenizer digest")
    reader=Reader(directory)
    model=Verifier(reader,json.loads((directory/'config.json').read_bytes()))
    print("PASS local checkpoint validation",file=sys.stderr,flush=True)
    inputs=list(PROMPTS.values())
    assert list(map(len,inputs))==[54,54,44,44]
    # Generate the anchor and six additional targets. Only the four-loop
    # trajectory determines the next input. One file holds the old history
    # and the next holds its replacement, with neither kept after the run.
    prev=Cache(None)
    batch=inputs
    targets=[]
    gaps=[]
    for step in range(7):
        nxt=Cache(TemporaryFile() if step<6 else None)
        scores=model.forward(batch,4,prev,nxt,1)[:,0,:]
        ids=scores.argmax(axis=1)
        best=np.partition(scores,-2,axis=1)[:,-2:]
        gaps.append(best[:,1]-best[:,0])
        targets.append(ids)
        if prev.stream is not None:
            prev.stream.close()
        prev=nxt
        batch=[[int(i)] for i in ids]
        print("Four-loop step",step,"complete",file=sys.stderr,flush=True)
    # Re-evaluate the complete prompt and first six target choices from
    # scratch at K=1. Its last seven rows predict the same seven positions.
    targets=np.stack(targets,axis=1)
    gaps=np.stack(gaps,axis=1)
    forced=[start+chosen[:-1].tolist() for start,chosen in zip(inputs,targets)]
    draft=model.forward(forced,1,Cache(None),Cache(None),7)
    assert reader.registry.keys()==reader.used
    for f in reader.files:
        f.close()
    result={}
    for j,(name,start) in enumerate(PROMPTS.items()):
        chosen=targets[j]
        ranks=[rank(x,t) for x,t in zip(draft[j],chosen)]
        distance=abs(draft[j]-draft[j,np.arange(7),chosen][:,None])
        distance[np.arange(7),chosen]=np.inf
        eos=next((i for i,v in enumerate(chosen) if v in (2,11)),7)
        result[name]=dict(context_length=len(start),end_position=eos,
                          anchor_rank=ranks[0],ranks=ranks[1:],
                          min_target_gap=float(gaps[j].min()),
                          min_post_anchor_rank_gap=float(distance[1:].min()),
                          anchor_target_gap=float(gaps[j,0]),
                          anchor_rank_gap=float(distance[0].min()))
    return result


def evidence_root():
    here=Path(__file__).resolve().parent
    return here if (here/'dory_retest.json').is_file() else here.parent/'evidence'/'dory'


def archived(root):
    data=json.loads((root/'dory_retest.json').read_bytes())
    assert data.keys()==PROMPTS.keys()
    for task,row in data.items():
        assert row['context_length']==len(PROMPTS[task]) and row['end_position'] in range(8)
        assert len(row['ranks'])==6
        for value in [row['anchor_rank']]+row['ranks']:
            assert type(value) is int and 1<=value<=131072
    return data


def compare_primary(result,path):
    import csv
    with path.open(encoding='ascii',newline='') as f:
        rows=[r for r in csv.DictReader(f) if int(r['example'])==0]
    if len(rows)!=4 or {r['task'] for r in rows}!=set(result):
        raise ValueError("Expected one example-zero row for each of four tasks")
    for row in rows:
        actual=result[row['task']]
        for name in ('context_length','end_position'):
            if int(row[name])!=actual[name]:
                raise ValueError(f"{row['task']} differs in {name}")
        if [int(row['rank_'+str(i)]) for i in range(1,7)]!=actual['ranks']:
            raise ValueError(f"{row['task']} post-anchor ranks differ")
    print('PASS comparison with four primary example-zero rows, all 24 post-anchor ranks')


def verify(result,root=None):
    root=root or evidence_root()
    expected=archived(root)
    assert result.keys()==expected.keys()
    for task,actual in result.items():
        for key in ('context_length','end_position','anchor_rank','ranks'):
            if actual[key]!=expected[task][key]:
                raise ValueError(f'{task} differs in {key}. Check numerical settings.')
    primary=root/'dory_ranks.csv'
    if primary.exists():
        compare_primary(result,primary)
    print('PASS NumPy inference compared to saved four anchors and 24 post-anchor ranks')


if __name__=='__main__':
    if not __debug__ or sys.byteorder!='little' or len(sys.argv) not in (2,3):
        raise SystemExit("Run python -B dory_retest.py CHECKPOINT_DIRECTORY [EVIDENCE_DIRECTORY]")
    root=Path(sys.argv[2]) if len(sys.argv)==3 else evidence_root()
    reference=archived(root)
    if sys.argv[1]=='--check-archive':
        compare_primary(reference,root/'dory_ranks.csv')
        raise SystemExit(0)
    values=measure(Path(sys.argv[1]))
    print(json.dumps(values,indent=2))
    verify(values,root)
