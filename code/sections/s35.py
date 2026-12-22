"""Section 35: Useful Lies: Randomness and Approximate Structures (listings from the guide)."""
import hashlib
from math import ceil, log

class Bloom:
    def __init__(self, expected, error):
        self.m = ceil(-expected * log(error) / log(2) ** 2)      # bits
        self.k = max(1, round(self.m / expected * log(2)))       # hashes per item
        self.bits = bytearray(self.m // 8 + 1)

    def _spots(self, item):
        h = hashlib.blake2b(item.encode(), digest_size=16).digest()
        a, b = int.from_bytes(h[:8]), int.from_bytes(h[8:]) | 1
        return ((a + i * b) % self.m for i in range(self.k))     # k hashes from 2

    def add(self, item):
        for s in self._spots(item):
            self.bits[s // 8] |= 1 << s % 8

    def __contains__(self, item):
        return all(self.bits[s // 8] >> s % 8 & 1 for s in self._spots(item))

seen = Bloom(100_000, 0.01)
for i in range(100_000):
    seen.add(f"user{i}")
missed = sum(f"user{i}" not in seen for i in range(100_000))
false_alarms = sum(f"guest{i}" in seen for i in range(100_000))
print(f"{len(seen.bits) // 1000} KB, {seen.k} hashes, "
      f"missed {missed}, false alarms {false_alarms / 100_000:.2%}")

def hll_estimate(items, p=12):
    m = 1 << p                                      # number of groups
    longest = [0] * m
    for item in items:
        h = int.from_bytes(hashlib.blake2b(item.encode(), digest_size=8).digest())
        group, rest = h >> (64 - p), h & ((1 << (64 - p)) - 1)
        zeros = (64 - p) - rest.bit_length()
        longest[group] = max(longest[group], zeros + 1)
    return 0.7213 / (1 + 1.079 / m) * m * m / sum(2.0 ** -r for r in longest)

visits = (f"user{i % 300_000}" for i in range(900_000))    # everyone visits 3 times
guess = hll_estimate(visits)
print(f"about {guess:,.0f} distinct, off by {abs(guess - 300_000) / 300_000:.1%}")
