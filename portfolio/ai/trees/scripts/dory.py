"""Optional, local Dory 2.0 cross-family experiment. Pure PyTorch float32.

The two loop settings share the input block. Independent per-loop state and
attention history are used for each executed layer. This implementation is
intended for testing decision rules using target-path ranks on short prompts.
See DORY.md for the parameterization, checks and deviations from serving.
"""
import csv
import io
import json
import math
from pathlib import Path
import random
import sys

import torch
import torch.nn.functional as F
from safetensors import safe_open
from tokenizers import Tokenizer

from fetch_dory import DIGESTS, validate

TASKS=('sort','total','json','dispatch')
BATCH=32
REPEAT=128
DEPTH=6


def rms(x):
    return x*torch.rsqrt(x.square().mean(-1,keepdim=True)+1.e-5)


def unit(x):
    return x*torch.rsqrt(x.square().sum(-1,keepdim=True)+1.e-6)


def waves(t):
    omega=torch.exp((-math.log(100.)/128)*torch.arange(128,dtype=torch.float32))
    phi=t*omega*100
    return torch.cat((phi.cos(),phi.sin()))


def product(v,k,q,a,b,state):
    # For each of 8 groups the 12 value heads share the 64-vector key.
    # S uses 384 consecutive rows, 32 per value head. Store [value,key].
    n,t=v.shape[:2]
    if state is None:
        state=q.new_zeros(n*8,384,64)
    decay=a.reshape(n,t,8,12,1,1)
    strength=b.reshape(n,t,3,8,12,1)
    values=v.reshape(n,t,3,8,12,32)
    keys=unit(k.reshape(n,t,3,8,64))
    read=unit(q.reshape(n,t,8,64))*(1/8)
    ans=[]
    for j in range(t):
        state.view(n,8,12,32,64).mul_(decay[:,j])
        for h in range(3):
            key=keys[:,j,h].contiguous().view(n*8,64,1)
            old=state.bmm(key).view(n,8,12,32)
            inc=(values[:,j,h]-old)*strength[:,j,h]
            state.baddbmm_(inc.reshape(n*8,384,1),key.transpose(1,2))
        ans.append(state.bmm(read[:,j].contiguous().view(n*8,64,1)).view(n,3072))
    return torch.stack(ans,dim=1),state


class Decoder:
    def __init__(self,folder):
        path=Path(folder)
        for key in DIGESTS:
            validate(path/key)
        self.cfg=json.loads((path/'config.json').read_text())
        assert self.cfg['n_recurrent_loops']==4
        self.tokens=Tokenizer.from_file(str(path/'tokenizer.json'))
        assert self.tokens.token_to_id('<|im_end|>')==11
        self.w={}
        for name in DIGESTS:
            if name.endswith('.safetensors'):
                with safe_open(path/name,framework='pt',device='cpu') as reader:
                    for k in reader.keys():
                        assert k not in self.w
                        self.w[k]=reader.get_tensor(k)
        assert set(self.w)==set(json.loads((path/'model.safetensors.index.json').read_text())['weight_map'])
        assert sum(u.numel() for u in self.w.values())==4116202816
        self.fixed={}
        for budget in [1,4]:
            for j in range(1,budget+1):
                z=torch.cat([waves(j/budget),waves(budget/4)])
                y=F.silu(self.bias(z,'model.loop_conditioner.mlp.0'))
                self.fixed[budget,j]=self.bias(y,'model.loop_conditioner.mlp.2')

    def mul(self,x,stem):
        return F.linear(x,self.w[stem+'.weight'].float())

    def bias(self,x,stem):
        return self.mul(x,stem)+self.w[stem+'.bias'].float()

    def attn(self,x,p,cache,key):
        n,t=x.shape[:2]
        def heads(tag,m):
            return self.mul(x,p+tag+'_proj').reshape(n,t,m,128).transpose(1,2)
        q,k,v=heads('q',24),heads('k',8),heads('v',8)
        if key in cache:
            assert t==1
            k0,v0=cache[key]
            k,v=torch.cat([k0,k],dim=2),torch.cat([v0,v],dim=2)
        cache[key]=k,v
        k=k.repeat_interleave(3,dim=1)
        v=v.repeat_interleave(3,dim=1)
        a=(q@k.transpose(-1,-2))/math.sqrt(128)
        if t>1:
            mask=torch.ones(t,t,dtype=torch.bool).triu(1)
            a.masked_fill_(mask,-torch.inf)
        y=torch.softmax(a,dim=-1)@v
        return self.mul(y.transpose(1,2).reshape(n,t,3072),p+'o_proj')

    def gdp(self,x,p,cache,key):
        n,t=x.shape[:2]
        w=self.w
        def pre(tag):
            return self.mul(x,p+tag+'_proj')
        history,S=cache.get(key,(None,None))
        feat=torch.cat([pre(tag) for tag in ('v','k','q')],dim=-1)
        if history is None:
            history=feat.new_zeros(n,3,feat.shape[-1])
        full=torch.cat((history,feat),dim=1)
        taps=w[p+'conv1d.weight'].float().view(-1,4)
        z=full[:,:t]*taps[:,0]
        for offset in (1,2,3):
            z.addcmul_(full[:,offset:offset+t],taps[:,offset])
        v,k,q=F.silu(z).split((9216,1536,512),dim=-1)
        decay=(-w[p+'A_log'].float().exp()*F.softplus(pre('a')+w[p+'dt_bias'].float())).exp()
        y,S=product(v,k,q,decay,pre('b').sigmoid(),S)
        cache[key]=full[:,-3:].clone(),S
        y=rms((y*F.silu(pre('z'))).view(n,t,8,384)).view(n,t,3072)
        return self.mul(y*w[p+'norm.weight'].float(),p+'out_proj')

    def layer(self,x,i,cond,cache,stage):
        start='model.layers.'+str(i)+'.'
        p=start+'mixer.'
        key=stage,i
        mode=self.cfg['layer_types'][i]
        y=rms(x)*self.w[start+'norm.weight'].float()
        if cond is not None:
            c=start+'loop_conditioning.'
            y=(1+self.bias(cond,c+'gamma_head'))*y+self.bias(cond,c+'beta_head')
            low=self.mul(y,c+'down_proj')*self.bias(cond,c+'adapter_gate')
            y=y+self.mul(low,c+'up_proj')
        if mode=='mlp':
            y=self.mul(self.mul(y,p+'up_proj').relu_().square_(),p+'down_proj')
        elif mode=='full_attention':
            y=self.attn(y,p,cache,key)
        else:
            assert mode=='linear_attention'
            y=self.gdp(y,p,cache,key)
        if cond is not None:
            y=y*(1+self.bias(cond,c+'gate_head'))
        return x+y

    def loop(self,h,x,c,j,cache):
        p='model.loop_seam.'
        z=h+x
        u=z
        if j>1:
            u=rms(z)*self.w[p+'entry_norm.weight'].float()
            u=u*(1+self.bias(c,p+'entry_gamma'))+self.bias(c,p+'entry_beta')
            u=u+self.bias(c,p+'input_mix')*x
        for i in range(14,38):
            u=self.layer(u,i,c,cache,j)
        mix=F.softplus(self.w['model.state_update.base_alpha_raw'].float())
        beta=mix*self.bias(z,'model.state_update.proj').sigmoid()
        updated=h+beta*(u-h)
        gate=self.bias(c,p+'exit_gate')+float(j==1)
        return h+gate*(updated-h)

    def project(self,x):
        # Chunking keeps the temporary FP32 readout smaller than 210 MB.
        return torch.cat([F.linear(x,v.float()) for v in self.w['lm_head.weight'].split(16384)],-1)

    @torch.inference_mode()
    def forward(self,ids,cache):
        n=ids.size(0)
        x=self.w['model.embed_tokens.weight'][ids].float()
        for i in range(14):
            x=self.layer(x,i,None,cache,'input')
        def paired(j):
            return torch.stack([self.fixed[1,1],self.fixed[4,j]]).repeat_interleave(n,dim=0)[:,None,:]
        twice=x.repeat(2,1,1)
        first=self.loop(twice,twice,paired(1),1,cache)
        draft,h=first.chunk(2,dim=0)
        for j in range(2,5):
            h=self.loop(h,x,self.fixed[4,j],j,cache)
        y=torch.cat((draft,h),dim=0)
        c=paired(4)
        for i in range(38,52):
            y=self.layer(y,i,c,cache,'output')
        scores=self.project(rms(y[:,-1])*self.w['model.norm_f.weight'].float())
        assert scores.isfinite().all()
        return scores.chunk(2,dim=0)


def measure(dec,ids,cached=True):
    cache={}
    seq=[]
    ranks=[]
    full=ids
    for j in range(DEPTH+1):
        draft,ref=dec.forward(ids if cached else full,cache if cached else {})
        ids=ref.argmax(dim=-1,keepdim=True)
        seq.append(ids)
        if j:
            val=draft.gather(1,ids)
            idx=torch.arange(draft.shape[-1])
            rank=1+(draft>val).sum(-1)+((draft==val)&(idx<ids)).sum(-1)
            ranks.append(rank)
        if not cached:
            full=torch.cat((full,ids),dim=1)
    return torch.cat(seq,1),torch.stack(ranks,1)


def configure():
    torch.set_num_threads(3)
    torch.set_num_interop_threads(1)
    torch.manual_seed(1)
    torch.use_deterministic_algorithms(True)
    torch.utils.deterministic.fill_uninitialized_memory=False


def prompt(group,example):
    # Six positive, two-digit integers. No text or chat history from users.
    r = random.Random(1531 + example)
    a,b,c,d,e,f = r.sample(range(10,100),6)
    if group == "sort":
        text = f"Sort these job times from shortest to longest. Give only the list. {a}, {b}, {c}, {d}, {e}, {f}."
    elif group == "total":
        text = f"A line completed {a}, {b}, {c}, {d}, {e} and {f} units over six shifts. Show the addition and the total."
    elif group == "json":
        text = f"Output one JSON object with the three fields A, B and C for order sizes {a}, {b} and {c}."
    elif group == "dispatch":
        text = f"Write an alert for an operator. Today {a} parts shipped, {b} were due, and {c} orders await inspection."
    else:
        raise ValueError(group)
    return "<|im_start|>system\n<|im_end|>\n<|im_start|>user\n"+text+"<|im_end|>\n<|im_start|>assistant\n<think></think>"


def batches(dec):
    for group in TASKS:
        all_ids=[dec.tokens.encode(prompt(group,i),add_special_tokens=False).ids
                 for i in range(REPEAT)]
        X=torch.tensor(all_ids)
        assert X.shape==(128,54 if group in TASKS[:2] else 44)
        for first in range(0,REPEAT,BATCH):
            inputs=X[first:first+BATCH]
            seq,ranks=measure(dec,inputs)
            for i,(tokens,values) in enumerate(zip(seq.tolist(),ranks.tolist(),strict=True)):
                end=next((j for j,k in enumerate(tokens) if k in (2,11)),DEPTH+1)
                yield [group,first+i,X.size(1),end]+values
            print(group,first+len(inputs),flush=True)


def collect(dec):
    buf=io.StringIO()
    out=csv.writer(buf,lineterminator='\n').writerow
    out(['task','example','context_length','end_position']+[f'rank_{i+1}' for i in range(DEPTH)])
    for record in batches(dec):
        out(record)
    return buf.getvalue()


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run python -B scripts/dory.py PATH_TO_CHECKPOINT')
    configure()
    decoder=Decoder(sys.argv[1])
    table=collect(decoder)
    p=Path(__file__).resolve().parents[1]/'evidence/dory/dory_ranks.csv'
    if p.read_text()!=table:
        raise ValueError('Rank regeneration differs. Check versions, threads and CPU.')
    print('PASS Dory full rank comparison')
