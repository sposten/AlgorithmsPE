"""Section 11: Hash Tables in the Real World (listings from the guide)."""
import random

def average_probes(load, size=1 << 14, seed=1):
    """Average slots examined when looking up a missing key, linear probing."""
    rng = random.Random(seed)
    full = [False] * size
    for _ in range(int(load * size)):
        i = rng.randrange(size)
        while full[i]:
            i = (i + 1) % size
        full[i] = True
    total = 0
    for start in range(size):
        i = start
        while full[i]:
            i = (i + 1) % size
        total += (i - start) % size + 1
    return total / size

for load in (0.25, 0.5, 0.67, 0.8, 0.9, 0.95):
    print(f"{load:4.0%} full: {average_probes(load):6.1f} probes")

def total_probes(keys, size=1 << 12):
    slots, probes = [None] * size, 0
    for k in keys:
        i = hash(k) % size
        while slots[i] is not None:
            i, probes = (i + 1) % size, probes + 1
        slots[i] = k
    return probes

rng = random.Random(1)
print("random keys:   ", total_probes(rng.sample(range(10**9), 2000)))
print("colliding keys:", total_probes([k << 12 for k in range(2000)]))
