"""Every fast version must agree with a slow one that is easy to believe."""
import random
from collections import OrderedDict
from math import dist, inf

from hypothesis import given, settings, strategies as st

from hopline.cache import LRU
from hopline.city import City, add_line, make_city, make_places
from hopline.route import (make_connections, route_scan, route_v0, route_v1, route_v2,
                           route_v3, top_speed)
from hopline.schedule import Scheduler, board
from hopline.search import (Grid, SortedIndex, Speller, Trie, edits, nearest_scan,
                            search_scan)


@st.composite
def tiny_cities(draw):
    n = draw(st.integers(2, 6))
    stop = st.integers(0, n - 1)
    city = City(names=[f"S{i}" for i in range(n)],
                xy=[(draw(st.integers(0, 50)), draw(st.integers(0, 50))) for _ in range(n)],
                legs=[[] for _ in range(n)], walks=[[] for _ in range(n)])
    for k in range(draw(st.integers(0, 4))):
        stops = draw(st.lists(stop, min_size=2, max_size=n, unique=True))
        runs = [draw(st.integers(1, 20)) for _ in stops[1:]]
        starts = sorted(draw(st.lists(st.integers(0, 60), min_size=1, max_size=4, unique=True)))
        add_line(city, f"L{k}", stops, runs, starts)
    for u, v, secs in draw(st.lists(st.tuples(stop, stop, st.integers(1, 40)), max_size=4)):
        if u != v:
            city.walks[u].append((v, secs))
            city.walks[v].append((u, secs))
    return city


def oracle(city, source, start):
    """Relax everything until nothing changes. No cleverness at all."""
    best = [inf] * len(city.names)
    best[source] = start
    changed = True
    while changed:
        changed = False
        for u in range(len(best)):
            options = [(v, best[u] + s) for v, s in city.walks[u]]
            options += [(g.to, d + g.run) for g in city.legs[u] for d in g.deps if d >= best[u]]
            for v, arr in options:
                if arr < best[v]:
                    best[v], changed = arr, True
    return best


def check_steps(city, steps, source, target, start, arrival):
    where, now = source, start
    for line, u, dep, v, arr in steps:
        assert u == where and dep >= now and arr > dep
        where, now = v, arr
    assert where == target and now == arrival


@settings(max_examples=400, deadline=None)
@given(tiny_cities(), st.data())
def test_all_routers_match_the_oracle(city, data):
    n = len(city.names)
    source, target = data.draw(st.integers(0, n - 1)), data.draw(st.integers(0, n - 1))
    start = data.draw(st.integers(0, 60))
    if data.draw(st.booleans()) and city.lines:
        k = data.draw(st.integers(0, len(city.lines) - 1))
        city.delay(k, city.lines[k].starts[0], data.draw(st.integers(1, 30)))
    want = oracle(city, source, start)[target]
    speed = top_speed(city) or 1.0
    answers = [f(city, source, target, start) for f in (route_v0, route_v1, route_v2)]
    answers.append(route_v3(city, source, target, start, speed))
    answers.append(route_scan(city, make_connections(city), source, target, start))
    for got in answers:
        if want == inf:
            assert got is None
        else:
            assert got[0] == want
            check_steps(city, got[1], source, target, start, want)


def test_routers_agree_on_the_real_city():
    city = make_city()
    speed, conns = top_speed(city), make_connections(city)
    rng = random.Random(1)
    for _ in range(40):
        s, t = rng.sample(range(len(city.names)), 2)
        start = rng.randrange(6 * 3600, 23 * 3600)
        times = {route_v0(city, s, t, start)[0], route_v2(city, s, t, start)[0],
                 route_v3(city, s, t, start, speed)[0],
                 route_scan(city, conns, s, t, start)[0]}
        assert len(times) == 1


def test_search_versions_agree():
    places = make_places(3_000)
    index, trie = SortedIndex(places), Trie(places)
    prefixes = {p[0][:n] for p in places[:300] for n in (1, 2, 3, 5, 8, 30)} | {"zzz", "Q"}
    for prefix in prefixes:
        want = search_scan(places, prefix)
        assert index.search(prefix) == want == trie.search(prefix)


def plain_edits(a, b):
    if not a or not b:
        return len(a) + len(b)
    return min(plain_edits(a[1:], b) + 1, plain_edits(a, b[1:]) + 1,
               plain_edits(a[1:], b[1:]) + (a[0] != b[0]))


@given(st.text("abc", max_size=5), st.text("abc", max_size=5), st.integers(0, 5))
def test_edits(a, b, limit):
    assert edits(a, b, limit) == min(plain_edits(a, b), limit + 1)


def test_speller():
    assert Speller(make_places(3_000)).fix("quiett oter libary") == "quiet otter library"


@given(st.lists(st.tuples(st.floats(0, 3000), st.floats(0, 3000)), min_size=1, max_size=30),
       st.floats(-500, 3500), st.floats(-500, 3500))
def test_nearest(points, x, y):
    got, want = Grid(points).nearest(x, y), nearest_scan(points, x, y)
    assert dist(points[got], (x, y)) == dist(points[want], (x, y))


@given(st.integers(1, 4), st.lists(st.integers(0, 7), max_size=60))
def test_lru_matches_ordereddict(capacity, keys):
    lru, model = LRU(capacity), OrderedDict()
    for k in keys:
        hit = k in model
        if hit:
            model.move_to_end(k)
        else:
            if len(model) == capacity:
                model.popitem(last=False)
            model[k] = k * k
        before = lru.hits
        assert lru.get(k, lambda: k * k) == k * k
        assert (lru.hits > before) == hit
        assert set(lru.nodes) == set(model)


def test_scheduler_order_and_cancel():
    log, s = [], Scheduler()
    s.at(30, lambda: log.append("c"))
    s.at(10, lambda: log.append("a"))
    gone = s.at(20, lambda: log.append("never"))
    s.at(10, lambda: log.append("b"))
    assert s.cancel(gone) and not s.cancel(gone)
    assert s.run_until(10) == 2 and s.run_until(100) == 1
    assert log == ["a", "b", "c"]


def test_board():
    city = make_city()
    for stop in range(0, 1200, 97):
        want = sorted((d, g.line, g.to) for g in city.legs[stop] for d in g.deps if d >= 30_000)
        assert board(city, stop, 30_000) == want[:5]


def test_native_scan_agrees():
    import pytest
    from hopline.native import LIB, NativeScan
    if not LIB.exists():
        pytest.skip("build it with: make -C c")
    city = make_city()
    native = NativeScan(city, make_connections(city))
    rng = random.Random(2)
    for _ in range(300):
        s, t = rng.sample(range(len(city.names)), 2)
        start = rng.randrange(6 * 3600, 23 * 3600)
        assert native.arrival(s, t, start) == route_v2(city, s, t, start)[0]
