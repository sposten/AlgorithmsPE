"""Section 24: Dynamic Programming II: Two Classics (listings from the guide)."""
def knapsack(items, limit):
    best, takes = [0] * (limit + 1), []
    for weight, value in items:
        take = [False] * (limit + 1)
        for w in range(limit, weight - 1, -1):        # downward, so an item is used once
            if best[w - weight] + value > best[w]:
                best[w], take[w] = best[w - weight] + value, True
        takes.append(take)
    chosen, w = [], limit
    for i in reversed(range(len(items))):             # which ones did we take?
        if takes[i][w]:
            chosen.append(i)
            w -= items[i][0]
    return best[limit], chosen[::-1]

items = [(3, 30), (4, 50), (5, 60), (2, 15)]          # (weight, value)
print(knapsack(items, 8))

def edit_table(a, b):
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)]
         for i in range(len(a) + 1)]                  # edges: all deletes or all inserts
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1,
                          d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    return d

def edit_script(a, b):
    d, i, j, out = edit_table(a, b), len(a), len(b), []
    while i or j:
        if i and j and d[i][j] == d[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
            if a[i] != b[j]:
                out.append(f"{a[i]}->{b[j]}")
        elif i and d[i][j] == d[i - 1][j] + 1:
            i -= 1
            out.append(f"delete {a[i]}")
        else:
            j -= 1
            out.append(f"insert {b[j]}")
    return out[::-1]

print(edit_table("kitten", "sitting")[-1][-1], edit_script("kitten", "sitting"))
