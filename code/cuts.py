"""Direct CP-SAT model for g_3(n) >= K with valid redundant cuts from smaller values:
  |A ∩ [k]| <= g(k)            (a prefix of a valid set is valid)
  |A ∩ dZ| <= g(n // d)        (d*S is valid iff S is valid: (da)(db) = d^2 ab)
Elements of blocks with m_p <= 2 are fixed in A (Lemma A)."""
import sys, time, json
from ortools.sat.python import cp_model
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from reduced import structure, check

def reps_all(n):
    R = {}
    for a in range(1, n + 1):
        for b in range(a + 1, n // 1 + 1):
            R.setdefault(a * b, []).append((a, b))
    return {m: r for m, r in R.items() if len(r) >= 3}

def solve(n, K, g, tl=3600, workers=4, fix_small=True, prefix=True, mult=True, verbose=False, hint=None):
    s, small, blocks, V = structure(n)
    M = cp_model.CpModel()
    x = [None] + [M.NewBoolVar('x%d' % i) for i in range(1, n + 1)]
    for m, r in reps_all(n).items():
        bs = []
        for (a, b) in r:
            v = M.NewBoolVar(''); M.AddBoolOr([v, x[a].Not(), x[b].Not()]); bs.append(v)
        M.Add(sum(bs) <= 2)
    if fix_small:
        for e in small: M.Add(x[e] == 1)
    if prefix:
        for k in range(1, n):
            if k in g: M.Add(sum(x[1:k + 1]) <= g[k])
    if mult:
        for d in range(2, n // 2 + 1):
            if n // d in g: M.Add(sum(x[d::d]) <= g[n // d])
    if hint:
        for i in range(1, n + 1): M.AddHint(x[i], 1 if i in hint else 0)
    if K is None: M.Maximize(sum(x[1:]))
    else: M.Add(sum(x[1:]) >= K)
    S = cp_model.CpSolver()
    S.parameters.max_time_in_seconds = tl; S.parameters.num_workers = workers
    S.parameters.log_search_progress = verbose
    t = time.time(); st = S.Solve(M); dt = time.time() - t
    A = [i for i in range(1, n + 1) if S.Value(x[i])] if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None
    return S.StatusName(st), A, dt

if __name__ == '__main__':
    n = int(sys.argv[1]); K = None if sys.argv[2] == '-' else int(sys.argv[2])
    tl = float(sys.argv[3]); g = {int(k): v for k, v in json.load(open(sys.argv[4])).items()}
    st, A, dt = solve(n, K, g, tl)
    print(n, K, st, len(A) if A else None, ('ok' if check(A, n) else 'BAD') if A else '', '%.1fs' % dt, A, flush=True)
