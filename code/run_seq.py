"""Compute g_3(n) for n = 1..N in order, each with the cuts built from our own earlier values.
At each n: g(n) is g(n-1) or g(n-1)+1. Ask CP-SAT for a set of size g(n-1)+1 (hinted by the
previous witness plus n); FEASIBLE -> g(n) = g(n-1)+1 with a checked witness; INFEASIBLE ->
g(n) = g(n-1)."""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cuts import solve
from reduced import check
N = int(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 7200
out = sys.argv[3] if len(sys.argv) > 3 else 'data/seq.jsonl'
g, W = {}, {}
try:
    for line in open(out):
        d = json.loads(line); g[d['n']] = d['g']; W[d['n']] = d['A']
except FileNotFoundError: pass
for n in range(1, N + 1):
    if n in g: continue
    prev = g.get(n - 1, 0); Wp = W.get(n - 1, [])
    st, A, dt = solve(n, prev + 1, g, tl, hint=set(Wp) | {n})
    if st in ('FEASIBLE', 'OPTIMAL'):
        assert check(A, n) and len(A) >= prev + 1; g[n] = prev + 1; W[n] = A
    elif st == 'INFEASIBLE':
        g[n] = prev; W[n] = Wp
    else:
        print('n=%d UNKNOWN after %.0fs' % (n, dt), flush=True); break
    rec = dict(n=n, g=g[n], status=st, sec=round(dt, 2), A=W[n])
    open(out, 'a').write(json.dumps(rec) + '\n')
    print(n, g[n], st, '%.1fs' % dt, flush=True)
