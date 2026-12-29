#!/usr/bin/env python3
"""DRAT certificate chain for the upper bounds g_3(n) <= g(n), in increasing n.
For every n with g(n) = g(n-1) (no jump) we build gen_cnf2.py n g(n)+1 with the prefix cuts
U_k = g(k), k < n (each already certified earlier in this chain, or implied by a jump), and
check UNSAT with kissat (binary DRAT proof) + drat-trim.  At a jump, g(n) <= g(n-1) + 1 is free.
Usage: certify_chain.py N [start]   (reads data/seq.jsonl; appends to data/cert_chain.log)"""
import sys, json, subprocess, hashlib, time, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = int(sys.argv[1]); start = int(sys.argv[2]) if len(sys.argv) > 2 else 2
tmp = os.environ.get('CERT_TMP', '/tmp')
g = {}
for l in open(f'{D}/data/seq.jsonl'):
    d = json.loads(l); g[d['n']] = d['g']
done = set()
if os.path.exists(f'{D}/data/cert_chain.log'):
    for l in open(f'{D}/data/cert_chain.log'):
        if 'drat-trim s VERIFIED' in l: done.add(int(l.split()[0].split('=')[1]))
for n in range(max(2, start), N + 1):
    if n not in g or g[n] != g[n - 1] or n in done: continue
    U = {k: g[k] for k in range(1, n)}
    uj = f'{tmp}/U_{n}.json'; json.dump(U, open(uj, 'w'))
    cnf = f'{tmp}/c{n}.cnf'; prf = f'{tmp}/c{n}.drat'
    with open(cnf, 'w') as f:
        subprocess.run(['python3', f'{D}/code/gen_cnf2.py', str(n), str(g[n] + 1), uj], stdout=f, check=True)
    sha = hashlib.sha256(open(cnf, 'rb').read()).hexdigest()[:16]
    t0 = time.time()
    r = subprocess.run([f'{D}/tools/kissat/build/kissat', '-q', '--unsat', cnf, prf], capture_output=True, text=True)
    t1 = time.time()
    st = [l for l in r.stdout.splitlines() if l.startswith('s ')]
    kb = os.path.getsize(prf) // 1024 if os.path.exists(prf) else -1
    c = subprocess.run([f'{D}/tools/drat-trim/drat-trim', cnf, prf, '-f', '-t', '200000'], capture_output=True, text=True)
    t2 = time.time()
    v = [l.strip() for l in c.stdout.splitlines() if l.startswith('s ')]
    line = (f'n={n} K={g[n]+1} cnf_sha={sha} kissat[{st[0] if st else r.returncode}] solve={t1-t0:.0f}s '
            f'proofKB={kb} drat-trim {v[0] if v else "rc=%d" % c.returncode} check={t2-t1:.0f}s')
    open(f'{D}/data/cert_chain.log', 'a').write(line + '\n'); print(line, flush=True)
    for fn in (prf, cnf, uj):
        if os.path.exists(fn): os.remove(fn)
