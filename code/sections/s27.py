"""Section 27: A\*, Spanning Trees and Flow (listings from the guide)."""
import heapq

def grid_search(grid, start, goal, guess):
    """Fewest steps from start to goal, plus how many cells were expanded."""
    cost, heap, expanded = {start: 0}, [(guess(start, goal), 0, start)], 0
    while heap:
        _, g, (r, c) = heapq.heappop(heap)
        if g > cost[r, c]:
            continue                                  # stale entry
        expanded += 1
        if (r, c) == goal:
            return g, expanded
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#"
                    and g + 1 < cost.get((nr, nc), float("inf"))):
                cost[nr, nc] = g + 1
                heapq.heappush(heap, (g + 1 + guess((nr, nc), goal), g + 1, (nr, nc)))
    return None, expanded

field = ["." * 40 for _ in range(40)]
no_guess = lambda a, b: 0
blocks = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
print("Dijkstra", grid_search(field, (20, 5), (20, 30), no_guess))
print("A*      ", grid_search(field, (20, 5), (20, 30), blocks))

def spanning_tree(n, edges):
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    kept = []
    for cost, a, b in sorted(edges):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            kept.append((cost, a, b))
    return kept

tree = spanning_tree(5, [(4, 0, 1), (1, 1, 2), (3, 0, 2), (7, 2, 3), (2, 3, 4), (6, 1, 4)])
print(tree, "total", sum(cost for cost, _, _ in tree))
