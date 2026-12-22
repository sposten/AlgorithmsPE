"""Section 17: Binary Search Without the Off-by-Ones (listings from the guide)."""
def first_true(low, high, test):
    """Smallest i in [low, high) where test(i) is true, or high if none is."""
    while low < high:
        mid = (low + high) // 2
        if test(mid):
            high = mid                # mid might be the answer: keep it in range
        else:
            low = mid + 1             # mid is definitely not: skip past it
    return low

xs = [2, 3, 3, 3, 5, 8]
print(first_true(0, len(xs), lambda i: xs[i] >= 3),     # first 3
      first_true(0, len(xs), lambda i: xs[i] > 3),      # just past the last 3
      first_true(0, len(xs), lambda i: xs[i] >= 9))     # not there: len(xs)

from bisect import bisect_left, bisect_right

print(bisect_left(xs, 3), bisect_right(xs, 3), bisect_right(xs, 3) - bisect_left(xs, 3))
departures = [("08:05", "A"), ("08:20", "B"), ("08:35", "C")]
print(departures[bisect_left(departures, "08:10", key=lambda d: d[0])])

def days_needed(weights, truck):
    days, load = 1, 0
    for w in weights:
        if load + w > truck:
            days, load = days + 1, 0
        load += w
    return days

weights = [3, 2, 2, 4, 1, 4]
print(first_true(max(weights), sum(weights),
                 lambda truck: days_needed(weights, truck) <= 3))
