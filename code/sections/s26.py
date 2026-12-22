"""Section 26: Graphs: Order, Cycles and Negative Weights (listings from the guide)."""
from collections import deque

def topo_order(needs):
    """needs[x] = things x depends on. Returns (order, stuck)."""
    waiting = {x: set(ds) for x, ds in needs.items()}
    for ds in needs.values():
        for d in ds:
            waiting.setdefault(d, set())
    unlocks = {x: [] for x in waiting}
    for x, ds in waiting.items():
        for d in ds:
            unlocks[d].append(x)
    ready = deque(sorted(x for x, ds in waiting.items() if not ds))
    order = []
    while ready:
        d = ready.popleft()
        order.append(d)
        for x in sorted(unlocks[d]):
            waiting[x].remove(d)
            if not waiting[x]:
                ready.append(x)
    return order, sorted(set(waiting) - set(order))

print(topo_order({"serve": ["plate"], "plate": ["pasta", "sauce"],
                  "pasta": ["boil"], "sauce": ["chop"]}))
print(topo_order({"a": ["b"], "b": ["c"], "c": ["b"]}))

from math import inf

def bellman_ford(n, edges, source):
    dist = [inf] * n
    dist[source] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v], changed = dist[u] + w, True
        if not changed:
            return dist
    if any(dist[u] + w < dist[v] for u, v, w in edges):
        raise ValueError("a loop with negative total cost is reachable")
    return dist

print(bellman_ford(4, [(0, 1, 4), (0, 2, 5), (2, 1, -3), (1, 3, 2)], 0))
