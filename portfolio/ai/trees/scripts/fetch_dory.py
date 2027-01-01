"""Optional cross-family test. Verify and fetch only model tensors, index, tokenizer and config."""
import hashlib
from pathlib import Path
from urllib.request import Request,urlopen
import sys

REVISION='ce8aed8438f7c3a6987c39e6fe1f75744dbc2d36'
REMOTE='https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16/resolve/'+REVISION+'/'
DIGESTS={
    'config.json':(1843, '7fb26c7c33532b8274c150c00b412e771c2d8cd051cf92dbd269efbda3ee8105'),
    'tokenizer.json':(17077484, '623c34567aebb18582765289fbe23d901c62704d6518d71866e0e58db892b5b7'),
    'model.safetensors.index.json':(66029, '5af39daa3a27f1f9faa1f59aa29c1780faf7e579b9ccaf734714b713e878c23f'),
    'model-00001-of-00002.safetensors':(5344557240, '70f5fb2adc2f8669d6911e2c8c0cc727cd71d9de1add331210d93b37776a04d5'),
    'model-00002-of-00002.safetensors':(2887939272, '8c114c5b2c4ea0a2b40894339b61589da09624ce678a693e006e6163cd5da478'),
}


def validate(file):
    size,digest=DIGESTS[file.name.removesuffix('.part')]
    with file.open('rb') as f:
        if file.stat().st_size!=size or hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(f"File failed validation: {file}")


def fetch(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for name,(size,digest) in DIGESTS.items():
        final=folder/name
        if final.is_file():
            validate(final)
            continue
        part=folder/(name+'.part')
        offset=part.stat().st_size if part.exists() else 0
        while offset<size:
            end=min(size,offset+(1<<26))
            interval=f'{offset}-{end-1}'
            req=Request(REMOTE+name,headers={'Range':f'bytes={interval}'})
            with urlopen(req,timeout=180) as resp:
                if resp.status==200 and offset==0:
                    end=size
                elif resp.status!=206 or resp.getheader('Content-Range')!=f'bytes {interval}/{size}':
                    raise ValueError('Unexpected checkpoint range')
                with part.open('ab') as out:
                    while offset<end:
                        block=resp.read(min(1<<22,end-offset))
                        if not block:
                            raise ValueError('Incomplete range')
                        out.write(block)
                        offset+=len(block)
            print(name,offset,size,flush=True)
        validate(part)
        part.rename(final)
    print('PASS pinned Dory 2.0 digests')


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Supply a directory outside the study.')
    fetch(Path(sys.argv[1]))
