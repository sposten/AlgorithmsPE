"""Section 21: Recursion, Backtracking and Divide and Conquer (listings from the guide)."""
def queens(n):
    cols, diag, anti, placed, out = set(), set(), set(), [], []

    def place(row):
        if row == n:
            out.append(placed[:])                     # copy! placed keeps changing
            return
        for c in range(n):
            if c in cols or row - c in diag or row + c in anti:
                continue                              # prune: this can't work
            cols.add(c); diag.add(row - c); anti.add(row + c); placed.append(c)
            place(row + 1)
            cols.remove(c); diag.remove(row - c); anti.remove(row + c); placed.pop()

    place(0)
    return out

print(queens(4), [len(queens(n)) for n in range(1, 9)])

import random

def kth_smallest(xs, k):                              # k = 0 is the minimum
    while True:
        pivot = random.choice(xs)
        less = [x for x in xs if x < pivot]
        same = xs.count(pivot)
        if k < len(less):
            xs = less
        elif k < len(less) + same:
            return pivot
        else:
            k -= len(less) + same
            xs = [x for x in xs if x > pivot]

print(kth_smallest([9, 1, 8, 2, 7, 3, 6], 3))
