"""Section 16: Union-Find: Who's Connected to Whom? (listings from the guide)."""
class UnionFind:
    def __init__(self, n):
        self.parent, self.size, self.groups = list(range(n)), [1] * n, n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]     # skip a level as we climb
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                                     # already together
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a                                   # small one under big one
        self.size[a] += self.size[b]
        self.groups -= 1
        return True

uf = UnionFind(8)
for a, b in [(0, 1), (2, 3), (1, 3), (5, 6), (0, 2)]:
    print((a, b), "merged" if uf.union(a, b) else "already connected")
print(uf.groups, "groups;", uf.find(0) == uf.find(3), uf.find(0) == uf.find(5))
