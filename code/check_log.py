#!/usr/bin/env python3
"""For every non-jump n <= N, regenerate the CNF from data/seq.jsonl and confirm that the logs hold
a drat-trim 's VERIFIED' line for exactly that CNF (data/cert_chain.log), or for every one of its
cubes (data/cube_cert.log).  A cube may instead be split once more ('sub' line): then every one
of its sub-cubes needs a verified line.  Jumps g(n) = g(n-1) + 1 need no certificate.
Usage: check_log.py N"""
import sys, os, hashlib, re
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{D}/code')
import cube_certify as cc
g = cc.g
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]

def read_logs():
    whole = {}; ver = set(); bases = {}; subs = {}
    for l in open(f'{D}/data/cert_chain.log'):
        if 'drat-trim s VERIFIED' in l:
            whole.setdefault(int(l.split()[0][2:]), set()).add(re.search(r'cnf_sha=(\w+)', l).group(1))
    if os.path.exists(cc.log):
        for l in open(cc.log):
            if l.startswith(('base ', 'sub ')):
                m = dict(t.split('=') for t in l.split()[1:])
                vs = [int(v) for v in m['split'].split(',')]
                if l.startswith('base '): bases.setdefault(int(m['n']), []).append((m['cnf_sha'], vs))
                else: subs.setdefault(m['cube_sha'], []).append(vs)
            elif 's VERIFIED' in l: ver.add(l.split()[1][4:])
    return whole, ver, bases, subs

def status(n, logs):
    """(True, how) if n has a complete verified certificate, else (False, what is missing)."""
    whole, ver, bases, subs = logs
    cnf = cc.base_cnf(n); sha = H(cnf)
    if sha in whole.get(n, ()): return True, 'whole CNF'
    best = None
    for bs, vs in bases.get(n, []):
        if bs != sha: continue
        miss, nsub = [], 0
        for i, c in enumerate(cc.cubes(cnf, vs)):
            if H(c) in ver: continue
            if any(all(H(s) in ver for s in cc.cubes(c, sv)) for sv in subs.get(H(c), [])):
                nsub += 1; continue
            miss.append(i)
        if not miss:
            return True, f'{2 ** len(vs)} cubes' + (f' ({nsub} split again)' if nsub else '')
        best = f'cubes missing: {miss}'
    return False, best or 'no certificate'

if __name__ == '__main__':
    N = int(sys.argv[1]); logs = read_logs(); bad = 0
    for n in range(2, N + 1):
        if g[n] == g[n - 1] + 1: continue
        ok, how = status(n, logs)
        print(n, 'verified:' if ok else 'NOT CERTIFIED:', how); bad += not ok
    print('uncertified:', bad)
