"""An event scheduler and a departure board, both built on heaps."""
import heapq
from bisect import bisect_left
from itertools import count, islice


class Scheduler:
    def __init__(self):
        self.heap, self.live, self.ids = [], {}, count()

    def at(self, time, action):
        """Run action() at `time`. Returns a ticket you can cancel."""
        ticket = next(self.ids)
        self.live[ticket] = action
        heapq.heappush(self.heap, (time, ticket))     # ticket breaks ties: first in, first out
        return ticket

    def cancel(self, ticket):
        return self.live.pop(ticket, None) is not None

    def run_until(self, now):
        """Run everything due, in time order, and return how many ran."""
        ran = 0
        while self.heap and self.heap[0][0] <= now:
            _, ticket = heapq.heappop(self.heap)
            action = self.live.pop(ticket, None)
            if action is not None:                    # skip the canceled ones
                action()
                ran += 1
        return ran


def upcoming(leg, now):
    first = bisect_left(leg.deps, now)
    return ((dep, leg.line, leg.to) for dep in islice(leg.deps, first, None))


def board(city, stop, now, n=5):
    """The next n departures from a stop, merged from every line that serves it."""
    return list(islice(heapq.merge(*(upcoming(leg, now) for leg in city.legs[stop])), n))
