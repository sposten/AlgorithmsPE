"""Section 10: Hash Tables: Finding Things Without Looking (listings from the guide)."""
EMPTY, GONE = object(), object()

class HashMap:
    def __init__(self):
        self.keys, self.vals = [EMPTY] * 8, [None] * 8
        self.live = self.used = 0              # used counts GONE markers too

    def _find(self, key):
        """(slot holding key, True) or (slot where it should go, False)."""
        mask = len(self.keys) - 1              # size is a power of 2, so & works like %
        i, spare = hash(key) & mask, None
        while True:
            k = self.keys[i]
            if k is EMPTY:
                return (i if spare is None else spare), False
            if k is GONE:
                spare = i if spare is None else spare
            elif k == key:
                return i, True
            i = (i + 1) & mask

    def __setitem__(self, key, val):
        i, found = self._find(key)
        if not found:
            self.live += 1
            self.used += self.keys[i] is EMPTY
        self.keys[i], self.vals[i] = key, val
        if 3 * self.used > 2 * len(self.keys):  # keep a third of the slots empty
            self._rebuild()

    def __getitem__(self, key):
        i, found = self._find(key)
        if not found:
            raise KeyError(key)
        return self.vals[i]

    def __delitem__(self, key):
        i, found = self._find(key)
        if not found:
            raise KeyError(key)
        self.keys[i], self.vals[i] = GONE, None
        self.live -= 1

    def _rebuild(self):
        old = [(k, v) for k, v in zip(self.keys, self.vals)
               if k is not EMPTY and k is not GONE]
        size = 8
        while size < 3 * len(old):
            size *= 2
        self.keys, self.vals = [EMPTY] * size, [None] * size
        self.live = self.used = 0
        for k, v in old:
            self[k] = v

m = HashMap()
for word in "the cat sat on the mat the end".split():
    try:
        m[word] += 1
    except KeyError:
        m[word] = 1
print(m["the"], m["cat"], m.live, len(m.keys))

from hypothesis import given, strategies as st

@given(st.lists(st.tuples(st.booleans(), st.integers(0, 40))))
def test_against_dict(steps):
    mine, real = HashMap(), {}
    for adding, key in steps:
        if adding:
            mine[key] = real[key] = len(real)
        elif key in real:
            del mine[key], real[key]
        assert mine.live == len(real)
        assert all(mine[k] == v for k, v in real.items())

test_against_dict()
