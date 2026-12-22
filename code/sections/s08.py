"""Section 8: Linked Lists (And Why They Usually Lose) (listings from the guide)."""
class Node:
    __slots__ = ("value", "prev", "next")

class Ring:
    def __init__(self):
        self.end = Node()
        self.end.prev = self.end.next = self.end      # empty: points at itself

    def push_front(self, value):
        node = Node()
        node.value, node.prev, node.next = value, self.end, self.end.next
        node.prev.next = node.next.prev = node
        return node                                   # the caller keeps this handle

    def unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def __iter__(self):
        node = self.end.next
        while node is not self.end:
            yield node.value
            node = node.next

ring = Ring()
handles = {name: ring.push_front(name) for name in "abcd"}
ring.unlink(handles["b"])                             # O(1): no searching
print(list(ring))
