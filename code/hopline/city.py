"""Generate Port Ellery: stops, bus lines, a timetable and places. Same seed, same city."""
import random
from bisect import insort
from dataclasses import dataclass, field
from itertools import pairwise
from math import dist

STREETS = """Alder Birch Cedar Dogwood Elm Fir Ginkgo Hazel Ironwood Juniper Katsura Larch
Maple Nutmeg Oak Pine Quince Rowan Spruce Tupelo Umber Viburnum Willow Yew Zelkova
Aspen Beech Cypress Hemlock Linden""".split()
AVENUES = """Anchor Beacon Compass Dory Eddy Ferry Gull Harbor Inlet Jetty Keel Lantern
Mast Needle Osprey Pier Quay Rudder Sail Tide Upwind Vessel Wharf Yawl Zephyr Bay Cove
Delta Estuary Fathom Galley Heron Island Jib Kelp Lagoon Mooring Net Oar Pilot""".split()

ADJ = """Amber Blue Bright Busy Calm Clever Copper Cozy Crimson Curious Daily Early Fancy
Gentle Golden Grand Happy Hidden Humble Jolly Kind Little Lively Lucky Mellow Merry Mighty
Misty Modern Noble Northern Old Painted Paper Patient Plain Proud Quick Quiet Rusty Salty
Silent Silver Simple Sleepy Southern Speckled Steady Sunny Swift Tidy Velvet Warm Western
Wild Winding Wise Wooden Woven Young""".split()
NOUN = """Acorn Badger Barrel Bell Bison Bramble Button Candle Clover Comet Crane Cricket
Ember Falcon Feather Fern Fox Garden Goose Hare Hearth Heron Hill Kettle Lantern Lark Leaf
Lemon Magpie Maple Marble Meadow Moon Moth Needle Oak Orchard Otter Owl Parrot Pebble Pepper
Pigeon Plum Pocket Rabbit Raven River Robin Saddle Sparrow Star Stone Swan Teapot Thistle
Tulip Turtle Walnut Wren""".split()
KIND = """Archive Bakery Bank Bikes Books Cafe Cinema Clinic Court Dental Diner Florist
Framing Gallery Garage Grill Grocery Gym Hall Hardware Hostel Hotel Laundry Library Market
Museum Music Noodles Optical Park Pharmacy Pizza Playhouse Pottery School Shoes Studio Tailor
Theater Toys""".split()


@dataclass
class Line:
    name: str
    stops: list[int]          # stop ids, in order
    offsets: list[int]        # seconds after the trip starts, one per stop
    starts: list[int]         # trip start times, seconds after midnight, sorted


@dataclass
class Leg:
    """One line's hop from a stop to the next one."""
    to: int
    line: int
    run: int                  # seconds in motion
    deps: list[int]           # departure times, sorted


@dataclass
class City:
    names: list[str] = field(default_factory=list)
    xy: list[tuple[float, float]] = field(default_factory=list)         # meters
    lines: list[Line] = field(default_factory=list)
    legs: list[list[Leg]] = field(default_factory=list)                 # legs[stop]
    walks: list[list[tuple[int, int]]] = field(default_factory=list)    # (stop, seconds)

    def delay(self, line: int, trip_start: int, late: int, from_index: int = 0):
        """Run one trip `late` seconds behind, from its from_index-th stop onward."""
        ln = self.lines[line]
        for i in range(from_index, len(ln.stops) - 1):
            leg = next(g for g in self.legs[ln.stops[i]]
                       if g.line == line and g.to == ln.stops[i + 1])
            old = trip_start + ln.offsets[i]
            leg.deps.remove(old)
            insort(leg.deps, old + late)


def add_line(city, name, stops, runs, starts):
    offsets = [0]
    for r in runs:
        offsets.append(offsets[-1] + r)
    k = len(city.lines)
    city.lines.append(Line(name, stops, offsets, list(starts)))
    for i, (u, v) in enumerate(pairwise(stops)):
        city.legs[u].append(Leg(v, k, runs[i], [s + offsets[i] for s in starts]))


WALK_SPEED = 1.3              # meters per second


def make_city(width=40, height=30, n_lines=64, seed=7):
    rng = random.Random(seed)
    city = City()
    at = lambda x, y: y * width + x
    for y in range(height):
        for x in range(width):
            city.names.append(f"{STREETS[y]} & {AVENUES[x]}")
            city.xy.append((400 * x + rng.uniform(-80, 80), 400 * y + rng.uniform(-80, 80)))
            city.legs.append([])
            city.walks.append([])
    for y in range(height):
        for x in range(width):
            for dx, dy in ((1, 0), (0, 1)):
                if x + dx < width and y + dy < height:
                    u, v = at(x, y), at(x + dx, y + dy)
                    secs = round(dist(city.xy[u], city.xy[v]) / WALK_SPEED)
                    city.walks[u].append((v, secs))
                    city.walks[v].append((u, secs))
    for k in range(n_lines):
        express = k % 8 == 0
        while True:                                   # two far-apart ends
            x0, y0, x1, y1 = (rng.randrange(width), rng.randrange(height),
                              rng.randrange(width), rng.randrange(height))
            if abs(x0 - x1) + abs(y0 - y1) >= min(25, (width + height) // 2):
                break
        steps = ([(1 if x1 > x0 else -1, 0)] * abs(x1 - x0) +
                 [(0, 1 if y1 > y0 else -1)] * abs(y1 - y0))
        rng.shuffle(steps)
        steps.sort(key=lambda s: rng.random() + (0.6 if s[0] == 0 else 0))
        path, x, y = [at(x0, y0)], x0, y0
        for dx, dy in steps:
            x, y = x + dx, y + dy
            path.append(at(x, y))
        if express:                                   # stop at every other corner
            path = path[::2]
        speed = 11.0 if express else 6.0              # meters per second between stops
        runs = [round(dist(city.xy[u], city.xy[v]) / speed) + rng.randrange(15, 45)
                for u, v in pairwise(path)]
        headway = 60 * rng.choice([8, 10, 12, 15, 20])
        first = 5 * 3600 + 60 * rng.randrange(0, 20)
        starts = range(first, 24 * 3600, headway)
        name = f"X{k // 8 + 1}" if express else str(k + 1)
        add_line(city, name + " out", path, runs, starts)
        add_line(city, name + " back", path[::-1], runs[::-1], starts)
    return city


def make_places(n=100_000, seed=11, size=(15_600, 11_600)):
    """(name, popularity, (x, y)) for n shops and landmarks with distinct names."""
    rng = random.Random(seed)
    picks = rng.sample(range(len(ADJ) * len(NOUN) * len(KIND)), n)
    places = []
    for rank, p in enumerate(picks, start=1):
        p, k = divmod(p, len(KIND))
        a, b = divmod(p, len(NOUN))
        places.append((f"{ADJ[a]} {NOUN[b]} {KIND[k]}", 1_000_000 // rank,
                       (rng.uniform(0, size[0]), rng.uniform(0, size[1]))))
    return places


def clock(t):
    return f"{t // 3600:02d}:{t % 3600 // 60:02d}"
