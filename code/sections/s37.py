"""Section 37: Problems Nobody Can Solve Quickly (listings from the guide)."""
import random
from itertools import pairwise, permutations
from math import dist

def length(tour):
    return sum(dist(a, b) for a, b in pairwise(tour + tour[:1]))

def nearest_first(points):
    left, tour = set(points[1:]), [points[0]]
    while left:
        tour.append(min(left, key=lambda p: (dist(tour[-1], p), p)))
        left.remove(tour[-1])
    return tour

def two_opt(tour):
    improved = True
    while improved:
        improved = False
        for i in range(1, len(tour) - 1):
            for j in range(i + 1, len(tour)):
                new = tour[:i] + tour[i:j + 1][::-1] + tour[j + 1:]
                if length(new) < length(tour) - 1e-9:
                    tour, improved = new, True
    return tour

rng = random.Random(12)
points = [(rng.randrange(100), rng.randrange(100)) for _ in range(9)]
greedy = nearest_first(points)
exact = min(length([points[0], *rest]) for rest in permutations(points[1:]))
print(f"nearest first {length(greedy):.1f}, with 2-opt {length(two_opt(greedy)):.1f}, "
      f"best possible {exact:.1f}")
