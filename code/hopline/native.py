"""Load c/scan.c through ctypes. Build it first with `make -C c`."""
import ctypes
from array import array
from itertools import chain
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "c" / "bin" / "libscan.so"


class NativeScan:
    def __init__(self, city, connections):
        self.lib = ctypes.CDLL(str(LIB))
        self.hops = array("i", chain.from_iterable(c[:4] for c in connections))
        first, to, secs = array("i", [0]), array("i"), array("i")
        for walks in city.walks:
            for v, s in walks:
                to.append(v)
                secs.append(s)
            first.append(len(to))
        self.sizes = len(connections), len(city.walks)
        self.walks = first, to, secs
        self.args = [self._ptr(self.hops), *self.sizes, *(self._ptr(a) for a in self.walks)]

    @staticmethod
    def _ptr(a):
        return ctypes.c_void_p(a.buffer_info()[0])

    def arrival(self, source, target, start):
        t = self.lib.scan(*self.args, source, target, start)
        return None if t < 0 else t
