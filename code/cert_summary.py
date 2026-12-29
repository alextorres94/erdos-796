#!/usr/bin/env python3
"""Markdown summary of data/cert_chain.log and data/cube_cert.log: one row per certified n."""
import re, os
from collections import defaultdict
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = {}
for l in open(f'{D}/data/cert_chain.log'):
    if 'drat-trim s VERIFIED' not in l: continue
    m = dict(re.findall(r'(\w+)=(\S+)', l))
    rows[int(m['n'])] = (m['K'], 'whole CNF', int(m['solve'][:-1]), int(m['check'][:-1]), int(m['proofKB']))
base = {}; agg = defaultdict(lambda: [0, 0, 0, 0])
for l in open(f'{D}/data/cube_cert.log'):
    if l.startswith('base'):
        m = dict(re.findall(r'(\w+)=(\S+)', l)); base[int(m['n'])] = (m['K'], int(m['cubes']))
    elif 's VERIFIED' in l:
        n = int(re.match(r'c(\d+)_', l).group(1)); m = dict(re.findall(r'(\w+)=(\S+)', l))
        a = agg[n]; a[0] += 1; a[1] += int(m['solve'][:-1]); a[2] += int(m['check'][:-1]); a[3] += int(m['proofKB'])
for n, (K, c) in base.items():
    if agg[n][0] >= c and n not in rows:
        rows[n] = (K, '%d cubes' % c, agg[n][1], agg[n][2], agg[n][3])
print('| n | K (shown impossible) | proof | kissat | drat-trim | proof size |')
print('|---|---|---|---|---|---|')
for n in sorted(rows):
    K, how, s, c, kb = rows[n]
    print(f'| {n} | {K} | {how} | {s} s | {c} s | {kb / 1024:.0f} MB |')
import json
g = {}
for l in open(f'{D}/data/seq.jsonl'):
    d = json.loads(l); g[d['n']] = d['g']
need = [n for n in sorted(g) if n > 1 and g[n] == g[n - 1]]
miss = [n for n in need if n not in rows]
tot = [sum(r[i] for r in rows.values()) for i in (2, 3)]
print(f'\n{len(rows)} instances; total {tot[0] / 3600:.1f} h of solving and {tot[1] / 3600:.1f} h of checking, one core each.')
print('Non-jump n <= %d: %d. ' % (max(g), len(need)) + ('All certified.' if not miss else 'Not yet certified (running): ' + ', '.join(map(str, miss)) + '.'))
