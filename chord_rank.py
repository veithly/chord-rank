"""Random access to the noncrossing diagrams of an ordered compatibility graph."""


def _index(value, n):
    if type(value) is not int or not 0 <= value < n:
        raise ValueError("vertex outside graph")
    return value


class ChordRank:
    """Rank and unrank by exact number of singletons, without enumeration.

    A diagram is encoded by a mate tuple. An edge is an allowed unordered
    pair. A singleton at a vertex is represented by its self-loop.
    """

    def __init__(self, size, edges):
        if type(size) is not int or size < 0:
            raise ValueError("size must be a nonnegative integer")
        self.size = size
        rows = [set() for _ in range(size)]
        for x, y in edges:
            a, b = sorted((_index(x, size), _index(y, size)))
            rows[a].add(b)
        self._rows = tuple(tuple(sorted(row)) for row in rows)
        ways = {(i, i): {0: 1} for i in range(size+1)}
        self._ways = ways
        for span in range(1, size+1):
            for left in range(size-span+1):
                right = left+span
                row = ways[left, right] = {}
                for _, _, _, total, width in self._branches(left, right):
                    row[total] = row.get(total, 0) + width

    def _branches(self, left, right):
        """Yield (mate, inside singles, suffix singles, total, block size)."""
        for k in self._rows[left]:
            if k >= right:
                break
            inside = self._ways[min(left+1, k), k]
            after = self._ways[k+1, right]
            for i in sorted(inside):
                for j in sorted(after):
                    yield k, i, j, i+j+(k == left), inside[i]*after[j]

    @property
    def counts(self):
        """Dictionary of nonempty singleton-count strata."""
        return dict(self._ways[0, self.size])

    def unrank(self, singles, index):
        """Return the mate tuple in a stratum at zero-based rank index."""
        if (type(singles) is not int or type(index) is not int or
                not 0 <= index < self._ways[0, self.size].get(singles, 0)):
            raise IndexError("rank outside stratum")
        mates = list(range(self.size))
        stack = [(0, self.size, singles, index)]
        while stack:
            left, right, count, r = stack.pop()
            if left == right:
                continue
            for k, i, j, total, width in self._branches(left, right):
                if total != count:
                    continue
                if r >= width:
                    r -= width
                    continue
                mates[left], mates[k] = k, left
                u, v = divmod(r, self._ways[k+1, right][j])
                stack.append((k+1, right, j, v))
                if k > left:
                    stack.append((left+1, k, i, u))
                break
        return tuple(mates)

    def rank(self, mates):
        """Validate a diagram and return (singleton count, zero-based rank)."""
        mates = tuple(mates)
        n = self.size
        if len(mates) != n:
            raise ValueError("wrong number of vertices")
        for x, y in enumerate(mates):
            if mates[_index(y, n)] != x:
                raise ValueError("not an involution")
        stack = [(0, n, False)]
        out = {}
        while stack:
            left, right, done = stack.pop()
            if left == right:
                out[left, right] = (0, 0)
                continue
            k = mates[left]
            if not left <= k < right or k not in self._rows[left]:
                raise ValueError("crossing or disallowed pair")
            start = min(left+1, k)
            if not done:
                stack.extend(((left, right, True), (start, k, False),
                              (k+1, right, False)))
                continue
            a, u = out[start, k]
            b, v = out[k+1, right]
            count = a+b+(k == left)
            r = u*self._ways[k+1, right][b]+v
            for other, i, j, total, width in self._branches(left, right):
                if (other, i, j) == (k, a, b):
                    break
                if total == count:
                    r += width
            out[left, right] = count, r
        return out[0, n]
