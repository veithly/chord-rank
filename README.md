# Chord Rank

Count, rank and unrank noncrossing pairings on a finite ordered set with
an arbitrary compatibility graph. A loop permits its vertex to stay alone.
All counts and ranks are exact integers. No dependencies outside Python 3.9+.

Save `chord_rank.py` next to your code. The vertices are numbered from zero;
pairs are unordered. Duplicate edges have no effect.

```pycon
>>> from chord_rank import ChordRank
>>> graph = ChordRank(4, ((i, j) for i in range(4) for j in range(i, 4)))
>>> sorted(graph.counts.items())
[(0, 2), (2, 6), (4, 1)]
>>> graph.unrank(0, 1)
(3, 2, 1, 0)
>>> graph.rank((1, 0, 2, 3))
(2, 3)

```

To sample uniformly in a stratum, choose an index uniformly from
`range(graph.counts[singletons])` and call `unrank`. A missing key means the
stratum is empty. Invalid diagrams raise `ValueError`; invalid ranks raise
`IndexError`. The empty diagram has rank zero in the zero-singleton stratum.

## How it works

Splitting an interval at its leftmost vertex's mate gives two independent
subintervals. For a loop only the suffix remains. The coefficient of degree
s in the interval's count polynomial is the number of diagrams with exactly
s singletons. An interval contributes one product of smaller polynomials
per allowed mate. Within a stratum, outcomes are ordered by that mate, then
by the number of singletons inside the chord, then by interior rank and
suffix rank, with the suffix varying fastest.

Precomputation uses O(n³) count slots and O(n⁵) integer arithmetic in the
dense worst case, ignoring bit costs. This is intended for moderate sizes.
Rank and unrank use explicit stacks rather than recursive calls.

Run `python -B -m unittest` and `python -B -m doctest README.md`.
