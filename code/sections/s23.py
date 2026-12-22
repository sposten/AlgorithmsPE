"""Section 23: Dynamic Programming I: From Recursion to a Table (listings from the guide)."""
from math import inf

calls = 0
def fewest(coins, a):
    global calls
    calls += 1
    if a == 0:
        return 0
    return 1 + min((fewest(coins, a - c) for c in coins if c <= a), default=inf)

print(fewest([1, 3, 4], 6), "coins,", calls, "calls")
calls = 0
print(fewest([1, 3, 4], 25), "coins,", calls, "calls")

from functools import cache

def fewest_memo(coins, amount):
    @cache
    def go(a):
        if a == 0:
            return 0
        return 1 + min((go(a - c) for c in coins if c <= a), default=inf)
    return go(amount)

print(fewest_memo((1, 3, 4), 25), fewest_memo((1, 5, 8), 200))

def make_change(coins, amount):
    best, last = [0] + [inf] * amount, [None] * (amount + 1)
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a], last[a] = best[a - c] + 1, c
    if best[amount] == inf:
        return None
    out = []
    while amount:                         # follow the choices back
        out.append(last[amount])
        amount -= last[amount]
    return out

print(make_change([1, 3, 4], 6), make_change([5, 8], 7), make_change([1, 5, 8], 15))
