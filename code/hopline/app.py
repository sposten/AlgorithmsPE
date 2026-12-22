"""The planner that ties the pieces together."""
from .cache import LRU
from .city import clock, make_city, make_places
from .route import route_v3, top_speed
from .schedule import Scheduler, board
from .search import Grid, SortedIndex, Speller


class Planner:
    def __init__(self, city, places, cache_size=5_000):
        self.city = city
        self.index = SortedIndex(places)
        self.speller = Speller(places)
        self.grid = Grid(city.xy)
        self.speed = top_speed(city)
        self.cache = LRU(cache_size)
        self.scheduler = Scheduler()

    def suggest(self, text):
        return self.index.search(text) or self.index.search(self.speller.fix(text))

    def plan(self, source, target, start):
        start = -(-start // 60) * 60                  # round up to a whole minute
        return self.cache.get((source, target, start), lambda: route_v3(
            self.city, source, target, start, self.speed))

    def delay(self, line, trip_start, late, from_index=0):
        self.city.delay(line, trip_start, late, from_index)
        self.cache.clear()

    def describe(self, steps):
        out = []
        for line, u, dep, v, arr in steps:
            how = "walk" if line is None else f"line {self.city.lines[line].name}"
            out.append(f"{clock(dep)}  {how:12} {self.city.names[u]} -> "
                       f"{self.city.names[v]}  ({clock(arr)})")
        return "\n".join(out)


def main():
    import argparse
    ap = argparse.ArgumentParser(prog="hopline", description="Plan a trip in Port Ellery.")
    ap.add_argument("start", help="start of a place name, e.g. 'quiet otter lib'")
    ap.add_argument("end")
    ap.add_argument("--at", default="08:00", help="HH:MM (default 08:00)")
    args = ap.parse_args()
    h, m = map(int, args.at.split(":"))
    planner = Planner(make_city(), make_places())
    ends = []
    for text in (args.start, args.end):
        hits = planner.suggest(text)
        if not hits:
            ap.error(f"no place matches {text!r}")
        ends.append(planner.grid.nearest(*hits[0][2]))
        print(f"{text!r} -> {hits[0][0]}, nearest stop {planner.city.names[ends[-1]]}")
    trip = planner.plan(*ends, 60 * (60 * h + m))
    if trip is None:
        ap.error("no trip found")
    print(planner.describe(trip[1]) or "You're already there.")


if __name__ == "__main__":
    main()
