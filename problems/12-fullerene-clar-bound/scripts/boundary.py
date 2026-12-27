"""Compare the 128-bit and extended search on 128 vertices and test bit 129."""
from pathlib import Path
from subprocess import run, PIPE
from tempfile import TemporaryDirectory
import resource
import signal
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
resource.setrlimit(resource.RLIMIT_CORE, (0,0))
src = Path(__file__).resolve().parent
with TemporaryDirectory() as tmp:
    work = Path(tmp)
    for order in (128,130):
        run([sys.executable,src/"wide.py",src,work,str(order)], check=True)
        for file, name in [("emit.cpp","emit"),("check_cover.cpp","check")]:
            run(["g++","-std=c++17","-O2","-fsanitize=undefined",
                 "-fno-sanitize-recover=all",file,"-o",name],cwd=work,check=True)
        for n in range(128,order+1,2):
            generated = run([sys.argv[1],"-d",f"{n}d","0/2048"],stdout=PIPE,check=True)
            data = generated.stdout
            count,tail=divmod(len(data)-15,4*n+1)
            assert count and not tail
            witness = run([work/"emit",str(n)],input=data,stdout=PIPE,check=True).stdout
            assert len(witness)==n*count
            if n==128 and order==128:
                earlier=data,witness
            if n==128 and order==130:
                assert earlier==(data,witness)
                print(f"128 both representations gave identical witnesses for {count} records")
            graph,proof=work/"graphs.pc",work/"witnesses.bin"
            graph.write_bytes(data)
            proof.write_bytes(witness)
            check=[work/"check",str(n),str(count),graph,proof]
            run(check,check=True,stdout=PIPE)
            proof.write_bytes(witness[:-1]+bytes([255]))
            assert run(check,stdout=PIPE,stderr=PIPE).returncode==-signal.SIGABRT
            print(f"build {order}, n={n}, last label corruption rejected")
