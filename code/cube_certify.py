#!/usr/bin/env python3
"""Cube-and-conquer DRAT certificate for one n (same CNF as certify_chain.py).
The CNF is split on the k elements that occur most often in the 6-literal clauses; each of the
2^k cubes (k unit clauses added) is solved by kissat with a DRAT proof and checked by drat-trim.
The sign patterns cover all assignments, so all cubes UNSAT => the CNF is UNSAT.
Usage: cube_certify.py n k [workers]  or  cube_certify.py n:k n:k ... [-P workers]   (appends to data/cube_cert.log; CERT_TMP = scratch dir)"""
import sys, json, subprocess, hashlib, os, itertools
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = os.environ.get('CERT_TMP', '/tmp'); log = f'{D}/data/cube_cert.log'
g = {}
for l in open(f'{D}/data/seq.jsonl'):
    d = json.loads(l); g[d['n']] = d['g']

def base_cnf(n):
    uj = f'{tmp}/U_{n}.json'; json.dump({j: g[j] for j in range(1, n)}, open(uj, 'w'))
    return subprocess.run(['python3', f'{D}/code/gen_cnf2.py', str(n), str(g[n] + 1), uj],
                          capture_output=True, text=True, check=True).stdout

def split_vars(cnf, k):
    c = Counter()
    for l in cnf.splitlines()[1:]:
        t = l.split()[:-1]
        if len(t) == 6:
            for v in t: c[-int(v)] += 1
    return [v for v, _ in sorted(c.items(), key=lambda t: (-t[1], t[0]))[:k]]

def cubes(cnf, vs):
    head, body = cnf.split('\n', 1); _, _, nv, nc = head.split()
    for signs in itertools.product((1, -1), repeat=len(vs)):
        yield (f'p cnf {nv} {int(nc) + len(vs)}\n' + body +
               ''.join(f'{s * v} 0\n' for s, v in zip(signs, vs)))

def prepare(n, k, done):
    assert g[n] == g[n - 1]
    cnf = base_cnf(n); vs = split_vars(cnf, k)
    sha = hashlib.sha256(cnf.encode()).hexdigest()[:16]
    with open(log, 'a') as f:
        f.write(f'base n={n} K={g[n] + 1} cnf_sha={sha} split={",".join(map(str, vs))} cubes={2 ** k}\n')
    jobs = []
    for i, c in enumerate(cubes(cnf, vs)):
        if hashlib.sha256(c.encode()).hexdigest()[:16] in done: continue
        fn = f'{tmp}/c{n}_{i:03d}.cnf'; open(fn, 'w').write(c); jobs.append(fn)
    return jobs

if __name__ == '__main__':
    # cube_certify.py n k [workers]   or   cube_certify.py n:k n:k ... [-P workers]
    a = sys.argv[1:]; P = 3
    if '-P' in a: i = a.index('-P'); P = int(a[i + 1]); del a[i:i + 2]
    if ':' in a[0]: specs = [tuple(map(int, t.split(':'))) for t in a]
    else:
        specs = [(int(a[0]), int(a[1]))]
        if len(a) > 2: P = int(a[2])
    done = set()
    if os.path.exists(log):
        for l in open(log):
            if 's VERIFIED' in l: done.add(l.split()[1][4:])
    jobs = [j for n, k in specs for j in prepare(n, k, done)]
    def run(fn):
        subprocess.run([f'{D}/code/certify_cube.sh', fn, log]); os.remove(fn)
    with ThreadPoolExecutor(P) as ex: list(ex.map(run, jobs))
    print('submitted', len(jobs), 'cubes for', specs)
