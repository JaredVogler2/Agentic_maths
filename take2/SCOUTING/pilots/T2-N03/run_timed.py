#!/usr/bin/env python3
"""Run a command with a hard timeout, record child CPU time (user+sys) and wall time.

Usage: run_timed.py TIMEOUT_S OUTFILE ERRFILE cmd args...
Prints one line: exit=<code> cpu=<s> wall=<s> out_bytes=<n>
(T2-N03 pilot helper; written 2026-09-26.)
"""
import os, resource, subprocess, sys, time

def main():
    tmo = float(sys.argv[1]); outf = sys.argv[2]; errf = sys.argv[3]; cmd = sys.argv[4:]
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.time()
    with open(outf, 'wb') as fo, open(errf, 'wb') as fe:
        try:
            p = subprocess.run(['nice', '-n', '10'] + cmd, stdout=fo, stderr=fe, timeout=tmo)
            code = p.returncode
        except subprocess.TimeoutExpired:
            code = 'TIMEOUT'
    t1 = time.time()
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
    print(f"exit={code} cpu={cpu:.2f} wall={t1 - t0:.2f} out_bytes={os.path.getsize(outf)}")

if __name__ == '__main__':
    main()
