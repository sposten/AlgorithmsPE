"""Section 28: Meet the City (listings from the guide)."""
from hopline.city import make_city

city = make_city()
parent = list(range(len(city.names)))

def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

for u in range(len(city.names)):
    for leg in city.legs[u]:
        parent[find(u)] = find(leg.to)

bus_only = len({find(u) for u in range(len(city.names))})
served = sum(bool(legs) for legs in city.legs)
for u in range(len(city.names)):
    for v, _ in city.walks[u]:
        parent[find(u)] = find(v)
print(bus_only, "pieces by bus alone;", served, "stops have a departing bus")
print(len({find(u) for u in range(len(city.names))}), "piece once you may walk")
