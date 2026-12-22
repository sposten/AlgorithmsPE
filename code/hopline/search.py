"""Search-as-you-type over place names, plus typo repair and nearest stop."""
import heapq
from bisect import bisect_left
from collections import defaultdict
from math import ceil, dist, inf

TOP = 5


def by_rank(place):
    return -place[1], place[0]                        # popular first, then A to Z


def search_scan(places, prefix):
    prefix = prefix.lower()
    hits = [p for p in places if p[0].lower().startswith(prefix)]
    return sorted(hits, key=by_rank)[:TOP]


class SortedIndex:
    """Sorted names and two binary searches; short prefixes answered in advance."""

    def __init__(self, places, short=2):
        self.rows = sorted((p[0].lower(), p) for p in places)
        self.keys = [r[0] for r in self.rows]
        self.short = short
        self.ready = {}
        for n in range(1, short + 1):
            for prefix in {k[:n] for k in self.keys}:
                self.ready[prefix] = self._look(prefix)

    def _look(self, prefix):
        lo = bisect_left(self.keys, prefix)
        hi = bisect_left(self.keys, prefix + "\U0010ffff")
        return heapq.nsmallest(TOP, (r[1] for r in self.rows[lo:hi]), key=by_rank)

    def search(self, prefix):
        prefix = prefix.lower()
        if 0 < len(prefix) <= self.short:
            return self.ready.get(prefix, [])
        return self._look(prefix)


class Trie:
    """One node per distinct prefix; each remembers its best TOP places."""

    def __init__(self, places):
        self.root = ({}, [])
        for p in sorted(places, key=by_rank):         # best first, so lists fill in order
            node = self.root
            for ch in p[0].lower():
                node = node[0].setdefault(ch, ({}, []))
                if len(node[1]) < TOP:
                    node[1].append(p)

    def search(self, prefix):
        node = self.root
        for ch in prefix.lower():
            node = node[0].get(ch)
            if node is None:
                return []
        return node[1]


def edits(a, b, limit):
    """Edit distance between a and b, or limit + 1 as soon as it must exceed limit."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        diag, row[0] = row[0], i
        for j, cb in enumerate(b, start=1):
            diag, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, diag + (ca != cb))
        if min(row) > limit:
            return limit + 1
    return min(row[-1], limit + 1)


class Speller:
    """Repair words against the small vocabulary that the names are made of."""

    def __init__(self, places):
        self.words = sorted({w for p in places for w in p[0].lower().split()})

    def fix(self, text, limit=2):
        out = []
        for word in text.lower().split():
            d, best = min((edits(word, w, limit), w) for w in self.words)
            out.append(best if d <= limit else word)
        return " ".join(out)


class Grid:
    """Buckets of points, one per square cell, for nearest-neighbor questions."""

    def __init__(self, points, cell=400.0):
        self.points, self.cell = points, cell
        self.buckets = defaultdict(list)
        for i, (x, y) in enumerate(points):
            self.buckets[int(x // cell), int(y // cell)].append(i)
        xs, ys = zip(*self.buckets)
        self.box = min(xs), max(xs), min(ys), max(ys)

    def nearest(self, x, y):
        cx, cy = int(x // self.cell), int(y // self.cell)
        x0, x1, y0, y1 = self.box
        last = max(abs(cx - x0), abs(cx - x1), abs(cy - y0), abs(cy - y1))
        best, winner = inf, None
        for ring in range(last + 1):
            if best <= (ring - 1) * self.cell:        # no farther ring can beat it
                break
            for i in range(cx - ring, cx + ring + 1):
                edge = abs(i - cx) == ring
                for j in range(cy - ring, cy + ring + 1) if edge else {cy - ring, cy + ring}:
                    for p in self.buckets.get((i, j), ()):
                        d = dist((x, y), self.points[p])
                        if (d, p) < (best, winner if winner is not None else -1):
                            best, winner = d, p
        return winner


def nearest_scan(points, x, y):
    return min(range(len(points)), key=lambda i: (dist((x, y), points[i]), i))
