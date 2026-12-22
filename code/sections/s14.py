"""Section 14: B-Trees, Red-Black Trees and What You'll Really Use (listings from the guide)."""
from sortedcontainers import SortedDict

fares = SortedDict({0: "local", 5: "zone 2", 12: "zone 3", 30: "regional"})

def fare_for(km):
    return fares.peekitem(fares.bisect_right(km) - 1)[1]

print([fare_for(km) for km in (0, 4.9, 5, 29, 80)])
print(list(fares.irange(4, 20)))
