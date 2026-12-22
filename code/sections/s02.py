"""Section 2: Your Lab: Python, a Timer and a Little C (listings from the guide)."""
from time import perf_counter

def best(f, repeat=5, min_time=0.02):
    """Fastest observed time for one call of f(), in seconds."""
    n = 1
    while True:
        t = perf_counter()
        for _ in range(n):
            f()
        t = perf_counter() - t
        if t >= min_time:
            break
        n *= 2
    fastest = t / n
    for _ in range(repeat - 1):
        t = perf_counter()
        for _ in range(n):
            f()
        fastest = min(fastest, (perf_counter() - t) / n)
    return fastest

xs = list(range(100_000))
s = set(xs)
print(f"list: {best(lambda: -1 in xs) * 1e6:8.3f} us")
print(f"set:  {best(lambda: -1 in s) * 1e6:8.3f} us")
