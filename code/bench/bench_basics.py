"""Timings quoted in Parts 1 to 3. Run: python bench/bench_basics.py"""
import random
from bisect import bisect_left, insort
from collections import deque
import heapq

from timing import best, show


def row(*cells):
    print("  ".join(f"{c:>12}" for c in cells))


print("membership, item absent (list vs set)")
for n in (10, 1_000, 100_000):
    xs = list(range(n)); s = set(xs)
    row(n, show(best(lambda: -1 in xs)), show(best(lambda: -1 in s)))

print("doubling test: count pairs that sum to zero")
def pairs(xs):
    return sum(xs[i] + xs[j] == 0 for i in range(len(xs)) for j in range(i + 1, len(xs)))
for n in (500, 1000, 2000):
    xs = list(range(1, n + 1)); row(n, show(best(lambda: pairs(xs), repeat=5)))
print("doubling test: sorted() on random floats")
for n in (100_000, 200_000, 400_000):
    xs = [random.random() for _ in range(n)]; row(n, show(best(lambda: sorted(xs))))

print("queue: move one item front to back (list.pop(0) vs deque)")
for n in (1_000, 100_000, 1_000_000):
    xs, q = list(range(n)), deque(range(n))
    def a(): xs.append(xs.pop(0))
    def b(): q.append(q.popleft())
    row(n, show(best(a)), show(best(b)))

print("search a sorted list: scan vs bisect")
for n in (10, 1_000, 1_000_000):
    xs = list(range(n)); row(n, show(best(lambda: xs.index(n - 1))), show(best(lambda: bisect_left(xs, n - 1))))

print("insort into a sorted list")
for n in (1_000, 100_000, 1_000_000):
    xs = list(range(n))
    def f():
        insort(xs, 0); del xs[0]
    row(n, show(best(f)))

print("top 10 of 1,000,000: sorted vs nlargest")
xs = [random.random() for _ in range(1_000_000)]
row(show(best(lambda: sorted(xs)[-10:], repeat=3)), show(best(lambda: heapq.nlargest(10, xs), repeat=3)))
print("sorted(): random, already sorted, reversed (1,000,000 floats)")
up = sorted(xs); down = up[::-1]
row(*(show(best(lambda: sorted(v), repeat=3)) for v in (xs, up, down)))
