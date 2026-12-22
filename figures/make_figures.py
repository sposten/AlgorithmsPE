#!/usr/bin/env python3
"""Rebuild every SVG figure in the guide.

    uv run --no-project --with numpy --with matplotlib python figures/make_figures.py
"""
import random
import sys
from math import log2
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
BLUE, ORANGE, INK, GRAY, PALE = "#2563eb", "#ea580c", "#0f172a", "#64748b", "#cbd5e1"
plt.rcParams.update({
    "svg.fonttype": "none", "svg.hashsalt": "algorithms", "font.size": 11,
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "figure.facecolor": "white",
})

# Timings from code/bench on an Apple M5 Max (best of several runs).
MEMORY_NS = [("array, in order", 0.10), ("list, nodes in order", 0.29),
             ("array, shuffled order", 3.2), ("list, nodes shuffled", 113)]
ROUTER_US = [("v0 list and scan", 4540), ("v1 + heap", 1120), ("v2 + binary search", 603),
             ("v3 + A*", 362), ("connection scan, Python", 2810), ("connection scan, C", 59.5)]


def save(fig, name):
    fig.savefig(HERE / f"{name}.svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def memory_order():
    fig, ax = plt.subplots(figsize=(6.5, 2.5))
    for i, (name, ns) in enumerate(MEMORY_NS):
        ax.barh(i, ns, left=0, color="white" if "list" in name else BLUE, edgecolor=BLUE,
                hatch="//" if "list" in name else "", height=0.6)
        ax.text(ns * 1.2, i, f"{ns:.2g} ns" if ns < 100 else f"{ns:g} ns", va="center")
    ax.set_yticks(range(4), [n for n, _ in MEMORY_NS])
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(0.05, 900)
    ax.set_xlabel("nanoseconds per item (log scale)")
    save(fig, "memory_order")


def growth():
    def copies(grow, n):
        cap, total, out = 1, 0, []
        for size in range(n):
            if size == cap:
                cap, total = grow(cap), total + size
            out.append(total)
        return out
    n = 200
    fig, ax = plt.subplots(figsize=(6.5, 3.1))
    ax.step(range(n), copies(lambda c: c + 10, n), color=ORANGE, lw=2, ls="--", where="post")
    ax.step(range(n), copies(lambda c: 2 * c, n), color=BLUE, lw=2, where="post")
    ax.plot([0, n], [0, 2 * n], color=GRAY, lw=1, ls=":")
    ax.text(118, 1330, "add 10 slots", color=ORANGE, ha="right")
    ax.text(150, 60, "double", color=BLUE)
    ax.text(202, 400, "2n", color=GRAY, va="center")
    ax.set(xlabel="items appended", ylabel="total items copied", xlim=(0, 212), ylim=(0, 2050))
    save(fig, "growth")


def load_factor():
    size, rng = 1 << 14, random.Random(1)
    loads = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.67, 0.75, 0.8, 0.85, 0.9, 0.93]
    linear, chain = [], []
    for load in loads:
        full, counts = [False] * size, [0] * size
        for _ in range(int(load * size)):
            i = rng.randrange(size)
            counts[i] += 1
            while full[i]:
                i = (i + 1) % size
            full[i] = True
        total = 0
        for s in range(size):
            i = s
            while full[i]:
                i = (i + 1) % size
            total += (i - s) % size + 1
        linear.append(total / size)
        chain.append(1 + sum(counts) / size)
    fig, ax = plt.subplots(figsize=(6.5, 3.1))
    ax.plot(loads, linear, color=BLUE, marker="o", lw=2)
    ax.plot(loads, chain, color=ORANGE, marker="s", lw=2, ls="--", mfc="white")
    ax.axvline(2 / 3, color=GRAY, lw=1, ls=":")
    ax.text(0.655, 42, "CPython dict\nresizes here", color=GRAY, ha="right", va="center")
    ax.text(0.83, 40, "linear\nprobing", color=BLUE, ha="right", va="center")
    ax.text(0.95, chain[-1] + 1, "chaining", color=ORANGE, va="center")
    ax.set(xlabel="load factor (items / slots)", ylabel="probes, missing key",
           xlim=(0.05, 1.09), ylim=(0, 75))
    save(fig, "load_factor")


def heap():
    vals = [1, 3, 2, 5, 9, 8, 7]
    pos = [(3.5, 3), (1.5, 2), (5.5, 2), (0.5, 1), (2.5, 1), (4.5, 1), (6.5, 1)]
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    for i in range(1, 7):
        (x0, y0), (x1, y1) = pos[(i - 1) // 2], pos[i]
        ax.plot([x0, x1], [y0, y1], color=GRAY, lw=1.5, zorder=1)
    for i, (x, y) in enumerate(pos):
        ax.scatter([x], [y], s=720, color="white", edgecolor=BLUE, lw=2, zorder=2)
        ax.text(x, y, str(vals[i]), ha="center", va="center", fontsize=14, zorder=3)
        ax.text(x, y + 0.36, f"[{i}]", ha="center", color=GRAY, fontsize=10,
                bbox=dict(fc="white", ec="none", pad=1), zorder=1.5)
        ax.add_patch(Rectangle((i, -0.75), 1, 0.7, fc="white", ec=BLUE, lw=2))
        ax.text(i + 0.5, -0.4, str(vals[i]), ha="center", va="center", fontsize=14)
        ax.text(i + 0.5, -1.0, f"[{i}]", ha="center", color=GRAY, fontsize=10)
    ax.text(-0.15, -0.4, "array", ha="right", va="center")
    ax.text(-0.15, 3, "tree", ha="right", va="center")
    ax.set(xlim=(-1, 7.4), ylim=(-1.3, 3.7))
    ax.axis("off")
    save(fig, "heap")


def rotation():
    fig, ax = plt.subplots(figsize=(6.5, 2.7))

    def node(x, y, s):
        ax.scatter([x], [y], s=620, color="white", edgecolor=BLUE, lw=2, zorder=3)
        ax.text(x, y, s, ha="center", va="center", fontsize=13, zorder=4)

    def sub(x, y, s):
        ax.fill([x - .42, x + .42, x], [y - .75, y - .75, y], fc="#f1f5f9", ec=INK, zorder=2)
        ax.text(x, y - .52, s, ha="center", va="center", zorder=4)

    def link(a, b):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=GRAY, lw=1.5, zorder=1)

    y, x, a, b, c = (2.2, 3), (1.2, 2), (.5, 1), (1.9, 1), (3.2, 2)
    for p, q in ((y, x), (y, c), (x, a), (x, b)):
        link(p, q)
    node(*y, "y"); node(*x, "x"); sub(*a, "A"); sub(*b, "B"); sub(*c, "C")
    x, y, a, b, c = (7.2, 3), (8.2, 2), (6.2, 2), (7.5, 1), (8.9, 1)
    for p, q in ((x, y), (x, a), (y, b), (y, c)):
        link(p, q)
    node(*x, "x"); node(*y, "y"); sub(*a, "A"); sub(*b, "B"); sub(*c, "C")
    ax.annotate("", (5.6, 2.45), (4.0, 2.45), arrowprops=dict(arrowstyle="->", color=INK, lw=1.5))
    ax.annotate("", (4.0, 1.75), (5.6, 1.75), arrowprops=dict(arrowstyle="->", color=INK, lw=1.5))
    ax.text(4.8, 2.6, "rotate right", ha="center")
    ax.text(4.8, 1.35, "rotate left", ha="center")
    ax.set(xlim=(-.1, 9.5), ylim=(.1, 3.5))
    ax.axis("off")
    save(fig, "rotation")


class Tally:
    count = 0
    __slots__ = ("v",)

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Tally.count += 1
        return self.v < other.v


def sort_comparisons():
    def insertion(xs):
        for i in range(1, len(xs)):
            x, j = xs[i], i
            while j and x < xs[j - 1]:
                xs[j] = xs[j - 1]
                j -= 1
            xs[j] = x

    def merge(xs):
        if len(xs) < 2:
            return xs
        a, b = merge(xs[:len(xs) // 2]), merge(xs[len(xs) // 2:])
        out, i, j = [], 0, 0
        while i < len(a) and j < len(b):
            if b[j] < a[i]:
                out.append(b[j]); j += 1
            else:
                out.append(a[i]); i += 1
        return out + a[i:] + b[j:]

    def quick(xs):
        if len(xs) < 2:
            return xs
        p = xs[random.randrange(len(xs))]
        lo, eq, hi = [], [], []
        for x in xs:
            (lo if x < p else hi if p < x else eq).append(x)
        return quick(lo) + eq + quick(hi)

    random.seed(4)
    ns = [16, 32, 64, 128, 256, 512, 1024, 2048]
    fig, ax = plt.subplots(figsize=(6.5, 3.5))
    styles = [("insertion sort", insertion, ORANGE, "s", "--"), ("quicksort", quick, INK, "^", "-."),
              ("merge sort", merge, GRAY, "D", ":"), ("built-in sorted()", sorted, BLUE, "o", "-")]
    for name, f, color, mark, ls in styles:
        ys = []
        for n in ns:
            tot = 0
            for _ in range(5):
                xs = [Tally(v) for v in random.sample(range(10 * n), n)]
                Tally.count = 0
                f(xs)
                tot += Tally.count
            ys.append(tot / 5)
        ax.plot(ns, ys, color=color, marker=mark, ls=ls, lw=1.8, ms=6,
                mfc="white" if name != "built-in sorted()" else color, label=name)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xticks(ns, [str(n) for n in ns])
    ax.set(xlabel="items (n)", ylabel="comparisons")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "sort_comparisons")


def edit_distance():
    a, b = "kitten", "sitting"
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    path, i, j = set(), len(a), len(b)
    while True:
        path.add((i, j))
        if i == j == 0:
            break
        if i and j and d[i][j] == d[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
        elif i and d[i][j] == d[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    for i, row in enumerate(d):
        for j, v in enumerate(row):
            ax.add_patch(Rectangle((j, i), 1, 1, fc="white", ec=PALE, lw=1))
            ax.text(j + .5, i + .5, str(v), ha="center", va="center",
                    fontweight="bold" if (i, j) in path else "normal")
    for i, j in path:
        ax.add_patch(Rectangle((j + .06, i + .06), .88, .88, fc="none", ec=BLUE, lw=2.5))
    for j, ch in enumerate("-" + b):
        ax.text(j + .5, -.35, ch, ha="center", va="center", fontsize=13, color=ORANGE)
    for i, ch in enumerate("-" + a):
        ax.text(-.35, i + .5, ch, ha="center", va="center", fontsize=13, color=ORANGE)
    ax.set(xlim=(-.7, 8.1), ylim=(7.1, -.7))
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "edit_distance")


def draw_lines(ax, city):
    for ln in city.lines[::2]:
        ax.plot(*zip(*(city.xy[s] for s in ln.stops)), color="#94a3b8", lw=.8, zorder=1)


def ends(ax, city, s, t):
    ax.plot(*city.xy[s], marker="o", ms=11, mfc="white", mec=INK, mew=2, zorder=6)
    ax.plot(*city.xy[t], marker="*", ms=17, mfc="white", mec=INK, mew=1.5, zorder=6)


def city_maps():
    from hopline.city import make_city
    from hopline.route import route_v2, route_v3, top_speed
    import hopline.route as R
    city = make_city()
    s, t = city.names.index("Rowan & Dory"), city.names.index("Spruce & Bay")
    fig, ax = plt.subplots(figsize=(6.5, 4.7))
    draw_lines(ax, city)
    ax.scatter(*zip(*city.xy), s=1, color=PALE, zorder=0)
    _, steps = route_v2(city, s, t, 8 * 3600 + 7 * 60)
    for line, u, dep, v, arr in steps:
        if line is None:
            ax.plot(*zip(city.xy[u], city.xy[v]), color=ORANGE, lw=3, ls=":", zorder=5)
            continue
        ln = city.lines[line]
        i, j = ln.stops.index(u), ln.stops.index(v)
        ax.plot(*zip(*(city.xy[x] for x in ln.stops[i:j + 1])), color=BLUE, lw=3, zorder=4)
        ax.plot(*city.xy[u], marker="s", ms=5, mfc="white", mec=BLUE, zorder=5)
    ends(ax, city, s, t)
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "city_map")

    s, t = 15 * 40 + 14, 14 * 40 + 31
    speed = top_speed(city)
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.9))
    for ax, name, run in ((axes[0], "Dijkstra", lambda g: route_v2(g, s, t, 30_000)),
                          (axes[1], "A*", lambda g: route_v3(g, s, t, 30_000, speed))):
        seen = []

        class Watch(list):                        # legs[u] is read once per settled stop
            def __getitem__(self, u):
                seen.append(u)
                return list.__getitem__(self, u)
        plain, city.legs = city.legs, Watch(city.legs)
        run(city)
        city.legs = plain
        ax.scatter(*zip(*city.xy), s=1.5, color=GRAY)
        ax.scatter(*zip(*(city.xy[u] for u in seen)), s=9, color=BLUE, marker="s")
        ends(ax, city, s, t)
        ax.set_title(f"{name}: {len(set(seen)) + 1} settled", fontsize=11)
        ax.set_aspect("equal")
        ax.axis("off")
        print(name, len(set(seen)) + 1)
    fig.tight_layout()
    save(fig, "settled")


def scoreboard():
    fig, ax = plt.subplots(figsize=(6.5, 3))
    for i, (name, us) in enumerate(ROUTER_US):
        scan = "scan," in name
        ax.barh(i, us, color="white" if scan else BLUE, edgecolor=ORANGE if scan else BLUE,
                hatch="//" if scan else "", height=.62)
        ax.text(us * 1.12, i, f"{us / 1000:.3g} ms" if us >= 1000 else f"{us:.3g} µs", va="center")
    ax.set_yticks(range(len(ROUTER_US)), [n for n, _ in ROUTER_US])
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(20, 20_000)
    ax.set_xlabel("median time per trip, microseconds (log scale)")
    save(fig, "scoreboard")


def bloom():
    import hashlib
    from math import log
    n = 20_000
    xs = list(range(2, 21, 2))
    measured = []
    for per in xs:
        m, k = per * n, max(1, round(per * log(2)))
        bits = bytearray(m)

        def spots(item):
            h = hashlib.blake2b(item.encode(), digest_size=16).digest()
            a, b = int.from_bytes(h[:8], "big"), int.from_bytes(h[8:], "big") | 1
            return [(a + i * b) % m for i in range(k)]
        for i in range(n):
            for s in spots(f"in{i}"):
                bits[s] = 1
        trials = 400_000 if per > 12 else 50_000
        measured.append(sum(all(bits[s] for s in spots(f"out{i}")) for i in range(trials)) / trials)
    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.plot(xs, [0.6185 ** x for x in xs], color=ORANGE, ls="--", lw=1.8)
    ax.plot(xs, measured, color=BLUE, marker="o", ls="")
    ax.text(14.6, 2.2e-3, "theory", color=ORANGE)
    ax.text(3.4, 1.2e-2, "measured", color=BLUE)
    ax.set_yscale("log")
    ax.set_xticks(xs)
    ax.set(xlabel="bits per item", ylabel="false positive rate")
    save(fig, "bloom")


if __name__ == "__main__":
    for f in (memory_order, growth, load_factor, heap, rotation, sort_comparisons, edit_distance,
              city_maps, scoreboard, bloom):
        f()
