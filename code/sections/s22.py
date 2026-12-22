"""Section 22: Greedy Algorithms (And When They Lie) (listings from the guide)."""
def most_meetings(meetings):
    chosen, free_at = [], float("-inf")
    for start, end in sorted(meetings, key=lambda m: m[1]):
        if start >= free_at:
            chosen.append((start, end))
            free_at = end
    return chosen

print(most_meetings([(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (6, 10), (8, 11)]))

def greedy_change(coins, amount):
    out = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            out.append(c)
            amount -= c
    return out

print(greedy_change([1, 5, 10, 25], 63))      # fine
print(greedy_change([1, 3, 4], 6))            # not fine
