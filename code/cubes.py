#!/usr/bin/env python3
"""Split a CNF into 2^k cubes on the k given variables (x_e is variable e in gen_cnf2.py).
The 2^k sign patterns cover every assignment, so the CNF is UNSAT iff every cube is.
Usage: cubes.py in.cnf outprefix e1 e2 ... ek   -> outprefix_000.cnf ...  (adds k unit clauses)"""
import sys, itertools
src, pre, vs = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3:]]
lines = open(src).read().split('\n', 1)
h = lines[0].split(); nv, nc = int(h[2]), int(h[3]); body = lines[1]
for i, signs in enumerate(itertools.product((1, -1), repeat=len(vs))):
    with open('%s_%03d.cnf' % (pre, i), 'w') as f:
        f.write('p cnf %d %d\n' % (nv, nc + len(vs)))
        f.write(body if body.endswith('\n') else body + '\n')
        for s, v in zip(signs, vs): f.write('%d 0\n' % (s * v))
