#!/usr/bin/env python3
"""CNF for "g_3(n) >= K" (Erdos #796), reduced by Lemma A (see reduced.py / WRITEUP).
Usage: gen_cnf.py n K [nosymm] > out.cnf
Variables x_e for e in V(n).  For every m with >= 3 representations m = ab (a < b in V), and every
3 of them, a 6-literal clause forbids all three.  A sequential counter asserts sum x_e >= K - small.
Symmetry breaking (WLOG, see WRITEUP): (i) a block p with m_p >= 3 has |S_p| >= 3 or S_p = {1,2};
(ii) blocks with equal m_p are in lexicographic order."""
import sys
from itertools import combinations
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from reduced import structure, reps
n, K = int(sys.argv[1]), int(sys.argv[2]); symm = 'nosymm' not in sys.argv[3:]
s, small, blocks, V = structure(n)
nv = 0
def new():
    global nv; nv += 1; return nv
cl = []
x = {e: new() for e in V}
for m, r in sorted(reps(V).items()):
    for t in combinations(r, 3):
        cl.append([-x[e] for pr in t for e in pr])
def atleast(lits, k):  # sequential counter: asserts sum(lits) >= k
    if k <= 0: return
    if k > len(lits): cl.append([]); return
    S = {}
    def sv(i, j):
        if j == 0: return True
        if j > i: return False
        return S[i, j]
    for i in range(1, len(lits) + 1):
        for j in range(1, min(i, k) + 1):
            S[i, j] = new(); v = S[i, j]; a = sv(i - 1, j); b = sv(i - 1, j - 1)
            # v -> (a or (lit_i and b))
            if a is not True:
                cl.append([-v, lits[i - 1]] + ([a] if a is not False else []))
                if b is not True: cl.append([-v] + [l for l in (a, b) if l is not False])
    cl.append([S[len(lits), k]])
if symm:
    for p, mp in sorted(blocks.items()):
        zs = [x[p * u] for u in range(1, mp + 1)]
        # |S_p| >= 3 or (x_p and x_2p):  for each 3-subset-free... encode: not(x_p and x_2p) -> sum >= 3
        # i.e. for every set W of mp-2 literals... use: (x_p or atleast3) and (x_2p or atleast3)
        # atleast3 via auxiliary g with g -> sum(zs) >= 3, encoded by: for each (mp-2)-subset F of
        # zs, g -> OR(zs not in ... ) ; simpler: g -> OR over each pair-complement.
        g = new()
        cl.append([x[p], g]); cl.append([x[2 * p], g])
        # g -> at least 3 of zs: for every subset D of size mp-2, OR(D) must hold
        for D in combinations(zs, mp - 2):
            cl.append([-g] + list(D))
    by_m = {}
    for p, mp in sorted(blocks.items()): by_m.setdefault(mp, []).append(p)
    for mp, ps in by_m.items():
        for p, q in zip(ps, ps[1:]):
            # bits of S_p >=_lex bits of S_q (u = 1 most significant)
            a = [x[p * u] for u in range(1, mp + 1)]; b = [x[q * u] for u in range(1, mp + 1)]
            eq = None  # eq_i: prefixes 1..i are equal (implied direction only)
            for i in range(mp):
                pre = [] if eq is None else [-eq]
                cl.append(pre + [a[i], -b[i]])          # equal prefix -> a_i >= b_i
                if i < mp - 1:
                    e2 = new()                          # (eq and a_i == b_i) -> e2
                    cl.append(pre + [-a[i], -b[i], e2]); cl.append(pre + [a[i], b[i], e2])
                    eq = e2
atleast(list(x.values()), K - len(small))
print(f"p cnf {nv} {len(cl)}")
for c in cl: print(" ".join(map(str, c)), 0)
