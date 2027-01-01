"""Optional checkpoint-size repeat. Download only the three pinned Qwen 2B artifacts."""
import hashlib
from pathlib import Path
from urllib.request import Request,urlopen
import sys

REVISION='15852e8c16360a2fea060d615a32b45270f8a8fc'
REMOTE='https://huggingface.co/Qwen/Qwen3.5-2B/resolve/'+REVISION+'/'
DIGESTS={
    'config.json':(2908,'ed1c1723241f23f7f4e23430759cbd7dcfb4103cbdfe052bfe7626b57c2615b4'),
    'tokenizer.json':(12807982,'5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42'),
    'model.safetensors-00001-of-00001.safetensors':
        (4548221488,'aa33250c4fc64891ddfaba3a314fd9542ea371843c387178b425fbcc5ed680b1')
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
    print('PASS pinned 2B digests')


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Supply a directory outside the study.')
    fetch(Path(sys.argv[1]))
