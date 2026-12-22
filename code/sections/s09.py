"""Section 9: Stacks, Queues, Deques and Ring Buffers (listings from the guide)."""
def balanced(text):
    match = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in match:
            if not stack or stack.pop() != match[ch]:
                return False
    return not stack                      # anything left was never closed

print([balanced(t) for t in ("f(a[1], {2})", "(]", "((", ")")])

class RingBuffer:
    def __init__(self, capacity):
        self.slots, self.head, self.count = [None] * capacity, 0, 0

    def push(self, x):
        if self.count == len(self.slots):
            raise OverflowError("full")
        self.slots[(self.head + self.count) % len(self.slots)] = x
        self.count += 1

    def pop(self):
        if self.count == 0:
            raise IndexError("empty")
        x = self.slots[self.head]
        self.slots[self.head] = None          # let go of the reference
        self.head = (self.head + 1) % len(self.slots)
        self.count -= 1
        return x

q = RingBuffer(4)
for x in "abcd":
    q.push(x)
q.pop(), q.pop()
q.push("e")
print(q.slots, "front is slot", q.head)
