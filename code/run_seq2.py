"""Continue data/seq.jsonl: for each next n, maximize |A| with CP-SAT (cuts from our own earlier
values). Records status OPTIMAL with witness; stops at the first n not proven within the limit."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cuts import solve
from reduced import check
N = int(sys.argv[1]); tl = float(sys.argv[2]); out = 'data/seq.jsonl'
g, W = {}, {}
for l in open(out):
    d = json.loads(l); g[d['n']] = d['g']; W[d['n']] = d['A']
n = max(g) + 1
while n <= N:
    st, A, dt = solve(n, None, g, tl, hint=set(W[n - 1]) | {n})
    if st != 'OPTIMAL':
        print('n=%d %s after %.0fs, best %s' % (n, st, dt, len(A) if A else None), flush=True)
        if A: open('data/n_unproven.jsonl', 'a').write(json.dumps(dict(n=n, size=len(A), A=A)) + '\n')
        break
    assert check(A, n) and g[n - 1] <= len(A) <= g[n - 1] + 1
    g[n] = len(A); W[n] = A
    open(out, 'a').write(json.dumps(dict(n=n, g=g[n], status='OPTIMAL(max)', sec=round(dt, 2), A=A)) + '\n')
    print(n, g[n], '%.1fs' % dt, flush=True)
    n += 1
