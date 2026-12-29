#!/usr/bin/env python3
"""Check every witness in data/seq.jsonl straight from the definition: A is a subset of {1..n},
|A| = g(n), and no integer is a product a*b (a < b in A) in more than two ways."""
import json, sys
from collections import Counter
f = sys.argv[1] if len(sys.argv) > 1 else 'data/seq.jsonl'
ok = 0
for line in open(f):
    d = json.loads(line); n, g, A = d['n'], d['g'], sorted(set(d['A']))
    assert len(A) == g and all(1 <= a <= n for a in A), n
    c = Counter(a * b for i, a in enumerate(A) for b in A[i + 1:])
    assert max(c.values(), default=0) <= 2, n
    ok += 1
print('all', ok, 'witnesses valid')
