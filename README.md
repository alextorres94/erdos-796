# Erdős #796 — exact values of g₃(n) beyond n = 91

g₃(n) is the largest A ⊆ {1,…,n} in which every integer has at most two representations
a·b with a < b in A (OEIS A401834).

| | |
|---|---|
| New exact values | g₃(n) for 92 ≤ n ≤ 109 |
| Lower bounds | explicit sets, `code/verify_witnesses.py` |
| Upper bounds | CP-SAT optimality for every n, and DRAT proofs (kissat + drat-trim) for all 30 n ≤ 109 that need one |
| Write-up | [WRITEUP.md](WRITEUP.md) |

Data:
- `data/seq.jsonl`: n, g₃(n), witness set.
- `data/cert_chain.log`: one line per n certified as a whole CNF.
- `data/cube_cert.log`: one line per cube proof (n = 92, 100, 104, 105, 108).

`python3 code/check_log.py 109` regenerates every CNF and cube and confirms each has a drat-trim
`s VERIFIED` line (output: `uncertified: 0`).
