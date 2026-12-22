"""Earliest-arrival routing, in the order the guide builds it. All versions agree."""
import heapq
from bisect import bisect_left
from math import dist, inf


def trace(came, source, target):
    """Walk the came-from links back and merge hops on the same vehicle or on foot."""
    hops, v = [], target
    while v != source:
        u, line, dep, arr = came[v]
        hops.append((line, u, dep, v, arr))
        v = u
    steps = []
    for line, u, dep, v, arr in reversed(hops):
        if steps and steps[-1][0] == line and (line is None or steps[-1][4] == dep):
            steps[-1] = (*steps[-1][:3], v, arr)
        else:
            steps.append((line, u, dep, v, arr))
    return steps


def route_v0(city, source, target, start):
    """Correct and slow: list as priority queue, linear scan of the timetable."""
    best, came, done = {source: start}, {}, set()
    while True:
        open_stops = [v for v in best if v not in done]
        if not open_stops:
            return None
        u = min(open_stops, key=best.get)
        if u == target:
            return best[u], trace(came, source, target)
        done.add(u)
        t = best[u]
        for leg in city.legs[u]:
            for dep in leg.deps:                      # first departure we can catch
                if dep >= t:
                    if dep + leg.run < best.get(leg.to, inf):
                        best[leg.to] = dep + leg.run
                        came[leg.to] = (u, leg.line, dep, dep + leg.run)
                    break
        for v, secs in city.walks[u]:
            if t + secs < best.get(v, inf):
                best[v] = t + secs
                came[v] = (u, None, t, t + secs)


def route_v1(city, source, target, start):
    """v0 with a binary heap."""
    best, came, heap = {source: start}, {}, [(start, source)]
    while heap:
        t, u = heapq.heappop(heap)
        if t > best[u]:
            continue                                  # stale entry
        if u == target:
            return t, trace(came, source, target)
        for leg in city.legs[u]:
            for dep in leg.deps:
                if dep >= t:
                    if dep + leg.run < best.get(leg.to, inf):
                        best[leg.to] = dep + leg.run
                        came[leg.to] = (u, leg.line, dep, dep + leg.run)
                        heapq.heappush(heap, (dep + leg.run, leg.to))
                    break
        for v, secs in city.walks[u]:
            if t + secs < best.get(v, inf):
                best[v] = t + secs
                came[v] = (u, None, t, t + secs)
                heapq.heappush(heap, (t + secs, v))
    return None


def route_v2(city, source, target, start, guess=lambda v: 0):
    """v1 with binary search in the timetable. Pass a guess to turn it into A*."""
    best, came = {source: start}, {}
    heap = [(start + guess(source), start, source)]
    settled = 0
    while heap:
        _, t, u = heapq.heappop(heap)
        if t > best[u]:
            continue
        settled += 1
        if u == target:
            route_v2.settled = settled                # for the curious; see the benchmark
            return t, trace(came, source, target)
        for leg in city.legs[u]:
            i = bisect_left(leg.deps, t)
            if i < len(leg.deps):
                arr = leg.deps[i] + leg.run
                if arr < best.get(leg.to, inf):
                    best[leg.to] = arr
                    came[leg.to] = (u, leg.line, leg.deps[i], arr)
                    heapq.heappush(heap, (arr + guess(leg.to), arr, leg.to))
        for v, secs in city.walks[u]:
            arr = t + secs
            if arr < best.get(v, inf):
                best[v] = arr
                came[v] = (u, None, t, arr)
                heapq.heappush(heap, (arr + guess(v), arr, v))
    return None


def top_speed(city):
    """Fastest straight-line speed of any hop, in meters per second."""
    fastest = 0.0
    for u, legs in enumerate(city.legs):
        for leg in legs:
            fastest = max(fastest, dist(city.xy[u], city.xy[leg.to]) / leg.run)
        for v, secs in city.walks[u]:
            fastest = max(fastest, dist(city.xy[u], city.xy[v]) / secs)
    return fastest


def route_v3(city, source, target, start, speed):
    """A*: v2 plus 'at best, a straight line at top speed'."""
    goal = city.xy[target]
    return route_v2(city, source, target, start,
                    lambda v: dist(city.xy[v], goal) / speed)


def make_connections(city):
    """Every hop of every trip as (dep, arr, from, to, line), sorted by departure."""
    return sorted((dep, dep + leg.run, u, leg.to, leg.line)
                  for u, legs in enumerate(city.legs)
                  for leg in legs for dep in leg.deps)


def route_scan(city, connections, source, target, start):
    """Connection Scan: no graph and no heap for the rides, one pass over a sorted array."""
    best, came = [inf] * len(city.names), {}
    best[source] = start
    todo = [(start, source)]

    def walk_from_todo():                             # spread improvements on foot
        while todo:
            t, u = heapq.heappop(todo)
            if t > best[u]:
                continue
            for v, secs in city.walks[u]:
                if t + secs < best[v] and t + secs < best[target]:
                    best[v] = t + secs
                    came[v] = (u, None, t, t + secs)
                    heapq.heappush(todo, (t + secs, v))

    walk_from_todo()
    for i in range(bisect_left(connections, (start,)), len(connections)):
        dep, arr, u, v, line = connections[i]
        if dep >= best[target]:
            break                                     # nothing later can help
        if best[u] <= dep and arr < best[v]:
            best[v] = arr
            came[v] = (u, line, dep, arr)
            todo.append((arr, v))
            walk_from_todo()
    return (best[target], trace(came, source, target)) if best[target] < inf else None
