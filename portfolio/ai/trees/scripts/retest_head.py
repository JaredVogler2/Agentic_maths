"""Independent last-query-only check of Qwen MTP ranks, no study imports."""
import csv,json,random,sys,hashlib
from pathlib import Path
import torch
import torch.nn.functional as nn
from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5TextConfig,Qwen3_5TextModel
from safetensors import safe_open
from tokenizers import Tokenizer
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.manual_seed(2)
torch.use_deterministic_algorithms(True)
if not __debug__ or not (len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--2b")):
    raise SystemExit("Run python -B scripts/retest_head.py PATH_TO_QWEN_FILES [--2b]")
BIG=len(sys.argv)==3
EVIDENCE=Path(__file__).resolve().parents[1]/'evidence'
if BIG:
    EVIDENCE=EVIDENCE/'larger'
CKPT=Path(sys.argv[1])
SHA='aa33250c4fc64891ddfaba3a314fd9542ea371843c387178b425fbcc5ed680b1' if BIG else '04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696'
def emit(*xs):print(*xs,flush=True)


def prompt(key,i):
    a,b,c,d,e,f=random.Random(1531+i).sample(range(10,100),6)
    msg={
        'sort':f'Sort these job times from shortest to longest. Give only the list. {a}, {b}, {c}, {d}, {e}, {f}.',
        'total':f'A line completed {a}, {b}, {c}, {d}, {e} and {f} units over six shifts. Show the addition and the total.',
        'json':f'Output one JSON object with the three fields A, B and C for order sizes {a}, {b} and {c}.',
        'dispatch':f'Write an alert for an operator. Today {a} parts shipped, {b} were due, and {c} orders await inspection.'}[key]
    return '<|im_start|>user\n'+msg+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def load():
    cfg=Qwen3_5TextConfig(**json.loads((CKPT/'config.json').read_text())['text_config'])
    cfg._attn_implementation='eager'
    model=Qwen3_5TextModel(cfg).eval().float()
    weight_file=CKPT/'model.safetensors-00001-of-00001.safetensors'
    with weight_file.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
    with safe_open(weight_file,framework='pt',device='cpu') as w:
        model.load_state_dict({k:w.get_tensor('model.language_model.'+k) for k in model.state_dict()},strict=True)
        mtp={k[4:-7]:w.get_tensor(k).float() for k in w.keys() if k.startswith('mtp.')}
    assert len(mtp)==15
    return model,mtp,Tokenizer.from_file(str(CKPT/'tokenizer.json'))

def last_query(hidden,ids,W,E):
    # Recompute the last query against all keys from scratch. No MTP KV cache,
    # decoder-layer class, attention masks or rotary utilities from the study.
    b,t,h=hidden.shape
    assert h==(2048 if BIG else 1024) and ids.shape==(b,t)
    def rms(x,k):
        return nn.rms_norm(x,(x.shape[-1],),1+W[k],eps=1.e-6)
    def rot(x):
        # x is (#examples, #steps, #heads, 256)
        steps=x.shape[1]
        a=torch.arange(t-steps,t).float().view(1,steps,1,1)
        freq=torch.pow(10000000.,-torch.arange(32).float()/32.)
        ang=a*freq
        c,s=ang.cos(),ang.sin()
        p,q=x[...,:32],x[...,32:64]
        return torch.cat([p*c-q*s,q*c+p*s,x[...,64:]],-1)
    v=rms(E[ids],'pre_fc_norm_embedding')
    x=nn.linear(torch.cat([v,rms(hidden,'pre_fc_norm_hidden')],-1),W['fc'])
    y=rms(x,'layers.0.input_layernorm')
    k=rot(rms(nn.linear(y,W['layers.0.self_attn.k_proj']).view(b,t,2,256),'layers.0.self_attn.k_norm'))
    val=nn.linear(y,W['layers.0.self_attn.v_proj']).view(b,t,2,256)
    qg=nn.linear(y[:,-1:],W['layers.0.self_attn.q_proj']).view(b,1,8,512)
    q=rot(rms(qg[...,:256],'layers.0.self_attn.q_norm')).view(b,2,4,256)
    prob=(torch.einsum('bhrf,bthf->bhrt',q,k)/16.).softmax(-1)
    ctx=torch.einsum('bhrt,bthf->bhrf',prob,val).view(b,8,256)
    act=ctx*torch.sigmoid(qg[:,0,:,256:])
    post=x[:,-1]+nn.linear(act.flatten(1),W['layers.0.self_attn.o_proj'])
    y=rms(post,'layers.0.post_attention_layernorm')
    mid=nn.silu(nn.linear(y,W['layers.0.mlp.gate_proj']))*nn.linear(y,W['layers.0.mlp.up_proj'])
    return rms(post+nn.linear(mid,W['layers.0.mlp.down_proj']),'norm')

@torch.inference_mode()
def main():
    rows={(v['task'],int(v['example'])):v for v in csv.DictReader((EVIDENCE/'qwen_ranks.csv').open())}
    target,W,tok=load()
    E=target.embed_tokens.weight
    emit('checkpoint and 15 MTP tensors loaded')
    matched=total=classified=alt_dif=alt_label=0
    for task in ('sort','total','json','dispatch'):
        indx=[7,63,64,111]
        ids=torch.tensor([tok.encode(prompt(task,i)).ids for i in indx])
        assert all(int(rows[task,i]['context_length'])==ids.shape[1] for i in indx)
        expect=torch.tensor([[int(rows[task,i]['rank_'+str(d+1)]) for d in range(6)] for i in indx])
        base=target(ids,use_cache=True)
        ctx=base.last_hidden_state
        alt=ctx
        anchor=nn.linear(ctx[:,-1],E).argmax(1,keepdim=True)
        hist=torch.cat([ids[:,1:],anchor],1)
        ok=[]
        stops=[anchor]
        for d in range(6):
            # Predict using only previous true tokens and draft hidden state.
            draft=last_query(ctx,hist,W,E)
            misplaced=last_query(alt,hist,W,E) if d else draft
            # Then compute the next target token. Counterfactual alternative
            # incorrectly uses FRESH target states after each step as input.
            base=target(anchor,past_key_values=base.past_key_values,use_cache=True)
            anchor=nn.linear(base.last_hidden_state[:,0],E).argmax(1,keepdim=True)
            stops.append(anchor)
            def rank(h):
                logits=nn.linear(h,E)
                return 1+((torch.argsort(logits,dim=-1,descending=True,stable=True)==anchor).int().argmax(1))
            first,other=rank(draft),rank(misplaced)
            total+=len(first)
            matched+=int((first==expect[:,d]).sum())
            classified+=int((first.clamp(max=3)==expect[:,d].clamp(max=3)).sum())
            alt_dif+=int((other!=expect[:,d]).sum())
            alt_label+=int((other.clamp(max=3)!=expect[:,d].clamp(max=3)).sum())
            ok.append(int((first==expect[:,d]).sum()))
            hist=torch.cat([hist,anchor],1)
            ctx=torch.cat([ctx,draft[:,None,:]],1)
            alt=torch.cat([alt,base.last_hidden_state],1)
        for i,seq in zip(indx,torch.cat(stops,1).tolist()):
            end=next((t for t,v in enumerate(seq) if v in {248044,248046}),7)
            assert end==int(rows[task,i]['end_position'])
        emit(task,'exact ranks by depth out of 4',ok)
    emit('matches',matched,'top-two-or-tail',classified,'out of',total)
    emit('negative control differs',alt_dif,'top-two-or-tail differs',alt_label)
    assert classified==matched==total==96 and alt_dif>0 and alt_label>0


if __name__=='__main__':
    main()
