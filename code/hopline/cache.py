"""A least-recently-used cache: a dict to find entries, a linked list to order them."""


class _Node:
    __slots__ = ("key", "value", "prev", "next")


class LRU:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self.nodes = {}
        self.end = _Node()                            # sentinel: next = newest, prev = oldest
        self.end.prev = self.end.next = self.end
        self.hits = self.misses = 0

    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _push_newest(self, node):
        node.prev, node.next = self.end, self.end.next
        node.prev.next = node.next.prev = node

    def get(self, key, make):
        """The cached value for key, or make() stored and returned."""
        node = self.nodes.get(key)
        if node is not None:
            self.hits += 1
            self._unlink(node)
            self._push_newest(node)
            return node.value
        self.misses += 1
        value = make()
        if len(self.nodes) >= self.capacity:
            oldest = self.end.prev
            self._unlink(oldest)
            del self.nodes[oldest.key]
        node = _Node()
        node.key, node.value = key, value
        self.nodes[key] = node
        self._push_newest(node)
        return value

    def clear(self):
        self.nodes.clear()
        self.end.prev = self.end.next = self.end
