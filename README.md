# Erdős #796 — exact values of g₃(n) beyond n = 91

g₃(n) is the largest A ⊆ {1,…,n} in which every integer has at most two representations
a·b with a < b in A (OEIS A401834).

| | |
|---|---|
| New exact values | g₃(n) for 92 ≤ n ≤ 109 |
| Lower bounds | explicit sets, `code/verify_witnesses.py` |
| Upper bounds | CP-SAT optimality for every n; DRAT certificates (kissat + drat-trim), status in WRITEUP §4 |
| Write-up | [WRITEUP.md](WRITEUP.md) |

Data: `data/seq.jsonl` (n, g₃(n), witness), `data/cert_chain.log` (one line per certified n).
