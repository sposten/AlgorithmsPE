"""Section 19: The Sort You'll Actually Use (listings from the guide)."""
people = [("Priya", 31), ("Alex", 24), ("Jordan", 31), ("Mei", 24)]
print(sorted(people, key=lambda p: p[1]))
print(sorted(people, key=lambda p: (-p[1], p[0])))     # oldest first, then by name

rows = sorted(people, key=lambda p: p[0])               # by name...
rows.sort(key=lambda p: p[1], reverse=True)             # ...then by age, descending
print([name for name, _ in rows])

def radix_sort(xs):
    """Non-negative integers, one byte at a time."""
    shift, top = 0, max(xs, default=0)
    while top >> shift:
        buckets = [[] for _ in range(256)]
        for x in xs:
            buckets[(x >> shift) & 255].append(x)       # appending keeps it stable
        xs = [x for b in buckets for x in b]
        shift += 8
    return xs

print(radix_sort([70_000, 3, 512, 258, 3, 99]))
