"""best(f): the fastest of several runs, in seconds per call."""
import gc
from time import perf_counter


def best(f, repeat=5, min_time=0.02):
    n = 1
    while True:                                   # enough calls to beat the clock's grain
        t = perf_counter()
        for _ in range(n):
            f()
        t = perf_counter() - t
        if t >= min_time:
            break
        n *= 2 if t < min_time / 10 else max(2, int(min_time / t) + 1)
    fastest = t / n
    gc.disable()
    for _ in range(repeat - 1):
        t = perf_counter()
        for _ in range(n):
            f()
        fastest = min(fastest, (perf_counter() - t) / n)
    gc.enable()
    return fastest


def show(seconds):
    for unit, scale in (("s", 1), ("ms", 1e3), ("us", 1e6)):
        if seconds * scale >= 1:
            return f"{seconds * scale:.3g} {unit}"
    return f"{seconds * 1e9:.3g} ns"
