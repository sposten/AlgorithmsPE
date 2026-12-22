"""Section 34: Change the Algorithm, Not the Code (listings from the guide)."""
from collections import deque
from math import inf
from hopline.city import make_city

def spread(city, start, take):
    best, waiting, processed = [inf] * len(city.names), deque([start]), 0
    best[start] = 0
    while waiting:
        u = take(waiting)
        processed += 1
        for v, secs in city.walks[u]:
            if best[u] + secs < best[v]:
                best[v] = best[u] + secs
                if v not in waiting:
                    waiting.append(v)
    return processed

small = make_city(width=16, height=12, n_lines=2)
print("queue:", spread(small, 0, deque.popleft))
print("stack:", spread(small, 0, deque.pop))
