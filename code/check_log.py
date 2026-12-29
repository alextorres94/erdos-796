#!/usr/bin/env python3
"""For every non-jump n <= N, regenerate the CNF from data/seq.jsonl and confirm that the logs hold
a drat-trim 's VERIFIED' line for exactly that CNF (data/cert_chain.log), or for every one of its
cubes (data/cube_cert.log).  Jumps g(n) = g(n-1) + 1 need no certificate.
Usage: check_log.py N"""
import sys, os, hashlib, re
N = int(sys.argv[1])
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{D}/code')
import cube_certify as cc
g = cc.g
whole = {}; ver = set(); bases = {}
for l in open(f'{D}/data/cert_chain.log'):
    if 'drat-trim s VERIFIED' in l:
        whole.setdefault(int(l.split()[0][2:]), set()).add(re.search(r'cnf_sha=(\w+)', l).group(1))
if os.path.exists(f'{D}/data/cube_cert.log'):
    for l in open(f'{D}/data/cube_cert.log'):
        if l.startswith('base '):
            m = dict(t.split('=') for t in l.split()[1:])
            bases.setdefault(int(m['n']), []).append((m['cnf_sha'], [int(v) for v in m['split'].split(',')]))
        elif 's VERIFIED' in l: ver.add(l.split()[1][4:])
bad = 0
for n in range(2, N + 1):
    if g[n] == g[n - 1] + 1: continue
    cnf = cc.base_cnf(n); sha = hashlib.sha256(cnf.encode()).hexdigest()[:16]
    if sha in whole.get(n, ()): print(n, 'whole CNF verified'); continue
    for bs, vs in bases.get(n, []):
        if bs != sha: continue
        miss = [i for i, c in enumerate(cc.cubes(cnf, vs)) if hashlib.sha256(c.encode()).hexdigest()[:16] not in ver]
        if not miss: print(n, 'all', 2 ** len(vs), 'cubes verified'); break
        print(n, 'cubes missing:', miss)
    else:
        print(n, 'NOT CERTIFIED'); bad += 1; continue
    if miss: bad += 1
print('uncertified:', bad)
