"""Section 5: Invariants: Knowing It's Right (listings from the guide)."""
def partition3(xs, pivot):
    low, i, high = 0, 0, len(xs)
    while i < high:                              # the unknown zone isn't empty
        if xs[i] < pivot:
            xs[low], xs[i] = xs[i], xs[low]
            low += 1
            i += 1
        elif xs[i] > pivot:
            high -= 1
            xs[i], xs[high] = xs[high], xs[i]    # don't advance i: what came back is unknown
        else:
            i += 1
    return low, high

xs = [5, 9, 1, 5, 7, 2, 5, 8]
print(partition3(xs, 5), xs)

def zones_ok(xs, pivot, low, i, high):
    return (all(x < pivot for x in xs[:low]) and
            all(x == pivot for x in xs[low:i]) and
            all(x > pivot for x in xs[high:]))
