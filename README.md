# AlgorithmsPE — The "Pro Enough" Guide to Algorithms & Data Structures

A friendly, practical guide to algorithms and data structures for students and working programmers: how to think about cost and correctness, the structures and techniques worth knowing, and a complete trip planner that you build, test and measure one change at a time.

## Files in This Repository

- **[`pro-enough-algorithms-guide.md`](pro-enough-algorithms-guide.md)** — Full Markdown source.
- **[`pro-enough-algorithms-guide.html`](pro-enough-algorithms-guide.html)** — Standalone, offline, print-ready HTML handout.
- **[`pro-enough-algorithms-guide.pdf`](pro-enough-algorithms-guide.pdf)** — Ready-to-share PDF version.
- **[`code/hopline/`](code/hopline/)** — Hopline, the Part 4 trip planner (Python standard library only, with an optional C router).
- **[`code/tests/`](code/tests/)** — Its tests: every fast version is checked against a slow, simple one.
- **[`code/bench/`](code/bench/)** — The scripts behind the timings in the guide.
- **[`code/c/`](code/c/)** — Two C programs: a memory-order experiment and the C connection scan.
- **[`code/sections/`](code/sections/)** — The guide's Python listings as plain files, one per section.
- **[`code/check_guide.py`](code/check_guide.py)** — Runs every listing in the guide and compares the output with what's printed.
- **[`figures/`](figures/)** — SVG figures and `make_figures.py`, the script that regenerates them.

## What's Inside

1. **Part 1: Thinking in Algorithms** — What an algorithm is (and a 90-second history), a small lab, big-O, honest benchmarking, caches, invariants, and testing against a slow version.
2. **Part 2: The Structures** — Dynamic arrays, linked lists, stacks, queues and ring buffers, hash tables in depth, heaps, a complete AVL tree, B-trees, tries and union-find.
3. **Part 3: The Techniques** — Binary search, sorting, two pointers, sliding windows and prefix sums, backtracking, divide and conquer, greedy, dynamic programming, string search and graphs.
4. **Part 4: Hopline, a Trip Planner for Port Ellery** — A made-up city with 1,200 stops and about 400,000 departures: routing, search-as-you-type, caching and live delays, measured before and after each change.
5. **Part 5: The Real World** — Bloom filters and HyperLogLog, external sorting and threads, NP-hard problems, choosing a structure, interviews, and a playbook for when your algorithm is wrong or slow.
6. **Appendix A:** The "Pro Enough" Algorithms Cheat Sheet.
7. **Appendix B:** A–Z Glossary.
8. **Appendix C:** Where to Learn More.
9. **Appendix D:** Answers to the Try It Yourself Problems.

## Try Hopline

```bash
cd code
python3 -m hopline.app "quiett oter lib" "golden fern mus" --at 08:07
make -C c        # optional: builds the C router and the memory experiment
uv run --no-project --python 3.15 --with hypothesis --with pytest python -m pytest tests
```

Needs Python 3.10 or later. The guide's listings were checked on Python 3.15.

## Build

```bash
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-algorithms-guide.md
```

Regenerate the figures with `uv run --no-project --with numpy --with matplotlib python figures/make_figures.py`, and check the listings with `uv run --no-project --python 3.15 --with hypothesis --with sortedcontainers python code/check_guide.py`.

## Read It Online

The latest edition of every guide in the series is at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-algorithms-guide.md` (the HTML and PDF are rebuilt after merging). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
