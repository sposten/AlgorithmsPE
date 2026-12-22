"""Section 6: Testing Against the Slow Version (listings from the guide)."""
from hypothesis import find, strategies as st

def best_run_slow(xs):                       # the oracle: try every run
    return max(sum(xs[i:j]) for i in range(len(xs))
               for j in range(i + 1, len(xs) + 1))

def best_run(xs):                            # one pass, and subtly wrong
    best = here = 0
    for x in xs:
        here = max(0, here + x)
        best = max(best, here)
    return best

print(best_run([3, -5, 4, -1, 2]), best_run_slow([3, -5, 4, -1, 2]))
lists = st.lists(st.integers(), min_size=1)
print(find(lists, lambda xs: best_run(xs) != best_run_slow(xs)))

def best_run_fixed(xs):                      # known as Kadane's algorithm
    best = here = xs[0]
    for x in xs[1:]:
        here = max(x, here + x)              # best run that ends exactly here
        best = max(best, here)
    return best

from hypothesis import given

@given(lists)
def test_best_run(xs):
    assert best_run_fixed(xs) == best_run_slow(xs)

test_best_run()                              # silence means a hundred cases agreed
