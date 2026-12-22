"""Before and after for every Hopline change. Run: python bench/bench_hopline.py"""
import random
import sys
import tracemalloc
from pathlib import Path
from statistics import median
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hopline.app import Planner
from hopline.cache import LRU
from hopline.city import make_city, make_places
from hopline.route import (make_connections, route_scan, route_v0, route_v1, route_v2,
                           route_v3, top_speed)
from hopline.native import LIB, NativeScan
from hopline.schedule import board
from hopline.search import Grid, SortedIndex, Trie, nearest_scan, search_scan
from timing import best, show


def per_query(f, queries, rounds=3):
    """Best-of-rounds time for each query; return median and worst."""
    times = []
    for q in queries:
        runs = []
        for _ in range(rounds):
            t = perf_counter()
            f(*q)
            runs.append(perf_counter() - t)
        times.append(min(runs))
    return f"median {show(median(times)):>8}   worst {show(max(times)):>8}"


city, places = make_city(), make_places()
speed = top_speed(city)
print(len(city.names), "stops,", len(city.lines), "line directions,",
      sum(len(g.deps) for legs in city.legs for g in legs), "departures,", len(places), "places")
rng = random.Random(3)
trips = [(*rng.sample(range(1200), 2), rng.randrange(6 * 3600, 22 * 3600)) for _ in range(200)]

print("\n== routing, 200 random trips")
t = perf_counter(); conns = make_connections(city); built = perf_counter() - t
settled2, settled3 = [], []
for q in trips:
    route_v2(city, *q); settled2.append(route_v2.settled)
    route_v3(city, *q, speed); settled3.append(route_v2.settled)
print("v0 list + scan   ", per_query(lambda *q: route_v0(city, *q), trips, 1))
print("v1 heap          ", per_query(lambda *q: route_v1(city, *q), trips))
print("v2 + bisect      ", per_query(lambda *q: route_v2(city, *q), trips))
print("v3 + A*          ", per_query(lambda *q: route_v3(city, *q, speed), trips))
print("connection scan  ", per_query(lambda *q: route_scan(city, conns, *q), trips),
      f"  (array built in {show(built)})")
if LIB.exists():
    native = NativeScan(city, conns)
    print("scan in C         ", per_query(native.arrival, trips))
print(f"stops settled, median: v2 {median(settled2)}, v3 {median(settled3)}; top speed {speed:.2f} m/s")

print("\n== search")
t = perf_counter(); index = SortedIndex(places); print("sorted index built in", show(perf_counter() - t))
t = perf_counter(); trie = Trie(places); print("trie built in", show(perf_counter() - t))
print(f"{'prefix':12} {'matches':>8} {'scan':>9} {'sorted':>9} {'+short':>9} {'trie':>9}")
for q in ("q", "qu", "qui", "quiet ot", "quiet otter li"):
    n = sum(p[0].lower().startswith(q) for p in places)
    print(f"{q:12} {n:8} {show(best(lambda: search_scan(places, q))):>9}"
          f" {show(best(lambda: index._look(q))):>9} {show(best(lambda: index.search(q))):>9}"
          f" {show(best(lambda: trie.search(q))):>9}")
del index, trie
for name, make in (("sorted index", SortedIndex), ("trie", Trie)):
    tracemalloc.start(); keep = make(places)
    print(name, "memory:", round(tracemalloc.get_traced_memory()[0] / 1e6), "MB")
    tracemalloc.stop(); del keep

print("\n== nearest stop")
grid = Grid(city.xy)
print("scan", show(best(lambda: nearest_scan(city.xy, 7000.0, 5000.0))),
      " grid", show(best(lambda: grid.nearest(7000.0, 5000.0))))

print("\n== cache: 20,000 requests in one rush hour")
rng = random.Random(5)
pairs = [tuple(rng.sample(range(1200), 2)) for _ in range(3000)]
weights = [1 / r for r in range(1, 3001)]
asks = [(*p, 8 * 3600 + 60 * rng.randrange(60)) for p in rng.choices(pairs, weights, k=20_000)]
for size in (100, 1_000, 5_000, 20_000):
    lru = LRU(size)
    for a in asks:
        lru.get(a, lambda: 0)
    print(f"capacity {size:6}: hit rate {lru.hits / len(asks):.0%}")
planner = Planner(city, places)
t = perf_counter()
for a in asks:
    route_v3(city, *a, speed)
slow = perf_counter() - t
t = perf_counter()
for a in asks:
    planner.plan(*a)
fast = perf_counter() - t
hit = asks[-1]
print(f"no cache {show(slow)}, capacity 5,000 {show(fast)}, one hit {show(best(lambda: planner.plan(*hit)))}")

print("\n== board and delay")
print("board", show(best(lambda: board(city, 615, 30_000))))
