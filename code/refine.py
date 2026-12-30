#!/usr/bin/env python3
"""Finish one cube split of n, refining the hardest cubes one more level.
The top split is the one of cube_certify.py (n, k_top).  Each cube listed in REFINE is split again
on the next k_sub most frequent elements (k_sub more unit clauses; 2^k_sub sub-cubes).  Every other
cube that has no verified line, and is not listed in SKIP (already running), is run as it is.
Usage: refine.py n k_top REFINE k_sub [SKIP] [-P workers]    (REFINE, SKIP: comma-separated indices)"""
import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
import subprocess
import cube_certify as cc
a = sys.argv[1:]; P = 4
if '-P' in a: i = a.index('-P'); P = int(a[i + 1]); del a[i:i + 2]
n, kt, ref, ks = int(a[0]), int(a[1]), {int(x) for x in a[2].split(',')}, int(a[3])
skip = {int(x) for x in a[4].split(',')} if len(a) > 4 else set()
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]
done = {l.split()[1][4:] for l in open(cc.log) if 's VERIFIED' in l}
cnf = cc.base_cnf(n); vs = cc.split_vars(cnf, kt + ks); top, sub = vs[:kt], vs[kt:]
jobs = []
for i, c in enumerate(cc.cubes(cnf, top)):
    if H(c) in done or i in skip: continue
    neg = bin(i).count('1')
    if i in ref:
        open(cc.log, 'a').write(f'sub n={n} cube={i:03d} cube_sha={H(c)} split={",".join(map(str, sub))} cubes={2 ** ks}\n')
        for j, s in enumerate(cc.cubes(c, sub)):
            if H(s) in done: continue
            fn = f'{cc.tmp}/c{n}_{i:03d}_{j:02d}.cnf'; open(fn, 'w').write(s); jobs.append((neg + bin(j).count('1'), fn))
    else:
        fn = f'{cc.tmp}/c{n}_{i:03d}.cnf'; open(fn, 'w').write(c); jobs.append((neg, fn))
jobs = [fn for _, fn in sorted(jobs, key=lambda t: -t[0])]   # hardest (most negated units) first
def run(fn):
    subprocess.run([f'{cc.D}/code/certify_cube.sh', fn, cc.log]); os.remove(fn)
print(len(jobs), 'jobs', flush=True)
with ThreadPoolExecutor(P) as ex: list(ex.map(run, jobs))
print('done')
