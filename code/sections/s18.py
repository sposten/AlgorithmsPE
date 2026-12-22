"""Section 18: Four Sorts Worth Knowing (listings from the guide)."""
def insertion_sort(xs):
    for i in range(1, len(xs)):
        x, j = xs[i], i
        while j > 0 and xs[j - 1] > x:
            xs[j] = xs[j - 1]
            j -= 1
        xs[j] = x
    return xs

def merge(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if b[j] < a[i]:                    # strict: on a tie, take from the left
            out.append(b[j])
            j += 1
        else:
            out.append(a[i])
            i += 1
    return out + a[i:] + b[j:]

def merge_sort(xs):
    if len(xs) < 2:
        return xs
    mid = len(xs) // 2
    return merge(merge_sort(xs[:mid]), merge_sort(xs[mid:]))

import random

def partition3(xs, pivot, i, high):
    low = i
    while i < high:
        if xs[i] < pivot:
            xs[low], xs[i] = xs[i], xs[low]
            low, i = low + 1, i + 1
        elif xs[i] > pivot:
            high -= 1
            xs[i], xs[high] = xs[high], xs[i]
        else:
            i += 1
    return low, high

def quicksort(xs, start=0, stop=None):
    stop = len(xs) if stop is None else stop
    while stop - start > 1:
        low, high = partition3(xs, xs[random.randrange(start, stop)], start, stop)
        if low - start < stop - high:      # recurse into the smaller side,
            quicksort(xs, start, low)
            start = high                   # loop on the larger one
        else:
            quicksort(xs, high, stop)
            stop = low
    return xs

from hypothesis import given, strategies as st

@given(st.lists(st.integers(0, 20)))
def test_sorts(xs):
    want = sorted(xs)
    assert insertion_sort(xs[:]) == merge_sort(xs[:]) == quicksort(xs[:]) == want

test_sorts()
print(quicksort([5, 2, 9, 2, 7]))
