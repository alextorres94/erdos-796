#!/usr/bin/env python3
"""CNF for "g_3(n) >= K" (Erdos #796) with prefix cuts.  Usage: gen_cnf2.py n K values.json > f.cnf
values.json maps k -> an upper bound on g_3(k) (certified earlier in the chain), for k < n.
Clauses:
  * x_e = 1 for e in a block with m_p <= 2 (Lemma A; WLOG);
  * for every m with >= 3 representations m = ab, a < b <= n, and every 3 of them:
    a 6-literal clause forbidding all three pairs;
  * a prefix counter c[k][j] <-> "at least j of x_1..x_k" (only the implied direction
    c -> ... is needed for the at-least, and ... -> c for the at-most), with
    not c[k][U_k + 1] for each bound U_k, and c[n][K];
  * symmetry breaking (i) and (ii) as in gen_cnf.py (WLOG)."""
import sys, json
from itertools import combinations
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from reduced import structure
n, K = int(sys.argv[1]), int(sys.argv[2])
U = {int(k): v for k, v in json.load(open(sys.argv[3])).items()} if len(sys.argv) > 3 else {}
symm = 'nosymm' not in sys.argv[4:]
s, small, blocks, V = structure(n)
nv = 0
def new():
    global nv; nv += 1; return nv
cl = []
x = [None] + [new() for _ in range(n)]
for e in small: cl.append([x[e]])
R = {}
for a in range(1, n + 1):
    for b in range(a + 1, n + 1): R.setdefault(a * b, []).append((a, b))
for m in sorted(R):
    r = R[m]
    if len(r) >= 3:
        for t in combinations(r, 3): cl.append([-x[e] for pr in t for e in pr])
# prefix counter, both directions:  c[k][j] <-> at least j of x_1..x_k   (j = 1..W)
W = K + 1
c = {}
for k in range(1, n + 1):
    for j in range(1, min(k, W) + 1):
        c[k, j] = new()
def C(k, j):
    if j <= 0: return True
    if j > k: return False
    return c[k, j]
for k in range(1, n + 1):
    for j in range(1, min(k, W) + 1):
        v = c[k, j]; a = C(k - 1, j); b = C(k - 1, j - 1)
        # v <-> a or (x_k and b)
        # v -> a or x_k ; v -> a or b
        if a is not True:
            cl.append([-v, x[k]] + ([a] if a is not False else []))
            if b is not True: cl.append([-v] + [l for l in (a, b) if l is not False])
        # a -> v ; (x_k and b) -> v
        if a is not False: cl.append([v] + ([-a] if a is not True else []))
        if b is not False: cl.append([v, -x[k]] + ([-b] if b is not True else []))
        elif j == 1: pass
for k, u in U.items():
    if k < n and u + 1 <= min(k, W): cl.append([-c[k, u + 1]])
if K > n: cl.append([])
else: cl.append([c[n, K]])
if symm:
    for p, mp in sorted(blocks.items()):
        zs = [x[p * u] for u in range(1, mp + 1)]
        g = new(); cl.append([x[p], g]); cl.append([x[2 * p], g])
        for D in combinations(zs, mp - 2): cl.append([-g] + list(D))
    by_m = {}
    for p, mp in sorted(blocks.items()): by_m.setdefault(mp, []).append(p)
    for mp, ps in by_m.items():
        for p, q in zip(ps, ps[1:]):
            a = [x[p * u] for u in range(1, mp + 1)]; b = [x[q * u] for u in range(1, mp + 1)]
            eq = None
            for i in range(mp):
                pre = [] if eq is None else [-eq]
                cl.append(pre + [a[i], -b[i]])
                if i < mp - 1:
                    e2 = new(); cl.append(pre + [-a[i], -b[i], e2]); cl.append(pre + [a[i], b[i], e2]); eq = e2
print(f"p cnf {nv} {len(cl)}")
for cc in cl: print(" ".join(map(str, cc)), 0)
