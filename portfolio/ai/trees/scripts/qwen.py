"""Optional CPU measurement using pinned Qwen3.5 text and MTP weights.

No remote code. The base model and a full-attention block use public
Transformers modules. The draft recursion is specified in paper.md.
This is a controlled predictor experiment, not a vLLM benchmark.
"""
import csv
import hashlib
import io
import json
import sys
from copy import deepcopy
from pathlib import Path

import torch
import torch.nn.functional as fn
from safetensors import safe_open
from tokenizers import Tokenizer
from transformers import DynamicCache
from transformers.models.qwen3_5.modeling_qwen3_5 import (
    Qwen3_5TextConfig, Qwen3_5TextModel, Qwen3_5DecoderLayer, Qwen3_5RMSNorm
)

REV = "2fc06364715b967f1860aea9cf38778875588b17"
FILES = {
    "config.json": "b90b86f35c8e6925ef74ee04d0e758f0a845c83a42089ad82bbaa948de9b4204",
    "tokenizer.json": "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42",
    "model.safetensors-00001-of-00001.safetensors":
        "04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696",
}
D = 6
BATCH = 16
COUNT = 128
ROOT = Path(__file__).resolve().parents[1]


def prompt(group, example):
    # Six positive, two-digit integers. No text or chat history from users.
    import random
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
    return "<|im_start|>user\n" + text + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


class Head(torch.nn.Module):
    def __init__(self, config):
        super().__init__()
        cfg = deepcopy(config)
        cfg.num_hidden_layers = 1
        cfg.layer_types = ["full_attention"]
        self.cfg = cfg
        self.layers = torch.nn.ModuleList([Qwen3_5DecoderLayer(cfg, 0)])
        width = cfg.hidden_size
        self.fc = torch.nn.Linear(2*width, width, bias=False)
        self.norm = Qwen3_5RMSNorm(width, eps=cfg.rms_norm_eps)
        self.pre_fc_norm_embedding = Qwen3_5RMSNorm(width, eps=cfg.rms_norm_eps)
        self.pre_fc_norm_hidden = Qwen3_5RMSNorm(width, eps=cfg.rms_norm_eps)

    def forward(self, model, previous, ids, cache):
        v = self.pre_fc_norm_embedding(model.embed_tokens(ids))
        h = self.pre_fc_norm_hidden(previous)
        x = self.fc(torch.cat((v,h),dim=-1))
        n,t,_ = x.shape
        offset = cache.get_seq_length() if cache is not None else 0
        pos = torch.arange(offset,offset+t).view(1,t).expand(n,t)
        rope = model.rotary_emb(x,pos[None,:,:].expand(3,n,t))
        causal = torch.full((t,offset+t), torch.finfo(x.dtype).min)
        mask = torch.triu(causal, diagonal=offset+1)[None,None,:,:]
        out = self.layers[0](x, position_embeddings=rope, attention_mask=mask,
                             position_ids=pos, past_key_values=cache)
        return self.norm(out)


def load(path, files=FILES):
    path = Path(path)
    for name, expected in files.items():
        with (path / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("Digest mismatch: " + name)
    args = json.loads((path / "config.json").read_text())["text_config"]
    assert args["tie_word_embeddings"] and args["mtp_num_hidden_layers"] == 1
    cfg = Qwen3_5TextConfig(**args)
    cfg._attn_implementation = "eager"
    model = Qwen3_5TextModel(cfg).float().eval()
    head = Head(cfg).float().eval()
    with safe_open(path / list(files)[2], framework="pt", device="cpu") as sf:
        for target, prefix in ((model,"model.language_model."),(head,"mtp.")):
            state = {k[len(prefix):]:sf.get_tensor(k) for k in sf.keys() if k.startswith(prefix)}
            target.load_state_dict(state, strict=True)
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    return tokenizer, model, head


def logits(model, x):
    return fn.linear(x[:,-1],model.embed_tokens.weight)


@torch.inference_mode()
def measure(model, head, ids, use_cache=True):
    """The MTP state recurs without access to target states after the anchor."""
    full = ids
    result = model(ids, use_cache=use_cache)
    target = result.last_hidden_state
    y = logits(model,target).argmax(-1,keepdim=True)
    target_cache = result.past_key_values
    draft_cache = DynamicCache(config=head.cfg) if use_cache else None
    draft_input = torch.cat([ids[:,1:],y],dim=1)
    previous = target
    outputs, ranks = [y], []
    for _ in range(D):
        pred = head(model, previous, draft_input, draft_cache)
        scores = logits(model,pred)
        full = torch.cat([full,y],dim=1)
        ref = model(y if use_cache else full, past_key_values=target_cache,
                    use_cache=use_cache)
        target_cache = ref.past_key_values
        y = logits(model,ref.last_hidden_state).argmax(-1,keepdim=True)
        value = scores.gather(1,y)
        rank = 1 + (scores>value).sum(1)
        rank += ((scores==value) & (torch.arange(scores.size(1))<y)).sum(1)
        ranks.append(rank)
        outputs.append(y)
        if use_cache:
            previous, draft_input = pred[:,-1:], y
        else:
            previous = torch.cat([previous,pred[:,-1:]],dim=1)
            draft_input = torch.cat([draft_input,y],dim=1)
    return torch.cat(outputs,dim=1),torch.stack(ranks,dim=1)


def configure():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(1)
    torch.use_deterministic_algorithms(True)


def collect(path, files=FILES):
    configure()
    tokenizer, model, head = load(path, files)
    stop_tokens={model.config.eos_token_id, tokenizer.token_to_id('<|im_end|>')}
    assert stop_tokens=={248044,248046}
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n").writerow
    out(["task","example","context_length","end_position"] +
        [f"rank_{t+1}" for t in range(D)])
    for group in ("sort","total","json","dispatch"):
        ids = torch.tensor([tokenizer.encode(prompt(group,i)).ids for i in range(COUNT)])
        for k in range(0,COUNT,BATCH):
            part = ids[k:k+BATCH]
            seq,z = measure(model,head,part)
            if k == 0:
                a,b = measure(model,head,part[:1],use_cache=False)
                assert torch.equal(seq[:1],a) and torch.equal(z[:1],b)
                print("independent full retest",group,torch.equal(seq[:1],a),torch.equal(z[:1],b))
            for i,(tokens,ranks) in enumerate(zip(seq.tolist(),z.tolist())):
                end = next((j for j,v in enumerate(tokens) if v in stop_tokens), D+1)
                out([group,k+i,ids.size(1),end]+ranks)
            print(group,k+len(part),flush=True)
    return buf.getvalue()


if __name__ == "__main__":
    if not __debug__ or not (len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--2b")):
        raise SystemExit("Run python -B scripts/qwen.py PATH_TO_QWEN_FILES [--2b]")
    files,folder=FILES,ROOT/"evidence"
    if len(sys.argv)==3:
        from fetch_2b import DIGESTS
        files={name:digest for name,(_,digest) in DIGESTS.items()}
        folder=folder/"larger"
    data = collect(sys.argv[1],files)
    expected = (folder/"qwen_ranks.csv").read_text(encoding="utf-8")
    if data != expected:
        raise ValueError("Regeneration differs. Check CPU settings and library versions.")
    print("Verified target-path ranks.")
