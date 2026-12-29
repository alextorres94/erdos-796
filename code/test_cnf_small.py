#!/usr/bin/env python3
"""Test gen_cnf2.py against the values: for every n <= 45 the CNF must be SAT at K = g(n), with a
model that is a valid set of size >= K, and UNSAT at K = g(n) + 1.  Needs kissat."""
import json, subprocess, sys, os, tempfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, D + '/code')
from reduced import check
g = {}
for l in open(D + '/data/seq.jsonl'):
    d = json.loads(l); g[d['n']] = d['g']
tmp = tempfile.mkdtemp(); bad = 0
for n in range(2, 46):
    json.dump({k: g[k] for k in g if k < n}, open(tmp + '/U.json', 'w'))
    for K, exp in ((g[n], 10), (g[n] + 1, 20)):
        cnf = subprocess.run(['python3', D + '/code/gen_cnf2.py', str(n), str(K), tmp + '/U.json'],
                             capture_output=True, text=True).stdout
        open(tmp + '/t.cnf', 'w').write(cnf)
        r = subprocess.run([D + '/tools/kissat/build/kissat', '-q', tmp + '/t.cnf'], capture_output=True, text=True)
        if r.returncode != exp: bad += 1; print('MISMATCH', n, K, r.returncode)
        if r.returncode == 10:
            pos = {int(t) for l in r.stdout.splitlines() if l.startswith('v') for t in l.split()[1:] if int(t) > 0}
            A = [i for i in range(1, n + 1) if i in pos]
            if not (check(A, n) and len(A) >= K): bad += 1; print('BAD MODEL', n, K)
print('n <= 45: mismatches =', bad)
