#!/usr/bin/env python3
"""Markdown summary of data/cert_chain.log and data/cube_cert.log: one row per certified n
(completeness decided by check_log.status, which regenerates every CNF and cube)."""
import re, os, sys
from collections import defaultdict
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{D}/code')
import check_log as ck
g = ck.g; logs = ck.read_logs()
whole = {}
for l in open(f'{D}/data/cert_chain.log'):
    if 'drat-trim s VERIFIED' in l:
        m = dict(re.findall(r'(\w+)=(\S+)', l))
        whole[int(m['n'])] = (int(m['solve'][:-1]), int(m['check'][:-1]), int(m['proofKB']))
agg = defaultdict(lambda: [0, 0, 0, 0])
for l in open(ck.cc.log):
    if 's VERIFIED' in l:
        n = int(re.match(r'c(\d+)_', l).group(1)); m = dict(re.findall(r'(\w+)=(\S+)', l))
        a = agg[n]; a[0] += 1; a[1] += int(m['solve'][:-1]); a[2] += int(m['check'][:-1]); a[3] += int(m['proofKB'])
need = [n for n in sorted(g) if n > 1 and g[n] == g[n - 1]]
rows, miss = {}, []
for n in need:
    ok, how = ck.status(n, logs)
    if not ok: miss.append(n); continue
    s, c, kb = whole[n] if how == 'whole CNF' else agg[n][1:]
    if how != 'whole CNF': how += f', {agg[n][0]} proofs'
    rows[n] = (g[n] + 1, how, s, c, kb)
print('| n | K (shown impossible) | proof | kissat | drat-trim | proof size |')
print('|---|---|---|---|---|---|')
for n in sorted(rows):
    K, how, s, c, kb = rows[n]
    print(f'| {n} | {K} | {how} | {s} s | {c} s | {kb / 1024:.0f} MB |')
tot = [sum(r[i] for r in rows.values()) for i in (2, 3)]
print(f'\n{len(rows)} instances; total {tot[0] / 3600:.1f} h of solving and {tot[1] / 3600:.1f} h of checking, one core each.')
print('Non-jump n <= %d: %d. ' % (max(g), len(need)) +
      ('All certified.' if not miss else 'Not yet certified (running): ' + ', '.join(map(str, miss)) + '.'))
