"""Section 12: Heaps and Priority Queues (listings from the guide)."""
def heap_push(h, x):
    h.append(x)
    i = len(h) - 1
    while i > 0 and h[i] < h[(i - 1) // 2]:
        parent = (i - 1) // 2
        h[i], h[parent] = h[parent], h[i]
        i = parent

def sink(h, i, n):
    while True:
        small = i
        for child in (2 * i + 1, 2 * i + 2):
            if child < n and h[child] < h[small]:
                small = child
        if small == i:
            return
        h[i], h[small] = h[small], h[i]
        i = small

def heap_pop(h):
    top, last = h[0], h.pop()
    if h:
        h[0] = last
        sink(h, 0, len(h))
    return top

h = []
for x in [5, 3, 8, 1, 9, 2, 7]:
    heap_push(h, x)
print(h)
print([heap_pop(h) for _ in range(7)])

import heapq
from itertools import count

tie = count()
jobs = []
for priority, name in [(2, "email"), (1, "page on-call"), (2, "backup"), (1, "alarm")]:
    heapq.heappush(jobs, (priority, next(tie), name))
while jobs:
    print(heapq.heappop(jobs)[2], end="; ")
print()
print(heapq.nlargest(3, [4, 9, 1, 7, 8]))
print(list(heapq.merge([1, 4, 9], [2, 3, 10])))
