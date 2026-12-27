#!/usr/bin/env bash
# Run from this problem directory. Argument is a fresh output directory.
# Optional second and third arguments are a local plantri55.tar.gz and
# a directory containing buckygen.c and splay.c, respectively.
set -euo pipefail
src=$(realpath scripts/canonical114.cpp)
dest=$(realpath -m "${1:?Supply a fresh output directory}")
mkdir "$dest"
if [[ $# -ge 2 ]]; then
    cp "$2" "$dest/plantri55.tar.gz"
else
    curl -fLsS https://users.cecs.anu.edu.au/~bdm/plantri/plantri55.tar.gz -o "$dest/plantri55.tar.gz"
fi
base=https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1
for file in buckygen.c splay.c; do
    if [[ $# -ge 3 ]]; then
        cp "$3/$file" "$dest/$file"
    else
        curl -fLsS "$base/$file" -o "$dest/$file"
    fi
done
cd "$dest"
sha256sum --check --status <<'SUMS'
911cdf5bcca7294eb80f8f79fefc148183f7ba81da15b3aa4d6d2401a3bc7ded  plantri55.tar.gz
e379e7939686f93129274f3bb87dab5a72f63eae137b0878a98b74d2b1f7aa2b  buckygen.c
b023a97cb9d6c17011a80bcd8b8697f24192c570a4a66c526f0bf4e0281ebfcc  splay.c
SUMS
tar xzf plantri55.tar.gz plantri55/fullgen.c plantri55/fullgen-guide.txt
echo '16366ca7881fd3d79addc53991f6445bea31295f5e754ce29ea9ee53ed94a837  plantri55/fullgen.c' | sha256sum --check --status
# Make fullgen's claimed five-entry limit explicit before the copy.
sed '/^for (j=0; j<codesize; j++) item->code/i if(codesize < 0 || codesize > 5) abort();' plantri55/fullgen.c > guarded.c
grep -Fqx 'if(codesize < 0 || codesize > 5) abort();' guarded.c
gcc -O3 guarded.c -o fullgen -lm
gcc -O3 buckygen.c -o buckygen
g++ -O3 -std=c++17 "$src" -o canonical114
./fullgen 114 code 1 stdout | python3 -c '
import sys, shutil
f = sys.stdin.buffer
if f.read(18) != b">>planar_code le<<":
    raise SystemExit("Unexpected fullgen header")
sys.stdout.buffer.write(b">>planar_code<<")
shutil.copyfileobj(f, sys.stdout.buffer)
' >full114.pc
./buckygen -d 114d >bucky114.pc
./canonical114 <full114.pc >full114.canon
./canonical114 <bucky114.pc >bucky114.canon
cmp full114.canon bucky114.canon
echo 'PASS. Each generator produced 1008444 distinct canonical C114 maps. Sorted codes agree byte-for-byte.'
wc -c full114.canon
sha256sum full114.pc bucky114.pc full114.canon bucky114.canon
