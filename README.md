# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bento14/futoshiki-blitz-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bento14/futoshiki-blitz-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty
`u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989`.

`main.py` (Python 3.13, standard library only) reads the batch from
`/input/<id>.in` and writes each solved grid to `/output/<id>.out`,
in input order. Each puzzle is an N×N Futoshiki (4 ≤ N ≤ 8): fill
1..N once per row and column, keep the givens, satisfy every
inequality.

Speed: cell domains are bitmasks. Propagation is queue-driven — a
singleton leaves its row and column, and each inequality `a < b`
trims `a` below `b`'s largest value and `b` above `a`'s smallest;
a peer removal re-queues the peer only when it creates a singleton
or moves a bound. Hidden singles (a value fitting in exactly one
cell of a row or column) are assigned, re-checking only units whose
cells changed. Branching is MRV with inequality-degree tie-break,
values largest first. Hidden singles cut search nodes roughly
tenfold on minimal-clue puzzles (practice batch: 215 → 139 nodes
with the value order, against 3,555 for plain queue propagation
over all 41 public puzzles).

Verified locally: byte-identical output on all three public
examples, exact solutions on 76 generated minimal-clue puzzles
(5×5–8×8, including dense-inequality 8×8), and 300 randomized
fuzz puzzles checked against every rule.
