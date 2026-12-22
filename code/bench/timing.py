"""best(f): the fastest of several runs, in seconds of CPU time per call.

CPU time (process_time) leaves out the time the machine gives to other programs.
"""
import gc
from time import process_time


def best(f, repeat=5, min_time=0.02):
    n = 1
    while True:                                   # enough calls to beat the clock's grain
        t = process_time()
        for _ in range(n):
            f()
        t = process_time() - t
        if t >= min_time:
            break
        n *= 2 if t < min_time / 10 else max(2, int(min_time / t) + 1)
    fastest = t / n
    gc.disable()
    for _ in range(repeat - 1):
        t = process_time()
        for _ in range(n):
            f()
        fastest = min(fastest, (process_time() - t) / n)
    gc.enable()
    return fastest


def show(seconds):
    for unit, scale in (("s", 1), ("ms", 1e3), ("us", 1e6)):
        if seconds * scale >= 1:
            return f"{seconds * scale:.3g} {unit}"
    return f"{seconds * 1e9:.3g} ns"
