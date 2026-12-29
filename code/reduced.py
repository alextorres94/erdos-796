"""Reduced CP-SAT model for g_3(n) (Erdos #796).

Lemma A. Let s = isqrt(n). For a prime p > s put m_p = n // p. If m_p <= 2, every set A that is
valid stays valid after adding p*1 .. p*m_p.  So g_3(n) = small(n) + h(n), where small(n) counts
those elements and h(n) is the largest valid subset of V = [n] minus them.
Symmetry breaking (both WLOG, see WRITEUP):
  (i)  a block p with m_p >= 3 has either |S_p| >= 3 or S_p = {1,2};
  (ii) blocks with equal m_p are ordered lexicographically.
"""
import sys, time
from math import isqrt
from ortools.sat.python import cp_model

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b'\x00\x00'
    for i in range(2, isqrt(n) + 1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n + 1) if s[i]]

def structure(n):
    s = isqrt(n)
    big = [p for p in primes_upto(n) if p > s]
    small_elems = [p*u for p in big if n // p <= 2 for u in range(1, n // p + 1)]
    blocks = {p: n // p for p in big if n // p >= 3}
    V = [e for e in range(1, n + 1) if e not in set(small_elems)]
    return s, small_elems, blocks, V

def reps(V):
    R = {}
    for i, x in enumerate(V):
        for y in V[i+1:]:
            R.setdefault(x*y, []).append((x, y))
    return {m: r for m, r in R.items() if len(r) >= 3}

def build(n, K=None, symm=True):
    s, small, blocks, V = structure(n)
    R = reps(V)
    M = cp_model.CpModel()
    x = {e: M.NewBoolVar('x%d' % e) for e in V}
    for m, r in R.items():
        bs = []
        for (a, b) in r:
            v = M.NewBoolVar('')
            M.AddBoolOr([v, x[a].Not(), x[b].Not()])
            bs.append(v)
        M.Add(sum(bs) <= 2)
    if symm:
        for p, mp in blocks.items():
            big = M.NewBoolVar('big%d' % p)
            zs = [x[p*u] for u in range(1, mp + 1)]
            M.Add(sum(zs) >= 3).OnlyEnforceIf(big)
            M.AddBoolAnd([x[p], x[2*p]]).OnlyEnforceIf(big.Not())
        by_m = {}
        for p, mp in sorted(blocks.items()): by_m.setdefault(mp, []).append(p)
        for mp, ps in by_m.items():
            for p, q in zip(ps, ps[1:]):
                M.Add(sum((1 << (mp - u)) * x[p*u] for u in range(1, mp + 1)) >=
                      sum((1 << (mp - u)) * x[q*u] for u in range(1, mp + 1)))
    obj = sum(x.values())
    if K is None: M.Maximize(obj)
    else: M.Add(obj >= K - len(small))
    return M, x, small, blocks, V, R

def solve(n, K=None, tl=3600, workers=4, symm=True, verbose=False):
    M, x, small, blocks, V, R = build(n, K, symm)
    S = cp_model.CpSolver()
    S.parameters.max_time_in_seconds = tl
    S.parameters.num_workers = workers
    S.parameters.log_search_progress = verbose
    t = time.time(); st = S.Solve(M); dt = time.time() - t
    A = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        A = sorted(small + [e for e in V if S.Value(x[e])])
    return S.StatusName(st), A, dt, len(small), len(V), len(R)

def check(A, n):
    A = sorted(set(A)); assert all(1 <= a <= n for a in A)
    from collections import Counter
    c = Counter(a*b for i, a in enumerate(A) for b in A[i+1:])
    return max(c.values(), default=0) <= 2

if __name__ == '__main__':
    n = int(sys.argv[1]); K = None if sys.argv[2] in ('-', '') else int(sys.argv[2])
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 600
    st, A, dt, ns, nv, nr = solve(n, K, tl)
    print(n, K, st, len(A) if A else None, 'ok' if A and check(A, n) else '', '%.1fs' % dt,
          'small=%d |V|=%d constraints=%d' % (ns, nv, nr), A)
