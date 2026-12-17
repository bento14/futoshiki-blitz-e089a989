# Variant gate (eval-frameworks: sliced datasets, head-to-head)

Datasets, sliced by difficulty rather than aggregate-only:
- public: 41 puzzles (ex1 + ex2-edges + p1-practice)
- gen36: 36 generated minimal-clue puzzles, mixed 5×5–8×8
- gen-hard40: 40 generated minimal-clue puzzles, dense-inequality
  7×7/8×8 weighted (initial inequality pool up to 80 neighbour pairs)

Generated puzzles mimic the stated hidden generator: random Latin
square, inequalities read off neighbour pairs, givens added until
unique, then clues removed one at a time while uniqueness holds.

Best-of-reps in-process totals (ms) and search nodes:

| variant | public | gen36 | gen-hard40 |
|---|---|---|---|
| queue propagation + MRV (v1) | 36.6 / 3555 | 16.2 / 1241 | 101.5 / 11034 |
| + exact bound re-queue | 36.4 / 3555 | 15.9 / 1241 | 99.6 / 11034 |
| + degree tie-break | 34.5 / 2397 | 13.0 / 729 | 66.6 / 5726 |
| + hidden singles (all units) | 15.6 / 215 | 12.8 / 136 | 45.8 / 854 |
| hidden singles, dirty units only | 15.8 / 247* | 10.9 / 103 | 27.3 / 541 |
| dirty + naked pairs | 16.5 / 211 | 11.4 / 87 | 28.3 / 451 |
| dirty + values descending | 12.5 / 159 | 10.8 / 103 | 28.9 / 565 |
| dirty + inequality-bias value order | 14.0 / 207 | 11.4 / 117 | 28.0 / 574 |

*node count differs from the row above because degree-ordered MRV
scanning also changed tie-breaking.

Chosen: dirty-unit hidden singles + degree-ordered MRV scan +
exact bound re-queue + descending values. Naked pairs cut nodes but
lose on time in two of three slices; bias ordering loses to plain
descending on the practice slice (139 vs 174 nodes) and is neutral
elsewhere. Final main.py re-measured: gen36 10.0 ms, gen-hard40
27.1 ms, public examples byte-identical, 300-puzzle rule fuzz clean.
