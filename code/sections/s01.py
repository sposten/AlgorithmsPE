"""Section 1: What an Algorithm Is (And the 90-Second History Lesson) (listings from the guide)."""
def dup_pairs(xs):                    # compare everyone with everyone
    return any(xs[i] == xs[j]
               for i in range(len(xs)) for j in range(i + 1, len(xs)))

def dup_sorted(xs):                   # arrange the data so duplicates are neighbors
    ys = sorted(xs)
    return any(a == b for a, b in zip(ys, ys[1:]))

def dup_set(xs):                      # arrange the data so "seen it?" is one step
    seen = set()
    for x in xs:
        if x in seen:
            return True
        seen.add(x)
    return False

for f in (dup_pairs, dup_sorted, dup_set):
    print(f.__name__, f([4, 1, 3, 1]), f([4, 1, 3, 2]))
