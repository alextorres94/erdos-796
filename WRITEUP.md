# Erdős #796: exact values of g₃(n) beyond n = 91, with checkable upper bounds

g₃(n) is the largest size of a set A ⊆ {1, …, n} in which every integer m has at most two
representations m = a·b with a < b and a, b ∈ A (Formal Conjectures `ErdosProblems/796.lean`,
`g 3 n`; OEIS A401834).

## 1. Claim

**New exact values: g₃(n) for 92 ≤ n ≤ 109** (table in §5).

They come from a recomputation of every value from n = 1. For each n we give:
- **Lower bound:** an explicit set, checked against the definition by
  `code/verify_witnesses.py` (14 lines of plain Python).
- **Upper bound:** a proof that a set one larger does not exist.
  - Every n: an OR-Tools CP-SAT optimality proof (maximisation, §3).
  - Every n that needs one (30 values; §4): also a DRAT proof of unsatisfiability, produced by
    kissat and checked by drat-trim. These need no trust in kissat, CP-SAT or our search code,
    only in the CNF generator (`code/gen_cnf2.py`, 76 lines). Its encoding was tested against the published
    values (OEIS) for every n ≤ 45, at both K = g₃(n) and K = g₃(n)+1 (`code/test_cnf_small.py`).

**Prior work.**
- OEIS A401834 (Manyama) lists n ≤ 65.
- Jude Wallis's repository `EconLearn/erdos796-gk` goes to n ≤ 80.
- Aleznox (row gwuwr5) gives 81–90, and David Balsa (row nyb76w, 28 Dec 2026) gives
  g₃(91) = 67.
- In that last review the referee's own CP-SAT run "found neither a set of 68 nor a proof that
  none exists within one hour" at n = 92.

Our values agree with all of these. The new part is n = 92 to 109, plus solver-independent
certificates for the upper bounds.

No asymptotic statement is claimed. The asymptotic question of #796 is not touched.

## 2. Two reductions (both elementary)

The block structure below is the one Nicolas Fernando Martini uses for #425 (his smooth-core /
big-prime decomposition, rolottr/erdos-425-exact-f2-n110, 25 Dec 2026), and that we used there
too (alextorres94/erdos-425). Lemma 1 is its form for "at most two representations".

Write s = ⌊√n⌋. For a prime p > s put m_p = ⌊n/p⌋ (so m_p ≤ s), and call
B_p = {p·u : 1 ≤ u ≤ m_p} the **block** of p. Two blocks are disjoint, because the product of
two primes above √n exceeds n. For A ⊆ [n] put S_p = {u : pu ∈ A}.

**Lemma 1 (where a product's representations live).** Let m = ab with a < b in A.
- If p² | m for a block prime p, then every representation of m has both factors in B_p.
- If p ∥ m, then every representation has exactly one factor in B_p.

So if |S_p| ≤ 2, no integer whose representations involve B_p can have three of them: in the
first case, the representations are pairs inside S_p; in the second, the B_p-factor pu
determines the other factor.

*Proof.* A factor has at most one prime above √n, and to the first power only. ∎

**Lemma A (free elements).** If m_p ≤ 2 and A is valid, then A ∪ B_p is valid.
So g₃(n) is attained by a set containing every block with m_p ≤ 2, that is, p and (if 2p ≤ n)
2p for every prime p with p > n/3 and p > √n. The condition p > √n makes p a block prime; it
follows from p > n/3 when n ≥ 9, and the code tests it explicitly.

*Proof.* Take an integer m with three representations in A ∪ B_p. They are not all in A, so one
involves B_p. By Lemma 1 all of them do, and since |B_p| ≤ 2 there are at most two. ∎

**Lemma B (symmetry, WLOG).** If some valid A has |A| ≥ K, then some valid A′ with |A′| ≥ K
also satisfies:
- (i) every block with m_p ≥ 3 has |S_p| ≥ 3 or S_p = {1, 2};
- (ii) blocks with the same m_p have their sets S_p in lexicographic order.

*Proof.*
- (i) Lemma 1 shows a block with |S_p| ≤ 2 creates no triple representation, whatever S_p is.
  So S_p can be replaced by {1, 2} without losing validity, and without losing size.
- (ii) For m_p = m_q, the map pu ↔ qu (u ≤ m_p), with everything else fixed, preserves
  products up to the swap p ↔ q in the factorisation. So it sends valid sets to valid sets. ∎

**Lemma C (cuts from smaller n).** For every valid A ⊆ [n]:
- |A ∩ [k]| ≤ g₃(k) for every k < n, because a subset of a valid set is valid;
- |A ∩ dℤ| ≤ g₃(⌊n/d⌋) for every d ≥ 2, because (da)(db) = d²ab, so d·S is valid exactly
  when S is.

Also g₃(n−1) ≤ g₃(n) ≤ g₃(n−1) + 1, since removing n loses at most one element.

## 3. The CP-SAT computation (`code/run_seq.py`, `code/run_seq2.py`, `code/cuts.py`)

For every n in increasing order, CP-SAT **maximises** |A|. The model has:
- a variable x_i for each i ≤ n;
- for every m with at least three representations, a constraint that at most two of its pairs
  are both in A;
- Lemma A, as fixed variables;
- the Lemma C cuts, using only our own values for smaller n.

Maximisation is much faster than asking whether a set of size K exists:
- at n = 84, 15 s against 494 s;
- at n = 92 the decision form ran for over an hour without an answer (as in the earlier
  review), while maximisation proves g₃(92) = 67 in 56 s.

Values n ≤ 87 were computed in the decision form (`code/run_seq.py`: at each n, is there a set of
size g₃(n−1)+1?). From n = 88 on we used maximisation (`code/run_seq2.py`). Every value n ≤ 91
matches the published tables.

## 4. DRAT certificates (`code/gen_cnf2.py`, `code/certify_chain.py`)

At a jump (g₃(n) = g₃(n−1)+1), the upper bound follows from n − 1. At every other n, we prove
"no valid A ⊆ [n] with |A| ≥ g₃(n)+1" by a CNF with these clauses:
- for each m with ≥ 3 representations, every 3 of them → one 6-literal clause;
- the units of Lemma A;
- Lemma B (i)–(ii);
- one prefix counter c[k][j] ⇔ "at least j of x₁…x_k". It asserts c[n][K] and ¬c[k][g₃(k)+1]
  for k < n (Lemma C, prefix part).

The prefix bounds used at n are certified earlier in the chain, at smaller n, so the chain is
well founded. By Lemmas A–C, a valid set of size K gives a satisfying assignment, so UNSAT
proves g₃(n) < K.

kissat writes a binary DRAT proof and drat-trim checks it. The per-n log is
`data/cert_chain.log`: CNF SHA-256 prefix, kissat status, solve time, proof size, drat-trim
verdict and check time.

**Cubes (n = 92, 100, 104, 105, 108).** At these n a single kissat run writes proofs of several GB
that take hours to check. There we split the same CNF into 2^k cubes, on the k elements that
occur most often in the 6-literal clauses (k = 4 to 6), by adding k unit clauses. Each cube is
certified separately (`code/cube_certify.py`, log `data/cube_cert.log`). The 2^k sign patterns
cover every assignment, so the CNF is UNSAT once every cube is. At n = 108 the six hardest cubes
are split once more, on the next 3 elements, into 8 sub-cubes each (`code/refine.py`).

**Checking the logs.** `code/check_log.py N` regenerates every CNF (and every cube) from
`data/seq.jsonl`. It then confirms that the logs hold a drat-trim `s VERIFIED` line for each
SHA-256 prefix.

**LRAT proofs (added at the referee's request).** LRAT proofs are published for:
- n = 92, all 16 cubes (31 Dec 2026), in
  [alextorres94/erdos-796-lrat](https://github.com/alextorres94/erdos-796-lrat);
- n = 99, the whole CNF (31 Dec 2026), in the same repository;
- n = 100, all 16 cubes (1 Jan 2027), in the same repository;
- n = 104, all 32 cubes (2 Jan 2027), in
  [alextorres94/erdos-796-lrat-104](https://github.com/alextorres94/erdos-796-lrat-104);
- n = 105, all 32 cubes (2 Jan 2027): c105_000 to c105_022 in
  [alextorres94/erdos-796-lrat-105a](https://github.com/alextorres94/erdos-796-lrat-105a),
  c105_023 to c105_031 in
  [alextorres94/erdos-796-lrat-105b](https://github.com/alextorres94/erdos-796-lrat-105b).

They can be checked with cake_lpr without solving again. Each was made from a fresh kissat DRAT
proof by drat-trim `-L`, and all 97 report `s VERIFIED`. The CNFs are the ones logged here, with
the same SHA-256 prefixes. In total the proofs are 88.2 GB uncompressed and 20.2 GB
xz-compressed (xz -6 up to n = 104, xz -1 from n = 105 on). The referee checked n = 92, 99 and
100 with cake_lpr on 1 Jan 2027, and n = 104 on 2 Jan 2027. n = 108 is still to come.

<!--CERT-->
| n | K (shown impossible) | proof | kissat | drat-trim | proof size |
|---|---|---|---|---|---|
| 12 | 12 | whole CNF | 0 s | 0 s | 0 MB |
| 18 | 17 | whole CNF | 0 s | 0 s | 0 MB |
| 20 | 18 | whole CNF | 0 s | 0 s | 0 MB |
| 28 | 25 | whole CNF | 0 s | 0 s | 0 MB |
| 30 | 26 | whole CNF | 0 s | 0 s | 0 MB |
| 32 | 27 | whole CNF | 0 s | 0 s | 0 MB |
| 36 | 30 | whole CNF | 0 s | 0 s | 0 MB |
| 40 | 33 | whole CNF | 0 s | 0 s | 0 MB |
| 44 | 36 | whole CNF | 0 s | 0 s | 0 MB |
| 45 | 36 | whole CNF | 0 s | 0 s | 0 MB |
| 50 | 40 | whole CNF | 0 s | 0 s | 0 MB |
| 52 | 41 | whole CNF | 0 s | 0 s | 1 MB |
| 56 | 44 | whole CNF | 1 s | 1 s | 1 MB |
| 60 | 47 | whole CNF | 0 s | 1 s | 1 MB |
| 63 | 49 | whole CNF | 2 s | 3 s | 3 MB |
| 66 | 51 | whole CNF | 2 s | 3 s | 4 MB |
| 68 | 52 | whole CNF | 13 s | 26 s | 21 MB |
| 72 | 55 | whole CNF | 4 s | 7 s | 7 MB |
| 76 | 58 | whole CNF | 19 s | 34 s | 27 MB |
| 77 | 58 | whole CNF | 98 s | 283 s | 121 MB |
| 80 | 60 | whole CNF | 57 s | 150 s | 72 MB |
| 84 | 63 | whole CNF | 115 s | 306 s | 126 MB |
| 88 | 66 | whole CNF | 384 s | 1126 s | 333 MB |
| 90 | 67 | whole CNF | 544 s | 1895 s | 560 MB |
| 92 | 68 | 16 cubes, 16 proofs | 2694 s | 3619 s | 2350 MB |
| 99 | 74 | whole CNF | 1370 s | 4398 s | 1042 MB |
| 100 | 74 | 16 cubes, 16 proofs | 3893 s | 5808 s | 3934 MB |
| 104 | 77 | 32 cubes, 32 proofs | 7004 s | 9605 s | 6863 MB |
| 105 | 77 | 32 cubes, 32 proofs | 12974 s | 19206 s | 12400 MB |
| 108 | 79 | 64 cubes (6 split again), 106 proofs | 38764 s | 57471 s | 35114 MB |

30 instances; total 18.9 h of solving and 28.9 h of checking, one core each.
Non-jump n <= 109: 30. All certified.
<!--/CERT-->

## 5. Values

All values, n = 1, 2, …, 109:

1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11, 12, 13, 14, 15, 16, 16, 17, 17, 18, 19, 20, 21, 22, 23, 24, 24, 25, 25, 26, 26, 27, 28, 29, 29, 30, 31, 32, 32, 33, 34, 35, 35, 35, 36, 37, 38, 39, 39, 40, 40, 41, 42, 43, 43, 44, 45, 46, 46, 47, 48, 48, 49, 50, 50, 51, 51, 52, 53, 54, 54, 55, 56, 57, 57, 57, 58, 59, 59, 60, 61, 62, 62, 63, 64, 65, 65, 66, 66, 67, 67, 68, 69, 70, 71, 72, 73, 73, 73, 74, 75, 76, 76, 76, 77, 78, 78, 79

n = 88 to 109 in detail (the first four are known; CP-SAT times are wall-clock on 4 threads):

| n | g₃(n) | upper bound from | CP-SAT time | status |
|---|---|---|---|---|
| 88 | 65 | no set of 66 | 34.0 s | known |
| 89 | 66 | jump: g₃(n−1) + 1 | 0.1 s | known |
| 90 | 66 | no set of 67 | 17.8 s | known |
| 91 | 67 | jump: g₃(n−1) + 1 | 0.1 s | known |
| 92 | 67 | no set of 68 | 55.5 s | **new** |
| 93 | 68 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 94 | 69 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 95 | 70 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 96 | 71 | jump: g₃(n−1) + 1 | 0.3 s | **new** |
| 97 | 72 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 98 | 73 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 99 | 73 | no set of 74 | 56.8 s | **new** |
| 100 | 73 | no set of 74 | 270.6 s | **new** |
| 101 | 74 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 102 | 75 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 103 | 76 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 104 | 76 | no set of 77 | 104.0 s | **new** |
| 105 | 76 | no set of 77 | 362.2 s | **new** |
| 106 | 77 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 107 | 78 | jump: g₃(n−1) + 1 | 0.1 s | **new** |
| 108 | 78 | no set of 79 | 1604.6 s | **new** |
| 109 | 79 | jump: g₃(n−1) + 1 | 0.1 s | **new** |

For n = 110, CP-SAT found a set of 79 but did not close the gap to 80 in 4 hours, so g₃(110) ∈ {79, 80}.

## 6. Reproduction

Needs Python 3, OR-Tools (`pip install ortools`), kissat 4.0.5 (github.com/arminbiere/kissat) and
drat-trim (github.com/marijnheule/drat-trim), placed at `tools/kissat/build/kissat` and
`tools/drat-trim/drat-trim`.

```
pip install ortools
python3 code/verify_witnesses.py              # every lower bound, from the definition
python3 code/run_seq2.py N 14400               # CP-SAT, continues data/seq.jsonl
python3 code/certify_chain.py 91               # DRAT, whole CNFs, non-jump n <= 90
python3 code/certify_chain.py 99 99            # ... and n = 99
python3 code/cube_certify.py 92:4 100:4 104:5 105:5 -P 4   # cubes
python3 code/refine.py 108 6 47,55,59,61,62,63 3 -P 4      # n = 108, six cubes split again
python3 code/check_log.py 109                  # every non-jump n has a verified certificate
python3 code/test_cnf_small.py                 # CNF encoding vs. the values, n <= 45
python3 code/gen_cnf2.py 92 68 U.json > f.cnf  # a single instance
```

## 7. Limits

- The CP-SAT upper bounds are solver-trusted.
- The DRAT certificates cover every n ≤ 109 that needs one. They rely on the correctness of
  `gen_cnf2.py` and of Lemmas A–C, which are short and elementary.
- Nothing here concerns the asymptotics of g₃.

*Revision, 31 Dec 2026 (after the review of row qp040q).* §2, Lemma A: the gloss now states both
conditions, p > n/3 and p > √n; the code (`code/reduced.py`, `structure`) already used both. §4:
added the paragraph on the LRAT proofs for n = 92 and n = 99. No value or certificate changed.

*Revision, 1 Jan 2027.* §4: LRAT proofs for the 16 cubes of n = 100 added to erdos-796-lrat; the
paragraph above now lists all three stages. No value or certificate changed.

*Revision, 2 Jan 2027.* §4: LRAT proofs for the 32 cubes of n = 104 added, in a second repository
(erdos-796-lrat-104); later the same day, LRAT proofs for the 32 cubes of n = 105, in two
repositories (erdos-796-lrat-105a and -105b). No value or certificate changed.
