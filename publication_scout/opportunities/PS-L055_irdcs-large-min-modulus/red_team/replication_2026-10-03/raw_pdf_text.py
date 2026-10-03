"""Second, poppler-independent text extraction: inflate every FlateDecode stream with zlib and
concatenate the string operands of Tj/TJ operators. Crude (no font encoding maps, no kerning
spaces) but enough to confirm the word sequence of the quoted sentence exists in the file."""
import re, sys, zlib, hashlib
data = open(sys.argv[1], 'rb').read()
print("md5", hashlib.md5(data).hexdigest()); print("sha256", hashlib.sha256(data).hexdigest())
out = []
for m in re.finditer(rb'stream\r?\n', data):
    s = m.end(); e = data.find(b'endstream', s)
    try: dec = zlib.decompress(data[s:e])
    except Exception: continue
    if b'TJ' not in dec and b'Tj' not in dec: continue
    txt = []
    for arr in re.finditer(rb'\[(.*?)\]\s*TJ|\((.*?)\)\s*Tj', dec, re.S):
        body = arr.group(1) if arr.group(1) is not None else b'(' + arr.group(2) + b')'
        for lit in re.finditer(rb'\(((?:\\.|[^\\)])*)\)|(-?\d+\.?\d*)', body):
            if lit.group(1) is not None:
                t = re.sub(rb'\\(.)', rb'\1', lit.group(1)); txt.append(t.decode('latin-1'))
            elif float(lit.group(2)) < -200: txt.append(' ')
        txt.append(' ')
    out.append(''.join(txt))
full = re.sub(r'\s+', ' ', '\n'.join(out))
for pat in ["Can the smallest modulus", "arbitrarily large", "all moduli odd", "Open Problems"]:
    for mm in re.finditer(re.escape(pat), full):
        print(repr(pat), '->', repr(full[max(0, mm.start()-120): mm.end()+80]))
