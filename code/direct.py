"""Direct CP-SAT model for g_3(n): largest A in [n] with every m having <= 2 reps m=xy, x<y in A."""
import sys, time
from ortools.sat.python import cp_model

def reps(n):
    R = {}
    for x in range(1, n+1):
        for y in range(x+1, n+1):
            R.setdefault(x*y, []).append((x, y))
    return {m: r for m, r in R.items() if len(r) >= 3}

def solve(n, K=None, tl=3600, workers=4, verbose=False):
    R = reps(n)
    M = cp_model.CpModel()
    x = [None] + [M.NewBoolVar('x%d' % i) for i in range(1, n+1)]
    for m, r in R.items():
        bs = []
        for (a, b) in r:
            v = M.NewBoolVar('')
            M.AddBoolOr([v, x[a].Not(), x[b].Not()])
            bs.append(v)
        M.Add(sum(bs) <= 2)
    # primes p > n/2 are free
    if K is None:
        M.Maximize(sum(x[1:]))
    else:
        M.Add(sum(x[1:]) >= K)
    S = cp_model.CpSolver()
    S.parameters.max_time_in_seconds = tl
    S.parameters.num_workers = workers
    S.parameters.log_search_progress = verbose
    t = time.time(); st = S.Solve(M); dt = time.time() - t
    A = [i for i in range(1, n+1) if S.Value(x[i])] if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None
    return S.StatusName(st), (S.ObjectiveValue() if K is None and A else None), A, dt

if __name__ == '__main__':
    n = int(sys.argv[1]); K = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] not in ("", "-") else None
    st, obj, A, dt = solve(n, K, tl=float(sys.argv[3]) if len(sys.argv) > 3 else 600)
    print(n, K, st, obj, len(A) if A else None, '%.1fs' % dt, A)
