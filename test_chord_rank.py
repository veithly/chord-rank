import math
import random
import unittest
from collections import defaultdict
from itertools import permutations

from chord_rank import ChordRank


def brute(n, edges):
    edges = set(edges)
    result = defaultdict(set)
    for p in permutations(range(n)):
        if any(p[y] != x or (min(x, y), max(x, y)) not in edges for x, y in enumerate(p)):
            continue
        if any(p[z] >= y for x, y in enumerate(p) for z in range(x+1, y)):
            continue
        result[sum(i == v for i, v in enumerate(p))].add(p)
    return result


class Tests(unittest.TestCase):
    def test_complete(self):
        for n in range(21):
            c = ChordRank(n, ((i,j) for i in range(n) for j in range(i,n)))
            for m in range(n+1):
                k = (n-m)//2
                want = 0 if (n-m)%2 else math.comb(n,m)*math.comb(2*k,k)//(k+1)
                self.assertEqual(c.counts.get(m,0),want)
                if want:
                    for r in (0, want//2, want-1):
                        self.assertEqual(c.rank(c.unrank(m,r)),(m,r))

    def test_exhaustive_small(self):
        for n in range(5):
            all_edges = [(i,j) for i in range(n) for j in range(i,n)]
            for mask in range(2**len(all_edges)):
                edges = [e for j,e in enumerate(all_edges) if (mask>>j) & 1]
                self.compare(n,edges)

    def compare(self,n,edges):
        c = ChordRank(n,edges)
        want = brute(n,edges)
        self.assertEqual(c.counts,{m: len(layer) for m,layer in want.items()})
        for m,layer in want.items():
            self.assertEqual({c.unrank(m,r) for r in range(len(layer))},layer)
            for p in layer:
                self.assertEqual(c.unrank(*c.rank(p)),p)

    def test_random(self):
        rng = random.Random(195)
        for _ in range(140):
            n = rng.randrange(5,8)
            self.compare(n,[(i,j) for i in range(n) for j in range(i,n) if rng.randrange(3)])

    def test_zero(self):
        c = ChordRank(0,[])
        self.assertEqual(c.rank(()),(0,0))
        self.assertEqual(c.unrank(0,0),())
        self.assertEqual(ChordRank(3,[]).counts,{})

    def test_duplicates(self):
        c = ChordRank(2, [(1,0),(0,1),(1,0)])
        self.assertEqual(c.counts,{0:1})
        c.counts.clear()
        self.assertEqual(c.rank([1,0]),(0,0))

    def test_invalid(self):
        for args in ((-1,[]),(False,[]),(1,[(0,1)]),(1,[(0.0,0)])):
            with self.assertRaises(ValueError):
                ChordRank(*args)
        c = ChordRank(4,[(0,2),(1,3)])
        for p in ((2,3,0,1),(1,0,3,2),(0,1,2,3),(1,),(-1,1,2,3),(1,2,0,3)):
            with self.assertRaises(ValueError):
                c.rank(p)
        for args in ((0,0),(2,-1),(-1,1),(True,0)):
            with self.assertRaises(IndexError):
                c.unrank(*args)


if __name__ == '__main__':
    unittest.main()
