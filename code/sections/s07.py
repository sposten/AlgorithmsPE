"""Section 7: Arrays and Dynamic Arrays (listings from the guide)."""
class DynArray:
    def __init__(self, grow):
        self.grow, self.slots, self.size, self.copies = grow, [None], 0, 0

    def append(self, x):
        if self.size == len(self.slots):
            bigger = [None] * self.grow(len(self.slots))
            for i in range(self.size):
                bigger[i] = self.slots[i]
            self.copies += self.size
            self.slots = bigger
        self.slots[self.size] = x
        self.size += 1

for n in (1_000, 2_000, 4_000):
    plus10, double = DynArray(lambda c: c + 10), DynArray(lambda c: 2 * c)
    for i in range(n):
        plus10.append(i)
        double.append(i)
    print(f"n={n}: +10 slots {plus10.copies:7} copies   doubling {double.copies:5} copies")
