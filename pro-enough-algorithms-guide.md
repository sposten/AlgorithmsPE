# The "Pro Enough" Guide to Algorithms & Data Structures

**By Sam Posten, ProEnough LLC** · [proenough.com](https://proenough.com) · Edition 1.0 (December 2026) · Free under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Welcome! Algorithms have an image problem. They show up as a scary course, then as a scary interview, and then you get a job and somebody tells you that you'll never use them. All three are misleading. You use algorithms every time you sort a list, look something up in a dictionary or wait for a page that should have been instant. The only question is whether you can see them.

This guide is for students and working programmers who can already write a function and a loop in Python. You don't need a math degree. You do need some patience for tracing small examples by hand, because that's where this subject actually gets learned.

**Pro enough here means** four things: you can look at a problem and name two or three structures that might fit; you can estimate whether an approach will survive real data before you write it; you can argue that your code is correct and then test the argument; and when something is slow, you measure first and fix the right thing. It does not mean reciting a red-black tree deletion from memory. Almost nobody who ships software can, and they're fine.

**How the guide is laid out.** Part 1 is about thinking: cost, honest measurement, and correctness. Part 2 builds the structures: arrays, hash tables, heaps, trees and friends. Part 3 covers the techniques, from binary search to dynamic programming to graphs. Part 4 is the running project: **Hopline**, a trip planner for the made-up city of Port Ellery, with 1,200 stops, about 400,000 departures and 100,000 places to search. It starts correct and slow, and you measure every improvement, including one that made things worse. Part 5 is the real world: probabilistic tricks, data that doesn't fit in memory, problems nobody can solve quickly, how to choose a structure, interviews, and a playbook for when your algorithm is wrong or slow. The appendices are a cheat sheet, a glossary, a reading list and answers to the exercises.

**What was tested.** Every Python listing here was run on Python 3.15, and the output shown is what it printed. Timings came from one Apple M5 Max laptop, taking the best of several runs and, in the benchmark scripts, counting only the program's own CPU time. Your numbers will differ; the *ratios* and the *shapes* are the point.

**Helpful companions:** *The "Pro Enough" Guide to Python* if the language itself is new, *The "Pro Enough" Guide to C* for the memory-layout sections, and *The "Pro Enough" Guide to Discrete Math* for proofs, recurrences and a gentle first look at graphs. None is required.

*Last updated: December 2026. The ideas here are decades old and stable. Library internals, language versions and interview fashions move, so double-check those.*

---

## Part 1: Thinking in Algorithms

<style>p:has(> img:only-child) { break-after: avoid; } .mermaid-figure:has(+ p > em:first-child) { break-after: avoid; }</style>

### 1. What an Algorithm Is (And the 90-Second History Lesson)

An **algorithm** is a finite recipe that turns inputs into outputs, spelled out precisely enough that no step needs judgment. A **data structure** is a way of arranging data so that certain questions become cheap to answer. They come as a pair. A phone book is only useful because it's sorted; the sorting is the structure, and flipping to the middle is the algorithm.

That pairing is the most practical idea in the whole subject: **you rarely make an algorithm fast by typing cleverer loops. You make it fast by arranging the data so the loop isn't needed.**

#### The Same Question, Three Ways

"Does this list contain a duplicate?" Here are three correct answers.

```python
def dup_pairs(xs):                    # compare everyone with everyone
    return any(xs[i] == xs[j]
               for i in range(len(xs)) for j in range(i + 1, len(xs)))

def dup_sorted(xs):                   # arrange the data so duplicates are neighbors
    ys = sorted(xs)
    return any(a == b for a, b in zip(ys, ys[1:]))

def dup_set(xs):                      # arrange the data so "seen it?" is one step
    seen = set()
    for x in xs:
        if x in seen:
            return True
        seen.add(x)
    return False

for f in (dup_pairs, dup_sorted, dup_set):
    print(f.__name__, f([4, 1, 3, 1]), f([4, 1, 3, 2]))
```
```text
dup_pairs True False
dup_sorted True False
dup_set True False
```

With a million distinct items, the first one does about 500 billion comparisons. The third does a million lookups. Same question, same answers, and the difference between "finished before you blinked" and "still running next week."

Notice also what the fast ones *spend*. `dup_sorted` makes a sorted copy; `dup_set` builds a set. Both use extra memory to save time. That trade is everywhere in this guide.

#### The 90-Second Origin Story

1. **Around 300 BC:** Euclid writes down a method for finding the greatest common divisor of two numbers. It's still taught, and still used, making it one of the oldest algorithms in daily service.
2. **Around 825:** the scholar Muhammad ibn Musa al-Khwarizmi writes about calculating with Indian numerals. The Latin form of his name gives us the word "algorithm."
3. **1945:** John von Neumann works out merge sort for a computer that hasn't been built yet. In 1953, IBM's Hans Peter Luhn suggests in an internal memo that you could speed up searching by computing *where* to put things: hashing.
4. **1956–1962, the golden stretch:** shortest paths (Dijkstra, Bellman, Ford), spanning trees (Kruskal, Prim), quicksort (Hoare), and the first self-balancing tree (Adelson-Velsky and Landis). You'll meet every one of these.
5. **1968:** Donald Knuth publishes the first volume of *The Art of Computer Programming* and gives the field its habit of counting steps carefully.
6. **1971–72:** Stephen Cook and Richard Karp show that a large family of practical problems are all secretly equally hard, and that nobody knows a fast method for any of them. More than fifty years later, we still don't (Section 37).

It isn't a finished subject, either. A 2025 paper by Ran Duan and colleagues beat Dijkstra's algorithm in theory on sparse directed graphs, a bound many people had assumed couldn't be broken, and won a best-paper award for it. (In practice, you'll keep using Dijkstra.)

#### The Loop You'll Use All Guide Long

```mermaid
flowchart LR
    B["Simple, slow, correct version"] --> C{"Fast enough for real sizes?"}
    C -->|"yes"| D["Ship it"]
    C -->|"no"| E["Rearrange data, skip repeated work"]
    E --> F["Test against slow version, measure"]
    F --> C
```
*Figure 1. The working loop. The slow version isn't a waste of time: it becomes the referee for the fast one.*

> **Try It Yourself (5 mins):** (a) How many pairs does `dup_pairs` compare for a list of $n$ distinct items? Check your formula for $n = 4$ by hand. (b) Which of the three functions still works if the items can be compared for equality but can't be hashed or ordered? (c) Euclid's method is "replace $(a, b)$ with $(b, a \bmod b)$ until $b$ is 0." Run it by hand on 252 and 105.

### 2. Your Lab: Python, a Timer and a Little C

You need surprisingly little to study algorithms properly: a language you can think in, a way to time things, and a way to check answers.

**Python** is the main language, because it reads like pseudocode. If you use `uv` (the Python guide covers it), you can run everything here without installing anything permanently:

```bash
uv run --no-project --python 3.15 --with hypothesis --with sortedcontainers python
```

Python hides memory from you, though, and memory is half the story of performance. So a few sections use small **C** programs to show what the machine is really doing. You need a C compiler (`cc --version` to check) only if you want to run those.

The repository for this guide has everything ready to run:

| Folder | What's in it |
| :--- | :--- |
| `code/hopline/` | The Part 4 trip planner |
| `code/tests/` | Its tests: every fast version against a slow one |
| `code/bench/` | The scripts behind every timing in the guide |
| `code/c/` | The C programs, with a `Makefile` |
| `code/sections/` | The listings from each section as plain `.py` files |

#### A Tiny Benchmark Helper

Timing one call of a fast function mostly measures the clock. This helper repeats the call until the clock has something to measure, then keeps the best of five rounds:

```python
from time import perf_counter

def best(f, repeat=5, min_time=0.02):
    """Fastest observed time for one call of f(), in seconds."""
    n = 1
    while True:
        t = perf_counter()
        for _ in range(n):
            f()
        t = perf_counter() - t
        if t >= min_time:
            break
        n *= 2
    fastest = t / n
    for _ in range(repeat - 1):
        t = perf_counter()
        for _ in range(n):
            f()
        fastest = min(fastest, (perf_counter() - t) / n)
    return fastest

xs = list(range(100_000))
s = set(xs)
print(f"list: {best(lambda: -1 in xs) * 1e6:8.3f} us")
print(f"set:  {best(lambda: -1 in s) * 1e6:8.3f} us")
```
<!-- timing -->
```text
list:  324.167 us
set:     0.014 us
```

Why the *best* and not the average? Because noise only ever adds time. Another program waking up can make your function look slower, but nothing makes it faster than it really is. The minimum is the least contaminated number you have. (When you care about what *users* feel, rather than which code is better, look at the median and the slowest few percent instead. Different question, different statistic.)

Python also ships `python -m timeit`, which does the same job from the command line.

> **Try It Yourself (5 mins):** Run the helper on `-1 in xs` for lists of 10, 1,000 and 100,000 items, and on sets of the same sizes. Which column grows? Then time `0 in xs` for the big list. Why is it so different from `-1 in xs`?

### 3. Big-O: How Cost Grows

Big-O answers one question: **when the input gets bigger, how much worse does this get?** It ignores your computer's speed and the constant factors, and keeps only the shape. *The "Pro Enough" Guide to Discrete Math* has the formal definitions; here's the working version.

Count the basic steps as a function of the input size $n$, keep the fastest-growing term, and drop its coefficient. If a function does $3n^2 + 10n + 5$ steps, it's $O(n^2)$. At $n = 1{,}000$ the $3n^2$ term is 3,000,000 and everything else is about 10,000, so the leading term is the story.

| Growth | Name | Double the input and the time… | Feels like |
| :--- | :--- | :--- | :--- |
| $O(1)$ | constant | stays put | array index, dict lookup |
| $O(\log n)$ | logarithmic | grows by one small step | binary search |
| $O(n)$ | linear | doubles | reading everything once |
| $O(n \log n)$ | linearithmic | slightly more than doubles | a good sort |
| $O(n^2)$ | quadratic | quadruples | every pair |
| $O(2^n)$ | exponential | gets *squared* | every subset |

#### Reading Cost Off the Code

Four rules cover most of what you'll read:

- **One after another: add,** and the bigger one wins.
- **One inside another: multiply.** Watch for hidden inner loops: `x in some_list`, `some_list.insert(0, x)`, slicing, and string `+=` can all walk the whole thing.
- **Cut in half each time: $\log n$.** A million halves down to one in 20 steps, a billion in 30.
- **Recursion: draw the tree.** Work per level times number of levels.

Here's the hidden-loop trap, counted rather than timed:

```python
class Counted(int):
    checks = 0
    def __eq__(self, other):
        Counted.checks += 1
        return int(self) == int(other)
    __hash__ = int.__hash__

def unique_slow(xs):
    out = []
    for x in xs:
        if x not in out:              # looks like one step; it's a loop
            out.append(x)
    return out

for n in (100, 200, 400):
    Counted.checks = 0
    unique_slow([Counted(i) for i in range(n)])
    print(n, Counted.checks)
```
```text
100 4950
200 19900
400 79800
```

One visible loop, but doubling $n$ quadruples the comparisons: 4,950 is exactly $100 \cdot 99 / 2$. That's $O(n^2)$ hiding inside a two-word expression.

#### Best, Worst, Average, Amortized

The same code can have several honest answers:

- **Worst case:** the guarantee. Use it when an attacker or a deadline is involved.
- **Average (expected) case:** over typical or randomized inputs. Hash tables live here.
- **Amortized:** the average over a *sequence* of operations, where rare expensive ones are paid for by many cheap ones. It isn't luck; it's bookkeeping. Section 7 shows it with real numbers.
- **Space:** memory counts too. "Fast" that needs 200 GB isn't.

#### What Big-O Leaves Out

Big-O tells you who wins *eventually*. It doesn't say when eventually starts. An $O(n)$ scan of ten items routinely beats an $O(1)$ hash lookup in a compiled language, because scanning ten neighbors in memory is nearly free. Constants, memory layout and the actual size of your $n$ all matter. Which brings us to measuring.

> [!TIP]
> **Estimate before you code.** Figure on very roughly 10 to 50 million simple steps per second in plain Python, and somewhere around a billion in C. Plug your real $n$ into your big-O. If $n^2$ is $10^{10}$, you already know the answer: several minutes to a quarter of an hour in Python. Go find a better idea first.

> **Try It Yourself (8 mins):** Give the big-O of each. (a) `for x in xs: for y in ys: ...` with lengths $n$ and $m$. (b) `while n > 1: n //= 2`. (c) `for i in range(n): s = s + "x"`, assuming each `+` copies the string. (d) `sorted(xs)[0]`, and a better way to get the same value. (e) A function takes 2 seconds at $n = 10{,}000$ and is $O(n^2)$. Roughly how long at $n = 50{,}000$?

### 4. Measuring Honestly

Theory narrows the choices. Measurement decides. Most bad performance work comes from skipping one of the two.

#### The Doubling Test

You don't need to derive the big-O of code you've been handed. Double the input and look at the ratio:

<!-- timing -->
```text
count pairs that sum to zero        sorted() on random floats
   n = 500      2.34 ms                n = 100,000   7.66 ms
   n = 1,000    9.61 ms   (x4.1)       n = 200,000   16.6 ms   (x2.2)
   n = 2,000    44.6 ms   (x4.6)       n = 400,000   36.0 ms   (x2.2)
```

A ratio near 2 means linear or close to it. Near 4 means quadratic. Near 8 means cubic. The slight excess over 2 in the right column is the $\log n$ in $n \log n$, plus bigger data spilling out of the fast parts of memory.

#### The Machine Has Opinions: Cache

Here's the experiment that changes how people think about data structures. `code/c/memory.c` adds up the same 16.8 million numbers four ways. Every version is $O(n)$ and does the same additions. Only the *order in memory* changes:

![Bar chart of nanoseconds per item for four ways to sum the same numbers: array in order is fastest, linked list with shuffled nodes is slowest by a factor of about a thousand](figures/memory_order.svg)

*Figure 2. Same additions, same big-O, about a thousandfold spread. Best of five runs on an M5 Max; the scale is logarithmic.*

The reason is **cache**. Main memory is slow and far away, so the processor keeps recently used data in small, fast memories nearby. Data moves in chunks called **cache lines** (128 bytes on this Mac, 64 on most PCs). Walk through an array in order and each trip to memory brings the next several items along for free; the hardware also notices the pattern and fetches ahead. Follow pointers to random places and nearly every step is a fresh trip, and the processor can't even start the next one until the current pointer arrives.

That last detail is why the shuffled *list* is so much worse than the shuffled *array*: in the array case the processor can see many upcoming indexes and fetch several at once. In the list, each address is hidden inside the previous node.

**The lesson to keep:** among structures with similar big-O, prefer the one whose data sits side by side.

#### Ways to Fool Yourself

- **Timing the setup.** Build the input outside the timed region.
- **Letting the test change the input.** Sorting a list in place, then timing the sort again, times sorting sorted data.
- **Friendly inputs.** Random data hides worst cases. Also try sorted, reversed, all-equal, and real data.
- **Tiny inputs.** If your real $n$ is a million, results at 100 tell you little.
- **Optimizing what isn't slow.** Profile first. In Python, `python -m cProfile -s cumulative yourscript.py` shows where the time went; the Python guide goes deeper.
- **A busy machine.** Close things, repeat, keep the best. If you can't get a quiet machine, `time.process_time()` counts only your own program's CPU time, which helps a lot (though it won't see time spent waiting for a disk or a network).

> **Try It Yourself (8 mins):** (a) A function takes 0.8 s, 1.7 s and 3.5 s as $n$ doubles twice. What growth do you suspect? (b) Why does `best(lambda: xs.sort())` lie to you? How would you fix it, and what does the fix now include in the timing? (c) If you have a C compiler, run `make -C code/c && code/c/bin/memory`. What's the ratio between your fastest and slowest line?

### 5. Invariants: Knowing It's Right

Testing shows that code worked on the inputs you tried. An **invariant** is how you know it works on the rest. It's a statement that's true every time the loop comes around, and it turns "I think this works" into an argument.

You need three things:

1. **It starts true,** before the first pass.
2. **Each pass keeps it true.**
3. **When the loop stops, it gives you the answer.** And you have to show it *does* stop: some quantity shrinks every time and can't go below zero.

If you've met proof by induction, this is that, wearing work clothes.

#### A Worked Example: Partition in One Pass

Rearrange a list so that everything less than a pivot comes first, then everything equal, then everything greater. One pass, no extra list. (Dijkstra posed it as sorting a flag with three stripes.)

The invariant is a picture. At every moment the list is four zones:

```text
 0          low          i           high         n
 |  < pivot  |  = pivot  |  unknown  |  > pivot   |
```

Now the code nearly writes itself. Look at the first unknown item and move it to its zone:

```python
def partition3(xs, pivot):
    low, i, high = 0, 0, len(xs)
    while i < high:                              # the unknown zone isn't empty
        if xs[i] < pivot:
            xs[low], xs[i] = xs[i], xs[low]
            low += 1
            i += 1
        elif xs[i] > pivot:
            high -= 1
            xs[i], xs[high] = xs[high], xs[i]    # don't advance i: what came back is unknown
        else:
            i += 1
    return low, high

xs = [5, 9, 1, 5, 7, 2, 5, 8]
print(partition3(xs, 5), xs)
```
```text
(2, 5) [1, 2, 5, 5, 5, 7, 8, 9]
```

- **Starts true:** all the zones are empty except "unknown," which is everything.
- **Stays true:** check each branch against the picture. In the `<` branch, `xs[low]` is the first of the "equal" zone (or the item itself), so the swap grows the first zone and slides the second along by one. In the `>` branch, the item that arrives from `high` hasn't been examined, so `i` must stay. That comment marks the bug nearly everyone writes first.
- **Stops, and is useful when it does:** every pass shrinks `high - i` by exactly one. When it reaches zero there's no unknown zone left.

#### Put It in the Code

You can make Python check an invariant while you're developing:

```python
def zones_ok(xs, pivot, low, i, high):
    return (all(x < pivot for x in xs[:low]) and
            all(x == pivot for x in xs[low:i]) and
            all(x > pivot for x in xs[high:]))
```

Drop `assert zones_ok(xs, pivot, low, i, high)` at the top of the loop, run a few hundred random inputs, then take it out, since it makes each pass $O(n)$. If you do nothing else from this section, write the invariant as a one-line comment above any loop you had to think about. Your reviewers will thank you, and one of them will be you.

> **Try It Yourself (8 mins):** (a) State an invariant for the loop `m = xs[0]; for x in xs[1:]: m = max(m, x)`. (b) In `partition3`, change the `>` branch so that it also does `i += 1`. Find a three-item list that ends up out of order with pivot 5. (c) Euclid's algorithm keeps one thing the same on every pass. What? Why does it stop?

### 6. Testing Against the Slow Version

The best test for a fast algorithm is a slow one. The slow version is short, obvious and hopeless on big data, which is fine, because bugs nearly always show up on tiny inputs. Generate thousands of small random cases and demand that the two agree.

This is called **differential testing**, and the slow version is the **oracle**. Pair it with a **property-based testing** library and you get something better than random testing: when a case fails, the library shrinks it to the smallest example that still fails.

Python's library for this is **Hypothesis**. Here's a plausible attempt at "the largest total you can get from a run of neighbors in a list," with a bug in it:

```python
from hypothesis import find, strategies as st

def best_run_slow(xs):                       # the oracle: try every run
    return max(sum(xs[i:j]) for i in range(len(xs))
               for j in range(i + 1, len(xs) + 1))

def best_run(xs):                            # one pass, and subtly wrong
    best = here = 0
    for x in xs:
        here = max(0, here + x)
        best = max(best, here)
    return best

print(best_run([3, -5, 4, -1, 2]), best_run_slow([3, -5, 4, -1, 2]))
lists = st.lists(st.integers(), min_size=1)
print(find(lists, lambda xs: best_run(xs) != best_run_slow(xs)))
```
```text
5 5
[-1]
```

Our hand-picked example passed. The machine needed a moment to answer: *what about a list where everything is negative?* The fast version says 0, as if an empty run were allowed. The slow version says $-1$. Neither is "wrong" until you decide what the problem actually is, and that's the real gift: the tool found a hole in the **specification**, not just the code.

If a run must have at least one item, the fix is:

```python
def best_run_fixed(xs):                      # known as Kadane's algorithm
    best = here = xs[0]
    for x in xs[1:]:
        here = max(x, here + x)              # best run that ends exactly here
        best = max(best, here)
    return best
```

In a real test suite you'd use `@given` and let `pytest` run it:

```python
from hypothesis import given

@given(lists)
def test_best_run(xs):
    assert best_run_fixed(xs) == best_run_slow(xs)

test_best_run()                              # silence means a hundred cases agreed
```

#### When There's No Oracle

Sometimes even the slow version is hard to write. Check **properties** instead:

- **Round trips:** decompress(compress(x)) equals x.
- **Shape of the answer:** a sort's output is in order *and* is a rearrangement of the input. (Check both. A "sort" that returns `[]` is always in order.)
- **The answer checks out:** the route returned really does connect A to B, and really does take the time it claims.
- **Doing it twice changes nothing:** sorting a sorted list, removing duplicates twice.
- **Different order, same result:** insert the same keys shuffled and a set should end up equal.

> [!TIP]
> **Keep values small on purpose.** Lists of random 64-bit integers almost never contain duplicates, so they never test your duplicate handling. `st.integers(0, 5)` finds bugs that huge ranges miss.

> **Try It Yourself (10 mins):** (a) Write two properties that together fully pin down "returns the $k$ smallest items of a list, sorted." (b) Use `find` to get the smallest list that Section 5's broken `partition3` (with the extra `i += 1`) leaves out of order for pivot 0. (c) Trace `best_run_fixed` on `[2, -3, 4, -1, 2, -5, 3]`, writing down `here` and `best` at each step.

## Part 2: The Structures

### 7. Arrays and Dynamic Arrays

The array is the structure everything else gets compared to, and it wins more often than people expect. An **array** is a block of memory holding equal-sized slots side by side. To find slot $i$, the machine computes `start + i * slot_size`. One multiply, one add, done: that's why indexing is $O(1)$ no matter how long the array is.

The price is rigidity. The slots must be contiguous, so inserting at the front means shifting everything over, and growing past the end means finding a bigger block and copying.

#### How a List Grows for Free (Almost)

Python's `list`, C++'s `vector`, Java's `ArrayList` and Rust's `Vec` are all **dynamic arrays**: an array with some spare room at the end. Append into the spare room and it's one step. When the room runs out, allocate a bigger block, copy everything, and carry on.

How much bigger? Here's a dynamic array that counts its own copying, so you can compare "add ten slots each time" with "double it":

```python
class DynArray:
    def __init__(self, grow):
        self.grow, self.slots, self.size, self.copies = grow, [None], 0, 0

    def append(self, x):
        if self.size == len(self.slots):
            bigger = [None] * self.grow(len(self.slots))
            for i in range(self.size):
                bigger[i] = self.slots[i]
            self.copies += self.size
            self.slots = bigger
        self.slots[self.size] = x
        self.size += 1

for n in (1_000, 2_000, 4_000):
    plus10, double = DynArray(lambda c: c + 10), DynArray(lambda c: 2 * c)
    for i in range(n):
        plus10.append(i)
        double.append(i)
    print(f"n={n}: +10 slots {plus10.copies:7} copies   doubling {double.copies:5} copies")
```
```text
n=1000: +10 slots   49600 copies   doubling  1023 copies
n=2000: +10 slots  199200 copies   doubling  2047 copies
n=4000: +10 slots  798400 copies   doubling  4095 copies
```

Adding a fixed amount gives quadratic copying: double $n$, quadruple the work. Doubling keeps the total below $2n$, forever.

**Why doubling works.** The copies happen at sizes 1, 2, 4, 8, and so on up to less than $n$. Each term is more than all the earlier ones combined, so the sum is under $2n$. Spread over $n$ appends, that's fewer than two copies each. Any single append might be slow; a run of them can't be. That's what $O(1)$ **amortized** means: a guarantee about the total, with no luck involved.

A nice way to see it is prepayment. Charge every append three coins: one to write itself, and two saved. By the time the array is full, the half that arrived since the last growth has saved enough coins to move everybody.

![Two step plots of total copies against number of appends: adding ten slots at a time curves upward steeply while doubling stays below the line 2n](figures/growth.svg)

*Figure 3. Total copying as a list grows. Fixed-size growth curves away; doubling stays under $2n$.*

The factor doesn't have to be 2. Any constant factor above 1 gives the same guarantee, with a different balance of wasted room and copying. CPython grows by roughly an eighth, which wastes less memory.

#### What Costs What

| Operation on a list of $n$ | Cost | Why |
| :--- | :--- | :--- |
| `xs[i]`, `xs[i] = v`, `len(xs)` | $O(1)$ | arithmetic |
| `xs.append(v)`, `xs.pop()` | $O(1)$ amortized | spare room at the end |
| `xs.insert(0, v)`, `xs.pop(0)`, `del xs[0]` | $O(n)$ | shift everything |
| `v in xs`, `xs.index(v)`, `min(xs)` | $O(n)$ | look at everything |
| `xs[a:b]` | $O(b - a)$ | slices copy |
| `xs += ys` | $O(\text{len(ys)})$ amortized | append them all |

Two tricks worth knowing. If order doesn't matter, you can delete from the middle in $O(1)$: move the last item into the hole, then pop the end. And if you're filtering, build a new list rather than deleting one at a time, which is quadratic.

#### Lists of Pointers vs. Real Arrays

A Python list is an array of *references*; the objects live elsewhere. That's flexible, and it costs memory and cache misses. When you have a million plain numbers, `array.array` or NumPy stores the numbers themselves, side by side. Same big-O, far less memory, and with NumPy's compiled loops, often dozens of times faster.

> **Try It Yourself (8 mins):** (a) With capacity starting at 1 and doubling, how many total copies happen while appending 10 items? Check with `DynArray`. (b) What goes wrong if an array *shrinks* to half as soon as it's half empty? Describe a sequence of appends and pops that makes every step expensive, and a rule that fixes it. (c) Write `remove_unordered(xs, i)` that runs in $O(1)$.

### 8. Linked Lists (And Why They Usually Lose)

A **linked list** gives up the block. Each item lives in its own **node**, holding a value and a pointer to the next node. Inserting is just redirecting a pointer or two, so nothing has to shift.

```mermaid
flowchart LR
    H["head"] --> A["7 | next"]
    A --> B["3 | next"]
    B --> C["9 | next"]
    C --> N["none"]
```
*Figure 4. A singly linked list. Every arrow is a possible trip to main memory.*

On paper it looks great: $O(1)$ insertion anywhere! In practice, three things spoil it:

1. **Getting there costs $O(n)$.** Inserting in the middle is $O(1)$ only if you already hold the right node. Finding it means walking.
2. **The walk is slow.** Figure 2's last bar is a linked list with scattered nodes.
3. **Overhead.** A pointer or two per item, plus the allocator's bookkeeping. In C, a list of 4-byte integers can easily use four or more times the memory of the array.

So the honest default is: **use a dynamic array until you can name the reason not to.** Even inserting in the middle of a sorted array of a few thousand items is typically quick, because shifting a contiguous block is what hardware does best. (On our test machine, `insort` at the very front of a 100,000-item Python list takes about 25 microseconds.)

#### Where They Earn Their Keep

Linked lists win when you **already hold a pointer to the node** and need to unhook it or move it without disturbing anything else:

- **LRU caches:** a dictionary finds the node, the list tracks how recently it was used. You'll build one in Section 32.
- **Operating-system queues and memory allocators,** where the links live inside the objects themselves ("intrusive" lists) and no extra allocation is needed.
- **Hash-table chains,** where each list is a couple of items long.

#### The Sentinel Trick

Pointer code is famous for edge cases: empty list, first node, last node. A **sentinel** (a dummy node that's always present) removes nearly all of them. Make the list a ring through the sentinel, and every real node always has a neighbor on both sides:

```python
class Node:
    __slots__ = ("value", "prev", "next")

class Ring:
    def __init__(self):
        self.end = Node()
        self.end.prev = self.end.next = self.end      # empty: points at itself

    def push_front(self, value):
        node = Node()
        node.value, node.prev, node.next = value, self.end, self.end.next
        node.prev.next = node.next.prev = node
        return node                                   # the caller keeps this handle

    def unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def __iter__(self):
        node = self.end.next
        while node is not self.end:
            yield node.value
            node = node.next

ring = Ring()
handles = {name: ring.push_front(name) for name in "abcd"}
ring.unlink(handles["b"])                             # O(1): no searching
print(list(ring))
```
```text
['d', 'c', 'a']
```

No `if` statement anywhere in `push_front` or `unlink`. When you see pointer code full of special cases, a sentinel is usually the cure.

#### Two Pointers on a List

Reversing a list and finding a loop are the two classic drills, mostly because they check whether you can keep track of who points where. Loop detection is the charming one: send two walkers, one twice as fast. If there's a loop, the fast one laps the slow one; if not, it falls off the end. No extra memory needed. It's known as Floyd's cycle-finding algorithm.

> **Try It Yourself (10 mins):** (a) Write `reverse(head)` for a singly linked list where each node is a Python list `[value, next_node]`. (b) Write `has_loop(head)` with two walkers. (c) Why does the fast walker always catch the slow one, rather than jumping over it forever?

### 9. Stacks, Queues, Deques and Ring Buffers

These four are less about storage and more about **who gets out next**. Restricting access is a feature: it makes code easier to reason about.

- **Stack:** last in, first out. A pile of plates. Undo history, function calls, matching brackets, depth-first search.
- **Queue:** first in, first out. A checkout line. Job queues, breadth-first search, anything fair.
- **Deque** ("deck"): in and out at both ends. Sliding windows, work stealing.
- **Priority queue:** most important out first. It gets its own section (12).

In Python, a `list` is a perfectly good stack (`append` and `pop`). It's a terrible queue:

<!-- timing -->
```text
take from the front, add to the back
            n     list.pop(0)     deque.popleft()
        1,000         92.4 ns             22.0 ns
      100,000         11.6 us             23.3 ns
    1,000,000          117 us             23.6 ns
```

`list.pop(0)` shifts everything down. `collections.deque` doesn't. It's the most common accidental quadratic in Python code, and the fix is an import.

#### A Stack at Work: Matching Brackets

```python
def balanced(text):
    match = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in match:
            if not stack or stack.pop() != match[ch]:
                return False
    return not stack                      # anything left was never closed

print([balanced(t) for t in ("f(a[1], {2})", "(]", "((", ")")])
```
```text
[True, False, False, False]
```

The invariant: *the stack holds exactly the brackets that are open right now, innermost on top.* Every expression parser is an elaboration of this idea; *The "Pro Enough" Guide to Compiler Design* takes it all the way.

#### Building a Queue From an Array: the Ring Buffer

You can have a fast queue in a plain array by letting it wrap around. Keep the position of the front and a count. When you run off the end, continue at slot 0:

```python
class RingBuffer:
    def __init__(self, capacity):
        self.slots, self.head, self.count = [None] * capacity, 0, 0

    def push(self, x):
        if self.count == len(self.slots):
            raise OverflowError("full")
        self.slots[(self.head + self.count) % len(self.slots)] = x
        self.count += 1

    def pop(self):
        if self.count == 0:
            raise IndexError("empty")
        x = self.slots[self.head]
        self.slots[self.head] = None          # let go of the reference
        self.head = (self.head + 1) % len(self.slots)
        self.count -= 1
        return x

q = RingBuffer(4)
for x in "abcd":
    q.push(x)
q.pop(), q.pop()
q.push("e")
print(q.slots, "front is slot", q.head)
```
```text
['e', None, 'c', 'd'] front is slot 2
```

Fixed memory, no allocation after startup, everything contiguous. That's why ring buffers are everywhere in audio drivers, network cards, embedded firmware and logging. Storing a **count** rather than a second pointer also dodges a classic ambiguity: with only head and tail positions, "full" and "empty" look identical.

When the buffer is full, you have to choose: refuse, wait, drop the newest, or overwrite the oldest. There's no neutral option, so choose on purpose. A security camera wants to overwrite the oldest. A payment queue really doesn't.

> **Try It Yourself (8 mins):** (a) Change `RingBuffer.push` to overwrite the oldest item when full. (b) Build a queue out of two stacks: push onto one; when the other is empty, pour the first into it. Why is that $O(1)$ amortized? (c) `collections.deque(maxlen=3)` is a ring that overwrites. What does it hold after appending 1 through 5?

### 10. Hash Tables: Finding Things Without Looking

If you learn one structure deeply, make it this one. A **hash table** answers "have I seen this?" and "what goes with this key?" in roughly constant time, however big it gets. Python's `dict` and `set`, JavaScript's `Map`, Java's `HashMap` and Go's `map` are all hash tables, and a great deal of everyday "make it faster" work consists of putting something in one.

#### The Idea

An array is instant if you know the index. So compute the index *from the key*. A **hash function** turns any key into a big, scrambled-looking integer; take it modulo the table size and you have a slot. To look the key up later, compute the same slot and go straight there. No searching: you already know where it would be.

The catch is that two keys can land in the same slot. That's a **collision**, and it isn't rare. By the same math as shared birthdays, just 23 keys in a 365-slot table collide more often than not. Every hash table is really a strategy for handling collisions. There are two families:

- **Chaining:** each slot holds a small list of everything that landed there. Simple and forgiving. *The "Pro Enough" Guide to C* builds one from scratch.
- **Open addressing:** one item per slot, all in one flat array. If your slot is taken, follow a fixed rule to try others. Better for the cache, fussier to get right.

We'll build the second kind. The simplest rule, **linear probing**, is "try the next slot."

```python
EMPTY, GONE = object(), object()

class HashMap:
    def __init__(self):
        self.keys, self.vals = [EMPTY] * 8, [None] * 8
        self.live = self.used = 0              # used counts GONE markers too

    def _find(self, key):
        """(slot holding key, True) or (slot where it should go, False)."""
        mask = len(self.keys) - 1              # size is a power of 2, so & works like %
        i, spare = hash(key) & mask, None
        while True:
            k = self.keys[i]
            if k is EMPTY:
                return (i if spare is None else spare), False
            if k is GONE:
                spare = i if spare is None else spare
            elif k == key:
                return i, True
            i = (i + 1) & mask

    def __setitem__(self, key, val):
        i, found = self._find(key)
        if not found:
            self.live += 1
            self.used += self.keys[i] is EMPTY
        self.keys[i], self.vals[i] = key, val
        if 3 * self.used > 2 * len(self.keys):  # keep a third of the slots empty
            self._rebuild()

    def __getitem__(self, key):
        i, found = self._find(key)
        if not found:
            raise KeyError(key)
        return self.vals[i]

    def __delitem__(self, key):
        i, found = self._find(key)
        if not found:
            raise KeyError(key)
        self.keys[i], self.vals[i] = GONE, None
        self.live -= 1

    def _rebuild(self):
        old = [(k, v) for k, v in zip(self.keys, self.vals)
               if k is not EMPTY and k is not GONE]
        size = 8
        while size < 3 * len(old):
            size *= 2
        self.keys, self.vals = [EMPTY] * size, [None] * size
        self.live = self.used = 0
        for k, v in old:
            self[k] = v

m = HashMap()
for word in "the cat sat on the mat the end".split():
    try:
        m[word] += 1
    except KeyError:
        m[word] = 1
print(m["the"], m["cat"], m.live, len(m.keys))
```
```text
3 1 6 32
```

That's a complete, resizable hash map in about fifty lines. Three parts deserve a second look.

**Why the search may stop at an empty slot.** The invariant is: *between a key's home slot and where it actually sits, there are no empty slots.* So hitting an empty one proves the key isn't there.

**Why deletion leaves a marker.** If you simply emptied a slot, you'd break that invariant for keys that had stepped past it, and they'd vanish. The `GONE` marker (usually called a **tombstone**) says "keep looking." Tombstones pile up, though, which is why `used` counts them and rebuilding sweeps them out.

**Why the table must never fill.** With no empty slot, a search for a missing key would circle forever.

Let's referee it against the real thing:

```python
from hypothesis import given, strategies as st

@given(st.lists(st.tuples(st.booleans(), st.integers(0, 40))))
def test_against_dict(steps):
    mine, real = HashMap(), {}
    for adding, key in steps:
        if adding:
            mine[key] = real[key] = len(real)
        elif key in real:
            del mine[key], real[key]
        assert mine.live == len(real)
        assert all(mine[k] == v for k, v in real.items())

test_against_dict()
```

> **Try It Yourself (10 mins):** (a) Small integers hash to themselves in Python. In an 8-slot table with linear probing, insert 3, 11, 19, 4 and say which slot each lands in. (b) Now delete 11 *without* a tombstone, just emptying the slot. Which later lookups break? (c) Add a `__contains__` method to `HashMap`.

### 11. Hash Tables in the Real World

You now have a working hash map. This section is about why yours slows down when it's crowded, what production tables do differently, and how a hash table once became a security hole.

#### Load Factor: How Full Is Too Full?

The **load factor** is items divided by slots. It decides everything about speed:

```python
import random

def average_probes(load, size=1 << 14, seed=1):
    """Average slots examined when looking up a missing key, linear probing."""
    rng = random.Random(seed)
    full = [False] * size
    for _ in range(int(load * size)):
        i = rng.randrange(size)
        while full[i]:
            i = (i + 1) % size
        full[i] = True
    total = 0
    for start in range(size):
        i = start
        while full[i]:
            i = (i + 1) % size
        total += (i - start) % size + 1
    return total / size

for load in (0.25, 0.5, 0.67, 0.8, 0.9, 0.95):
    print(f"{load:4.0%} full: {average_probes(load):6.1f} probes")
```
```text
 25% full:    1.4 probes
 50% full:    2.5 probes
 67% full:    5.0 probes
 80% full:   12.5 probes
 90% full:   50.9 probes
 95% full:  168.7 probes
```

Fine, fine, fine, cliff. Occupied slots clump together, and a clump grows faster the bigger it gets, because anything that lands anywhere in it extends it. So tables resize well before they're full. CPython's dict resizes at two-thirds.

![Line chart of probes per failed lookup against load factor: linear probing, a solid line with round markers, shoots up past 80 percent full, while chaining, a dashed line with square markers, rises gently](figures/load_factor.svg)

*Figure 5. Measured probes for a missing key. Linear probing is excellent until about 70 to 80 percent full, then falls off a cliff. Chaining degrades gently but pays for a pointer hop at every step.*

#### What Real Tables Do

- **CPython's `dict`** uses open addressing, but it doesn't step to the next slot. It follows a scrambled sequence that gradually mixes in the upper bits of the hash, which breaks up clumps. Since Python 3.6 it also stores the entries in a separate dense array in insertion order, with the hash slots holding small indexes into it. That's why dicts remember their order.
- **Swiss tables** (from Google's Abseil library) keep one extra byte per slot with a few bits of the hash, and check a whole group of slots at once with vector instructions. That lets them run much fuller. Rust's standard `HashMap` has used this design since 1.36, and Go's built-in map since 1.24.
- **Java's `HashMap`** uses chaining, and converts a chain into a balanced tree if it grows too long.

And research is still alive here. In 2025, Farach-Colton, Krapivin and Kuszmaul showed that open addressing can work better when nearly full than a forty-year-old conjecture said was possible.

#### What Makes a Good Key

Three rules, and breaking any of them gives you bugs that look like hauntings:

1. **Equal keys must have equal hashes.** Define `__eq__` on a class and you must define a matching `__hash__`.
2. **A key's hash must not change while it's in the table.** Mutate it and it's filed under its old address. That's why Python refuses to use lists as keys. Use a tuple or a frozen dataclass.
3. **Similar keys should land far apart.** Real data is full of patterns, and a weak hash turns patterns into clumps.

#### Hash Flooding

If an attacker can predict your hash function, they can send thousands of keys that all collide. Each insert then walks past all the previous ones, and $n$ inserts cost $n^2$. In December 2011, Alexander Klink and Julian Wälde showed that a modest web request full of colliding form fields could tie up a server's CPU, across many popular languages at once.

You can watch it happen. Python integers aren't scrambled, so it's easy to build colliding ones for our `HashMap`:

```python
def total_probes(keys, size=1 << 12):
    slots, probes = [None] * size, 0
    for k in keys:
        i = hash(k) % size
        while slots[i] is not None:
            i, probes = (i + 1) % size, probes + 1
        slots[i] = k
    return probes

rng = random.Random(1)
print("random keys:   ", total_probes(rng.sample(range(10**9), 2000)))
print("colliding keys:", total_probes([k << 12 for k in range(2000)]))
```
```text
random keys:    856
colliding keys: 1999000
```

The defense is to make the hash **unpredictable**: mix in a secret random number chosen when the program starts. Python does this for strings and bytes, using a keyed function called SipHash. It's also why `hash("cat")` differs from one run to the next, and why you should never save those values to disk or depend on the order of a `set` of strings.

> [!WARNING]
> **These hashes are not for passwords or signatures.** Hash-table hashes are built for speed. For fingerprints use SHA-256 (`hashlib`); for passwords use a deliberately slow password hash. The Cybersecurity Primer explains why.

#### Hash Table or Not?

Hash tables answer *exact* questions: is it there, what goes with it. They know nothing about order. "The next key after this one," "everything between A and F," "the smallest": all of those need something sorted. That's the rest of Part 2.

> **Try It Yourself (8 mins):** (a) Group a list of words into anagram sets with one dictionary. What do you use as the key? (b) A colleague's class defines `__eq__` but not `__hash__`, and using it in a set raises `TypeError`. Why is that better than the alternative? (c) Given a list of numbers and a target, find two that add up to it in one pass.

### 12. Heaps and Priority Queues

Sometimes you don't need everything sorted. You just need the *next* one: the most urgent job, the nearest unexplored stop, the earliest event. A **heap** gives you exactly that and doesn't waste effort ordering the rest.

A **binary heap** is a binary tree with one rule: **every parent is less than or equal to its children** (for a min-heap). The smallest item is always at the top. Siblings can be in any order; that looseness is what makes it cheap.

The delightful part is the storage. Fill the tree level by level with no gaps, and you can lay it out in a plain array with no pointers. The children of slot $i$ are at $2i+1$ and $2i+2$, and the parent is at $(i-1)//2$.

![A seven-node heap drawn as a tree above the same seven values in a row of array slots, with each tree node labeled by its array index](figures/heap.svg)

*Figure 6. One heap, two views. The array is the real thing; the tree is how you think about it.*

#### Push and Pop

To **push**, put the new item at the end and let it bubble up while it's smaller than its parent. To **pop**, take the top, move the last item into the hole, and let it sink, always swapping with the *smaller* child. Both follow one path in a tree of height $\log_2 n$.

```python
def heap_push(h, x):
    h.append(x)
    i = len(h) - 1
    while i > 0 and h[i] < h[(i - 1) // 2]:
        parent = (i - 1) // 2
        h[i], h[parent] = h[parent], h[i]
        i = parent

def sink(h, i, n):
    while True:
        small = i
        for child in (2 * i + 1, 2 * i + 2):
            if child < n and h[child] < h[small]:
                small = child
        if small == i:
            return
        h[i], h[small] = h[small], h[i]
        i = small

def heap_pop(h):
    top, last = h[0], h.pop()
    if h:
        h[0] = last
        sink(h, 0, len(h))
    return top

h = []
for x in [5, 3, 8, 1, 9, 2, 7]:
    heap_push(h, x)
print(h)
print([heap_pop(h) for _ in range(7)])
```
```text
[1, 3, 2, 5, 9, 8, 7]
[1, 2, 3, 5, 7, 8, 9]
```

#### Building One in Linear Time

Pushing $n$ items one at a time costs $O(n \log n)$. If you have them all up front, do this instead: treat the array as a messy heap and call `sink` on every parent, from the last one back to the root. That's $O(n)$, which surprises people. The reason is that most nodes are near the bottom, where there's almost nowhere to sink: half are leaves and do nothing, a quarter move at most one level, an eighth at most two. The sum $n/4 + 2n/8 + 3n/16 + \cdots$ comes to at most $n$.

#### In Real Life: `heapq`

```python
import heapq
from itertools import count

tie = count()
jobs = []
for priority, name in [(2, "email"), (1, "page on-call"), (2, "backup"), (1, "alarm")]:
    heapq.heappush(jobs, (priority, next(tie), name))
while jobs:
    print(heapq.heappop(jobs)[2], end="; ")
print()
print(heapq.nlargest(3, [4, 9, 1, 7, 8]))
print(list(heapq.merge([1, 4, 9], [2, 3, 10])))
```
```text
page on-call; alarm; email; backup; 
[9, 8, 7]
[1, 2, 3, 4, 9, 10]
```

The **tiebreaker** counter matters. Without it, equal priorities would compare the names, and if those were objects with no `<`, you'd get a `TypeError` one day in production. With it, equal priorities come out in arrival order.

Python 3.14 added max-heap versions (`heapq.heappush_max` and friends). On older versions, push negated numbers.

#### Changing Your Mind: Lazy Deletion

`heapq` has no "change this item's priority." The standard trick is not to try. Push a new entry and leave the old one; when a stale entry reaches the top, recognize it and throw it away. You'll use this in the router (Section 30) and the scheduler (Section 33). The heap grows a little, the code stays simple, and it's usually faster than being clever.

**Use a heap for** the top $k$ of a stream (keep a min-heap of size $k$: $O(n \log k)$), merging sorted streams, event simulation, scheduling and shortest paths. **Don't use one** to search for arbitrary items; a heap only knows its top.

> **Try It Yourself (10 mins):** (a) Is `[1, 3, 2, 7, 4, 9, 5]` a valid min-heap? Is `[1, 4, 2, 3, 5]`? (b) Pop once from the valid one, by hand, and write the resulting array. (c) Write `top_k(stream, k)` using a heap that never holds more than $k$ items. (d) Keep a running median with two heaps. What does each one hold?

### 13. Binary Search Trees, and One That Balances Itself

Hash tables are fast but have no sense of order. Sorted arrays have order but are slow to insert into. A **binary search tree** (BST) offers both: keep smaller keys to the left, larger to the right, at every node. Each comparison sends you down one side, ideally discarding half of what's left.

The key word is *ideally*. Insert 1, 2, 3, 4, 5 in that order into a plain BST and every node goes to the right of the last. Congratulations, you've built a linked list. Sorted input isn't an exotic case; it's how data usually shows up.

So real trees **rebalance**. We'll do one completely, the **AVL tree** from 1962, because once you've seen one the others are variations.

#### The Rule and the Repair

The AVL rule: **at every node, the heights of the two sides differ by at most one.** That's enough to keep the whole tree's height under about $1.44 \log_2 n$: a million keys fit in at most 28 levels.

The repair is called a **rotation**. It changes which node is on top without disturbing the left-to-right order:

![Two small trees side by side: on the left, node y above x with subtrees A, B and C; on the right, x above y with the same subtrees in the same left-to-right order](figures/rotation.svg)

*Figure 7. A rotation. Reading left to right you get A, x, B, y, C both before and after, so the search order survives. Only the heights change.*

Here's the whole thing:

```python
class T:
    __slots__ = ("key", "left", "right", "h")
    def __init__(self, key):
        self.key, self.left, self.right, self.h = key, None, None, 1

def height(t):
    return t.h if t else 0

def fix_height(t):
    t.h = 1 + max(height(t.left), height(t.right))

def rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    fix_height(y)                         # y is lower now, so fix it first
    fix_height(x)
    return x

def rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    fix_height(x)
    fix_height(y)
    return y

def rebalance(t):
    fix_height(t)
    lean = height(t.left) - height(t.right)
    if lean > 1:                          # left side too tall
        if height(t.left.left) < height(t.left.right):
            t.left = rotate_left(t.left)  # straighten a zigzag first
        return rotate_right(t)
    if lean < -1:
        if height(t.right.right) < height(t.right.left):
            t.right = rotate_right(t.right)
        return rotate_left(t)
    return t

def insert(t, key):
    if t is None:
        return T(key)
    if key < t.key:
        t.left = insert(t.left, key)
    elif key > t.key:
        t.right = insert(t.right, key)
    return rebalance(t)                   # repair on the way back up

def delete(t, key):
    if t is None:
        return None
    if key < t.key:
        t.left = delete(t.left, key)
    elif key > t.key:
        t.right = delete(t.right, key)
    elif t.left is None or t.right is None:
        return t.left or t.right          # zero or one child: splice it out
    else:
        after = t.right                   # two children: borrow the next key up
        while after.left:
            after = after.left
        t.key = after.key
        t.right = delete(t.right, after.key)
    return rebalance(t)

def in_order(t):
    return in_order(t.left) + [t.key] + in_order(t.right) if t else []

root = None
for k in range(1, 1001):                  # worst-case order for a plain BST
    root = insert(root, k)
print("height", root.h, "sorted", in_order(root) == list(range(1, 1001)))
for k in range(1, 1001, 2):
    root = delete(root, k)
print("height", root.h, "keys", len(in_order(root)))
```
```text
height 10 sorted True
height 9 keys 500
```

A thousand keys in ascending order, and the height is 10 rather than 1,000.

**The zigzag case** is the part to trace by hand. Insert 3, 1, 2. Node 3 leans left, but the extra height is in the *inner* grandchild, 2. Rotating right at 3 alone would just move the problem to the other side. Rotating left at 1 first turns the zigzag into a straight line, and then the rotation at 3 fixes it.

Test it the way Section 6 taught: random inserts and deletes, compare `in_order` with a sorted `set`, and check the height rule at every node after every step.

#### What Order Buys You

With an ordered tree, all of these are $O(\log n)$: smallest, largest, next key above $x$, and (if each node also stores how many keys sit below it) "what's the median?" and "how many are less than $x$?" Range queries cost $O(\log n + k)$ for $k$ results.

> **Try It Yourself (10 mins):** (a) Insert 5, 2, 8, 1, 3 and then 4 into an AVL tree by hand. Which node goes out of balance, and what's the tree afterward? (b) Write `floor(t, x)`: the largest key less than or equal to `x`, or `None`. (c) Why does `delete` with two children pick the *smallest key on the right*? What else would work?

### 14. B-Trees, Red-Black Trees and What You'll Really Use

You'll rarely write a balanced tree at work. You'll use them constantly, so here's who's who and what to reach for.

#### Red-Black Trees: the Relaxed Cousin

A **red-black tree** marks each node with one of two labels and enforces rules about them that guarantee no path is more than twice as long as any other. It's a looser bargain than AVL: the tree can be a bit taller, but updates need less repair. That trade made it the traditional choice inside C++'s `std::map`, Java's `TreeMap` and parts of the Linux kernel. If you understood rotations, you understand the machinery. The case analysis is something to look up, not memorize.

#### B-Trees: Trees for the Memory You Actually Have

A binary tree of a million keys is about 20 levels deep, so a lookup touches about 20 scattered nodes. If each one is a trip to disk, or even just a cache miss, that hurts. The fix is to make nodes *fat*. A **B-tree** node holds many sorted keys, often hundreds, and has one more child than it has keys.

```mermaid
flowchart TD
    R["30 | 60"] --> A["10 | 20"]
    R --> B["40 | 50"]
    R --> C["70 | 80 | 90"]
```
*Figure 8. A tiny B-tree. Keys under 30 are to the left, 30 to 60 in the middle, over 60 to the right. Real nodes hold hundreds of keys.*

The arithmetic is wonderful. With 200 children per node, three levels reach 8 million items and four levels reach 1.6 billion. And because the top levels stay cached in memory, finding one row among a billion often takes only a disk read or two.

B-trees stay balanced by growing from the **top**. When a node overflows, it splits in two and pushes its middle key up to the parent. If that overflows, it splits too. Only when the root itself splits does the tree get taller, so every leaf is always at the same depth. Rudolf Bayer and Edward McCreight described them in 1970, and nearly every relational database index still uses a variation. *The "Pro Enough" Guide to Creating & Managing Databases* shows what that means for your queries. The idea works in memory too: Rust's standard ordered map is a B-tree, precisely because it treats the cache kindly.

#### In Python: Sorted Containers

Python's standard library has no balanced tree. For occasional inserts, a plain list with `bisect.insort` goes a long way. Beyond that, the third-party `sortedcontainers` package is the usual answer:

```python
from sortedcontainers import SortedDict

fares = SortedDict({0: "local", 5: "zone 2", 12: "zone 3", 30: "regional"})

def fare_for(km):
    return fares.peekitem(fares.bisect_right(km) - 1)[1]

print([fare_for(km) for km in (0, 4.9, 5, 29, 80)])
print(list(fares.irange(4, 20)))
```
```text
['local', 'local', 'zone 2', 'zone 3', 'regional']
[5, 12]
```

Its inside is instructive. It isn't a tree at all: it's a list of short sorted lists, each around a thousand items. Moving a thousand contiguous pointers is so fast that this simple design does very well against "proper" balanced trees in Python. The cache section wasn't kidding.

| You need | Reach for |
| :--- | :--- |
| Exact lookups only | `dict` / `set` |
| Order, but the data rarely changes | sorted list + `bisect` |
| Order, and frequent changes | `SortedDict`, C++ `std::map`, Java `TreeMap`, Rust `BTreeMap` |
| Order, bigger than memory | a database (B-tree index) |
| Only the smallest or largest | a heap |

> **Try It Yourself (6 mins):** (a) How many levels does a B-tree with 100 children per node need to reach 10 billion items? A perfectly balanced binary tree? (b) A leaf that holds at most 4 keys contains 10, 20, 30, 40. Insert 25, then split. What goes up? (c) Using `SortedDict`, find the first departure at or after 08:15 from `{480: "A", 500: "B", 540: "C"}` (minutes after midnight).

### 15. Tries: Trees Made of Letters

A hash table can tell you whether "quiet" is in your dictionary. It can't tell you what *starts with* "qui". A **trie** (usually said "try") can. Each edge is a character; each node stands for the prefix spelled by the path to it; words that share a beginning share a path.

```python
class TrieNode:
    __slots__ = ("kids", "word")
    def __init__(self):
        self.kids, self.word = {}, False

class Trie:
    def __init__(self, words=()):
        self.root, self.nodes = TrieNode(), 1
        for w in words:
            self.add(w)

    def add(self, word):
        node = self.root
        for ch in word:
            if ch not in node.kids:
                node.kids[ch] = TrieNode()
                self.nodes += 1
            node = node.kids[ch]
        node.word = True

    def starting_with(self, prefix):
        node = self.root
        for ch in prefix:
            node = node.kids.get(ch)
            if node is None:
                return []
        out, stack = [], [(node, prefix)]
        while stack:
            node, text = stack.pop()
            if node.word:
                out.append(text)
            for ch in sorted(node.kids, reverse=True):
                stack.append((node.kids[ch], text + ch))
        return out

t = Trie(["car", "card", "care", "cat", "dog", "do"])
print(t.starting_with("car"), t.starting_with("do"), t.starting_with("x"), t.nodes)
```
```text
['car', 'card', 'care'] ['do', 'dog'] [] 10
```

Looking up a word costs one step per *letter*, regardless of whether the trie holds ten words or ten million. Results come out in alphabetical order if you visit children in order.

#### The Catch: Memory

One node per distinct prefix adds up. In Section 31 you'll build a trie of 100,000 place names and find that it takes more than ten times the memory of a sorted list with the same information. Production versions fight back:

- **Compress the chains.** If a node has only one child, merge them so an edge can hold a string. That's a **radix tree**, or compact trie.
- **Share the endings too.** "-ing" and "-tion" repeat endlessly. Merging identical suffixes gives a compact word graph, useful for fixed dictionaries.
- **Use bits instead of letters.** Internet routers pick a route by the *longest matching prefix* of an address, which is exactly a trie question with an alphabet of 0 and 1.

**When to use one:** many prefix questions, a big shared vocabulary, or longest-prefix matching. For a few thousand words, a sorted list and two binary searches do the same job with less memory and less code, and that comparison is one of the experiments in Part 4.

> **Try It Yourself (6 mins):** (a) Count the nodes (including the root) for `["to", "tea", "ten", "i", "in"]` by hand, then check with `Trie(...).nodes`. (b) Write `longest_prefix(trie, text)`: the longest stored word that `text` starts with. (c) Why can't a hash table answer (b) in one lookup, and how could you still do it with a hash table?

### 16. Union-Find: Who's Connected to Whom?

Here's a small structure with an outsized payoff. You have a bunch of items, and links keep arriving: "these two are connected." At any moment someone may ask, "are *these* two in the same group?" Think of networks, image regions, merging duplicate customer records, or checking that a transit map is all one piece.

You could re-explore the graph for every question. **Union-find** (also called a disjoint-set structure) does it in essentially constant time.

Give every group a representative. Each item points to a parent; follow the parents and you reach the representative. To merge two groups, point one representative at the other.

```python
class UnionFind:
    def __init__(self, n):
        self.parent, self.size, self.groups = list(range(n)), [1] * n, n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]     # skip a level as we climb
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                                     # already together
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a                                   # small one under big one
        self.size[a] += self.size[b]
        self.groups -= 1
        return True

uf = UnionFind(8)
for a, b in [(0, 1), (2, 3), (1, 3), (5, 6), (0, 2)]:
    print((a, b), "merged" if uf.union(a, b) else "already connected")
print(uf.groups, "groups;", uf.find(0) == uf.find(3), uf.find(0) == uf.find(5))
```
```text
(0, 1) merged
(2, 3) merged
(1, 3) merged
(5, 6) merged
(0, 2) already connected
4 groups; True False
```

Two one-line ideas keep the trees flat:

- **Union by size:** hang the smaller tree under the bigger one. An item's depth grows only when its group at least doubles, so depth never exceeds $\log_2 n$.
- **Path halving:** while climbing, point each node you visit at its grandparent. Every question leaves the tree flatter for the next one.

With both, the average cost per operation grows so slowly that it's under 5 for any input that could fit in the universe. (The function is called inverse Ackermann. Robert Tarjan proved the bound in the 1970s, and it's one of the subject's strangest and loveliest results.)

**What it can't do** is un-merge. If links also get *removed*, you need something else, or a trick such as processing the history backward so that removals become additions.

You'll use union-find to validate the city in Section 28 and to build spanning trees in Section 27.

> **Try It Yourself (8 mins):** (a) Starting from 6 separate items, apply unions (0,1), (2,3), (4,5), (0,2). How many groups are left? How many of those unions could you repeat with no effect? (b) Use `UnionFind` to count islands in a grid of `#` and `.` characters, connecting side by side and up and down. (c) Given friendships in time order, find the moment everyone became connected. How do you know when to stop?

## Part 3: The Techniques

### 17. Binary Search Without the Off-by-Ones

Binary search is the simplest powerful idea in computing: look in the middle, discard half, repeat. A million items take 20 looks. It's also notorious for being written wrong. In 2006 Joshua Bloch reported that the version in Java's own standard library had hidden a bug for years: computing the midpoint as `(low + high) / 2` can overflow a 32-bit integer when the array is enormous. Python's integers don't overflow, but in C, Java, Go or Rust write `low + (high - low) / 2`.

The other mistakes are off-by-ones, and there's a reliable cure: **stop thinking about finding an item. Find a boundary.**

#### One Pattern for Everything

Picture a row of answers to a yes/no question, where all the no's come before all the yes's:

```text
index:     0   1   2   3   4   5   6
answer:    no  no  no  no  YES YES YES
                           ^ we want this boundary: 4
```

```python
def first_true(low, high, test):
    """Smallest i in [low, high) where test(i) is true, or high if none is."""
    while low < high:
        mid = (low + high) // 2
        if test(mid):
            high = mid                # mid might be the answer: keep it in range
        else:
            low = mid + 1             # mid is definitely not: skip past it
    return low

xs = [2, 3, 3, 3, 5, 8]
print(first_true(0, len(xs), lambda i: xs[i] >= 3),     # first 3
      first_true(0, len(xs), lambda i: xs[i] > 3),      # just past the last 3
      first_true(0, len(xs), lambda i: xs[i] >= 9))     # not there: len(xs)
```
```text
1 4 6
```

**The invariant:** everything before `low` is "no"; everything from `high` on is "yes." It's true at the start because both zones are empty. Each step keeps it. When `low == high` there's nothing in between, so that's the boundary.

**It always stops** because `mid` is always less than `high` (integer division rounds down), so either `high` drops or `low` rises on every pass.

Memorize that one function and derive the rest. "Is 5 present?" becomes: find the first index with `xs[i] >= 5`, then check that it's in range and actually equals 5.

#### Python's `bisect`

`bisect_left(xs, v)` is "first index with `xs[i] >= v`," and `bisect_right(xs, v)` is "first index with `xs[i] > v`." Their difference is how many copies of `v` there are. Both accept a `key` function:

```python
from bisect import bisect_left, bisect_right

print(bisect_left(xs, 3), bisect_right(xs, 3), bisect_right(xs, 3) - bisect_left(xs, 3))
departures = [("08:05", "A"), ("08:20", "B"), ("08:35", "C")]
print(departures[bisect_left(departures, "08:10", key=lambda d: d[0])])
```
```text
1 4 3
('08:20', 'B')
```

#### Searching for an Answer Instead of an Item

The pattern doesn't need an array. It needs a yes/no question that flips once. "What's the smallest capacity that works?" flips once: if a truck of 10 tons can do it, so can 11.

Say packages must ship in order within a set number of days. What's the smallest truck?

```python
def days_needed(weights, truck):
    days, load = 1, 0
    for w in weights:
        if load + w > truck:
            days, load = days + 1, 0
        load += w
    return days

weights = [3, 2, 2, 4, 1, 4]
print(first_true(max(weights), sum(weights),
                 lambda truck: days_needed(weights, truck) <= 3))
```
```text
6
```

This is **binary search on the answer.** Whenever a problem says "the smallest X such that…" or "the largest X that still…," and checking one X is easy, try it.

> [!CAUTION]
> **The data must really be sorted** (or the question must really flip only once). Binary search on unsorted data doesn't crash. It just returns confident nonsense.

> **Try It Yourself (8 mins):** (a) Using `first_true`, write `last_at_most(xs, v)`: the index of the last item that's at most `v`, or $-1$. (b) Compute the integer square root of 2,000,000 with `first_true`. (c) What happens if you write `low = mid` instead of `low = mid + 1`? Give a two-item example.

### 18. Four Sorts Worth Knowing

You'll almost never write a sort for production; the library's is better. You study sorting because each classic sort is the cleanest example of a technique you'll use elsewhere.

#### Insertion Sort: Fine When Small or Nearly Sorted

Take each item and slide it left into place among the ones already sorted, like arranging a hand of cards.

```python
def insertion_sort(xs):
    for i in range(1, len(xs)):
        x, j = xs[i], i
        while j > 0 and xs[j - 1] > x:
            xs[j] = xs[j - 1]
            j -= 1
        xs[j] = x
    return xs
```

It's $O(n^2)$ at worst, but $O(n)$ on data that's already nearly in order, and it has almost no overhead. That's why serious library sorts switch to it for short stretches.

#### Merge Sort: Split, Trust, Combine

Merging two *sorted* lists is easy: repeatedly take the smaller front item. So split in half, sort each half the same way, and merge.

```python
def merge(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if b[j] < a[i]:                    # strict: on a tie, take from the left
            out.append(b[j])
            j += 1
        else:
            out.append(a[i])
            i += 1
    return out + a[i:] + b[j:]

def merge_sort(xs):
    if len(xs) < 2:
        return xs
    mid = len(xs) // 2
    return merge(merge_sort(xs[:mid]), merge_sort(xs[mid:]))
```

There are $\log_2 n$ levels of splitting, and each level handles all $n$ items once, so it's $O(n \log n)$ on every input. The cost is $O(n)$ extra space. Because merging reads its inputs front to back, it's also the sort for data too big for memory (Section 36).

#### Quicksort: Split Smartly, Then Nothing to Combine

Pick a pivot, put smaller items before it and larger ones after, and sort each side. We already wrote the hard part in Section 5.

```python
import random

def partition3(xs, pivot, i, high):
    low = i
    while i < high:
        if xs[i] < pivot:
            xs[low], xs[i] = xs[i], xs[low]
            low, i = low + 1, i + 1
        elif xs[i] > pivot:
            high -= 1
            xs[i], xs[high] = xs[high], xs[i]
        else:
            i += 1
    return low, high

def quicksort(xs, start=0, stop=None):
    stop = len(xs) if stop is None else stop
    while stop - start > 1:
        low, high = partition3(xs, xs[random.randrange(start, stop)], start, stop)
        if low - start < stop - high:      # recurse into the smaller side,
            quicksort(xs, start, low)
            start = high                   # loop on the larger one
        else:
            quicksort(xs, high, stop)
            stop = low
    return xs
```

It works in place and is very fast in practice: expected $O(n \log n)$. Its weakness is bad pivots. Always pick the first item, feed it sorted data, and every split is lopsided: $O(n^2)$. Two defenses are built in above. The pivot is **random**, so no particular input is bad. And equal items are gathered in the middle, so a list of all the same value takes one pass instead of a quadratic disaster.

Recursing into the *smaller* side and looping on the larger keeps the call stack at most $\log_2 n$ deep, even when luck is terrible.

#### Heapsort: Guaranteed and In Place

Turn the array into a max-heap, then repeatedly swap the top to the end. It's $O(n \log n)$ in every case with no extra memory. But it hops around the array, which the cache dislikes, so it's usually slower than quicksort. Its real job is as a safety net: many libraries run quicksort and switch to heapsort if the recursion goes suspiciously deep. That combination is called **introsort**.

```python
from hypothesis import given, strategies as st

@given(st.lists(st.integers(0, 20)))
def test_sorts(xs):
    want = sorted(xs)
    assert insertion_sort(xs[:]) == merge_sort(xs[:]) == quicksort(xs[:]) == want

test_sorts()
print(quicksort([5, 2, 9, 2, 7]))
```
```text
[2, 2, 5, 7, 9]
```

![Log-log plot of comparisons against list size: insertion sort rises twice as steeply as merge sort, quicksort and Python's built-in sort, which run close together near the n log n line](figures/sort_comparisons.svg)

*Figure 9. Comparisons counted on shuffled lists. On a log-log plot, a steeper line means a worse power of $n$. Merge sort and the built-in sort lie almost on top of each other, close to the theoretical minimum.*

| Sort | Worst | Typical | Extra space | Stable? | Remember it for |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Insertion | $n^2$ | $n^2$ | $O(1)$ | yes | tiny or nearly sorted data |
| Merge | $n \log n$ | $n \log n$ | $O(n)$ | yes | stability, huge files |
| Quick | $n^2$ (rare) | $n \log n$ | $O(\log n)$ | no | speed in memory |
| Heap | $n \log n$ | $n \log n$ | $O(1)$ | no | guarantees |

> **Try It Yourself (10 mins):** (a) How many item moves does insertion sort make on `[5, 4, 3, 2, 1]`, counting each shift by one place? What does that number count in general? (b) In `merge`, change `<` to `<=`. The output is still sorted. What did you lose? (c) What does plain quicksort (first item as pivot, two-way split) do with a list of 10,000 identical values? (d) Merge sort `[4, 1, 3, 2]` by hand, showing each merge.

### 19. The Sort You'll Actually Use

Calling `sorted()` well is a more useful skill than writing quicksort. Here's what's inside it, what it promises, and when something else can beat it.

#### Keys, Not Comparisons

Tell the sort *what to sort by*:

```python
people = [("Priya", 31), ("Alex", 24), ("Jordan", 31), ("Mei", 24)]
print(sorted(people, key=lambda p: p[1]))
print(sorted(people, key=lambda p: (-p[1], p[0])))     # oldest first, then by name
```
```text
[('Alex', 24), ('Mei', 24), ('Priya', 31), ('Jordan', 31)]
[('Jordan', 31), ('Priya', 31), ('Alex', 24), ('Mei', 24)]
```

The key function runs once per item, so an expensive key is fine. Tuples compare left to right, which handles tie-breaking for free. To reverse one field, negate it if it's a number; otherwise use the next trick.

#### Stability Is a Feature

A **stable** sort keeps equal items in their original order. In the first line above, Priya comes before Jordan and Alex before Mei, just as in the input. That means you can sort by several fields in separate passes, *least important first*:

```python
rows = sorted(people, key=lambda p: p[0])               # by name...
rows.sort(key=lambda p: p[1], reverse=True)             # ...then by age, descending
print([name for name, _ in rows])
```
```text
['Jordan', 'Priya', 'Alex', 'Mei']
```

Python's sort is guaranteed stable, and so is JavaScript's since ES2019. Java's is stable for objects, but its fast sort for primitives doesn't need to be. C++, Go and Rust make you choose: `std::stable_sort` versus `std::sort`, `sort.Stable` versus `sort.Slice`, `sort` versus `sort_unstable`. Know which one you called.

#### What's Inside

**Timsort**, written by Tim Peters for Python in 2002, starts from an observation: real data is rarely random. It has stretches that are already in order. So Timsort scans for those **runs**, extends short ones with insertion sort, and merges them. Sorted input takes a single pass. (Since Python 3.11 the merge *order* follows a smarter rule called Powersort; everything else kept its character.) On our test machine:

<!-- timing -->
```text
sorted() on 1,000,000 floats
   random order      109 ms
   already sorted     10 ms
   reversed           12 ms
```

Many languages use the same family. The other big family is quicksort-based: C++ libraries use introsort, Go has used pattern-defeating quicksort since 1.19, and Rust replaced both of its sorts with new hybrids in 1.81.

#### The Speed Limit, and How to Break It

No sort that works by *comparing* items can beat about $n \log_2 n$ comparisons in the worst case. The argument is short. There are $n!$ possible orders. Each yes/no comparison can at best halve the possibilities. So you need at least $\log_2(n!)$ of them, which is roughly $n \log_2 n - 1.44n$. For five items that's $\log_2 120 \approx 6.9$, so at least 7.

But that's a limit on *comparing*. If your keys are small integers, don't compare; count. **Counting sort** tallies each value. **Radix sort** applies a stable counting pass to each digit, least significant first, which is exactly the several-passes trick from above:

```python
def radix_sort(xs):
    """Non-negative integers, one byte at a time."""
    shift, top = 0, max(xs, default=0)
    while top >> shift:
        buckets = [[] for _ in range(256)]
        for x in xs:
            buckets[(x >> shift) & 255].append(x)       # appending keeps it stable
        xs = [x for b in buckets for x in b]
        shift += 8
    return xs

print(radix_sort([70_000, 3, 512, 258, 3, 99]))
```
```text
[3, 3, 99, 258, 512, 70000]
```

That's $O(n \cdot \text{digits})$. In a compiled language on millions of fixed-width integers, radix sort can beat everything else. In Python the built-in wins because it runs in C.

#### Do You Need to Sort at All?

- Just the largest or smallest: `max`, `min`. $O(n)$.
- The top $k$: `heapq.nlargest(k, xs)`. For the top 10 of a million floats, 6 ms against 108 ms for sorting everything.
- The median or the $k$-th item: quickselect (Section 21). $O(n)$ expected.
- Just grouping equal things: a dictionary. $O(n)$.

> [!CAUTION]
> **A comparison must be consistent.** If your ordering says A before B, B before C and C before A, the result is garbage in Python and can be a crash elsewhere. The usual culprit is NaN, which is neither less than, greater than nor equal to anything. Filter NaNs out before sorting floats.

> **Try It Yourself (8 mins):** (a) Sort `["b10", "a2", "b9", "a10"]` so that the numbers count as numbers. (b) Sort words by length, longest first, with ties in alphabetical order. (c) How many comparisons must any comparison sort make, at minimum, for 10 items? (`math.log2(math.factorial(10))`.) (d) Why must each pass of radix sort be stable? Show what breaks with `[21, 12, 11]` if it isn't.

### 20. Two Pointers, Sliding Windows and Prefix Sums

Three small techniques turn an enormous number of nested loops into single passes. All rest on the same question: **what did I already learn that I'm about to compute again?**

#### Two Pointers

On sorted data, a pointer at each end can rule out many pairs with one comparison. Find two numbers that sum to a target:

```python
def pair_with_sum(xs, target):              # xs is sorted
    i, j = 0, len(xs) - 1
    while i < j:
        total = xs[i] + xs[j]
        if total == target:
            return xs[i], xs[j]
        if total < target:
            i += 1                          # xs[i] is too small even with the biggest left
        else:
            j -= 1                          # xs[j] is too big even with the smallest left
    return None

print(pair_with_sum([1, 3, 4, 6, 8, 11], 10))
```
```text
(4, 6)
```

The comments *are* the proof. When the total is too small, `xs[i]` has just been paired with the largest remaining partner and still fell short, so it can't be part of any answer. Discard it forever. $n$ discards at most, so $O(n)$.

#### Sliding Window

For questions about a *stretch* of a sequence, keep a window with two edges. Move the right edge to take things in; move the left edge to restore the rule when it breaks. Longest stretch without a repeated character:

```python
def longest_unique(text):
    last_seen, left, best = {}, 0, ""
    for right, ch in enumerate(text):
        if last_seen.get(ch, -1) >= left:   # ch is already inside the window
            left = last_seen[ch] + 1
        last_seen[ch] = right
        if right - left + 1 > len(best):
            best = text[left:right + 1]
    return best

print(longest_unique("abcabcbb"), longest_unique("sliding window"))
```
```text
abc g windo
```

It looks as if it might be quadratic, but both edges only ever move right. Each crosses the text once, so the total is $O(n)$. That's an amortized argument, the same kind as Section 7's.

The technique needs one property: making the window smaller must never break the rule. "No repeats" qualifies. "Sum is at most 100" qualifies only if nothing is negative.

#### Prefix Sums

If you'll be asked for many range totals, add up once and subtract forever after. Let `p[i]` be the sum of the first `i` items. Then the sum of `xs[a:b]` is `p[b] - p[a]`:

```python
from itertools import accumulate

riders = [12, 30, 25, 8, 14, 40, 33]
p = [0, *accumulate(riders)]
print(p)
print("days 2-4:", p[5] - p[2], " whole week:", p[7] - p[0])
```
```text
[0, 12, 42, 67, 75, 89, 129, 162]
days 2-4: 47  whole week: 162
```

The leading zero isn't decoration. It makes "from the beginning" work without a special case, just like a sentinel.

Combine prefix sums with a hash table and you can count stretches that sum to exactly $k$, even with negative numbers: at each position, ask how many earlier prefixes equal `current - k`.

```python
from collections import Counter

def stretches_summing_to(xs, k):
    seen, total, found = Counter([0]), 0, 0
    for x in xs:
        total += x
        found += seen[total - k]
        seen[total] += 1
    return found

print(stretches_summing_to([3, 4, -7, 1, 6, 7], 7))
```
```text
5
```

The mirror image, a **difference array**, handles many range *updates*: to add 5 to days 2 through 4, add 5 at index 2, subtract 5 at index 5, and take a running total at the end.

If the values change between questions, prefix sums go stale. A **Fenwick tree** or **segment tree** does both updates and range sums in $O(\log n)$. File the names away until you need them.

> **Try It Yourself (10 mins):** (a) List the stretches counted in the last example. (b) Given non-negative numbers, find the *shortest* stretch whose sum is at least `t`. (c) Bookings are `(first_day, last_day)`, inclusive, over 7 days: (0, 2), (1, 4), (4, 6). Use a difference array to get the number of active bookings each day.

### 21. Recursion, Backtracking and Divide and Conquer

Recursion scares people because they try to follow it all the way down. Don't. Use the **leap of faith**: assume the function already works on smaller inputs, and just write the step that uses it. It's induction again. You need three things: a case small enough to answer directly, a step that makes the problem smaller, and a way to build the answer from the smaller answers.

#### Backtracking: Trying Everything, Tidily

Many puzzles come down to a series of choices. **Backtracking** makes a choice, explores what follows, *undoes the choice*, and tries the next one. Here are all the ways to place $n$ chess queens so that none attacks another, one row at a time:

```python
def queens(n):
    cols, diag, anti, placed, out = set(), set(), set(), [], []

    def place(row):
        if row == n:
            out.append(placed[:])                     # copy! placed keeps changing
            return
        for c in range(n):
            if c in cols or row - c in diag or row + c in anti:
                continue                              # prune: this can't work
            cols.add(c); diag.add(row - c); anti.add(row + c); placed.append(c)
            place(row + 1)
            cols.remove(c); diag.remove(row - c); anti.remove(row + c); placed.pop()

    place(0)
    return out

print(queens(4), [len(queens(n)) for n in range(1, 9)])
```
```text
[[1, 3, 0, 2], [2, 0, 3, 1]] [1, 0, 0, 2, 10, 4, 40, 92]
```

Everything depends on **pruning**. For $n = 8$ there are 16.8 million ways to put one queen in each row; checking conflicts early skips nearly all of them. The shape *choose, recurse, un-choose* works for Sudoku, crosswords, seating charts and generating combinations. Two bugs account for most of the misery: forgetting to undo something, and saving a reference to the working list instead of a copy.

#### Divide and Conquer

Split the problem into independent parts, solve each, combine. Merge sort is the poster child. When the parts are half-sized and combining is linear, you get $O(n \log n)$. When you can throw one part away entirely, it's even better. **Quickselect** finds the $k$-th smallest item by partitioning like quicksort and then visiting only the side that contains the answer:

```python
import random

def kth_smallest(xs, k):                              # k = 0 is the minimum
    while True:
        pivot = random.choice(xs)
        less = [x for x in xs if x < pivot]
        same = xs.count(pivot)
        if k < len(less):
            xs = less
        elif k < len(less) + same:
            return pivot
        else:
            k -= len(less) + same
            xs = [x for x in xs if x > pivot]

print(kth_smallest([9, 1, 8, 2, 7, 3, 6], 3))
```
```text
6
```

On average each round discards a good chunk of what's left, so the work is like $n + n/2 + n/4 + \cdots$, which is $O(n)$. You found the median without sorting.

#### When Recursion Bites

- **Depth.** Python stops at about 1,000 nested calls by default. A recursive walk down a 100,000-node chain will fail. Use an explicit stack (a list) or restructure, as our quicksort did.
- **Repeated work.** If different branches solve the *same* smaller problem, the tree explodes for no reason. That's not divide and conquer any more. It's the opening scene of dynamic programming, in Section 23.

> **Try It Yourself (10 mins):** (a) Write `subsets(xs)` with backtracking: for each item, leave it out, then put it in. How many results for $n$ items? (b) Rewrite the recursive `depth(t) = 1 + max(depth(left), depth(right))` with an explicit stack. (c) A method splits a problem of size $n$ into three half-sized parts with linear combining work. Is that faster or slower than $O(n^2)$?

### 22. Greedy Algorithms (And When They Lie)

A **greedy** algorithm makes the choice that looks best right now and never reconsiders. When it works, it's short, fast and beautiful. When it doesn't, it's short, fast and *plausible*, which is worse than crashing.

#### One That Works

You have one meeting room and a pile of requests. Fit in as many meetings as you can. What should you pick first: the earliest start? The shortest? The one with the fewest conflicts? All three can fail. The right rule is **the one that ends first**:

```python
def most_meetings(meetings):
    chosen, free_at = [], float("-inf")
    for start, end in sorted(meetings, key=lambda m: m[1]):
        if start >= free_at:
            chosen.append((start, end))
            free_at = end
    return chosen

print(most_meetings([(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (6, 10), (8, 11)]))
```
```text
[(1, 4), (5, 7), (8, 11)]
```

**Why it's right: the exchange argument.** Take any best possible schedule. Swap its first meeting for the one that ends earliest overall. That one ends no later than what it replaced, so it can't collide with the rest, and the count hasn't changed. So some best schedule starts with the greedy choice. Repeat for what remains. That's the standard proof for greedy algorithms: *show that you can trade someone's optimal choice for the greedy one without losing anything.*

#### One That Doesn't

Make change with the fewest coins by always taking the biggest that fits:

```python
def greedy_change(coins, amount):
    out = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            out.append(c)
            amount -= c
    return out

print(greedy_change([1, 5, 10, 25], 63))      # fine
print(greedy_change([1, 3, 4], 6))            # not fine
```
```text
[25, 25, 10, 1, 1, 1]
[4, 1, 1]
```

For 6 cents with coins of 1, 3 and 4, greedy uses three coins. Two 3s would do. US coins happen to be designed so that greedy works. An arbitrary set isn't, and nothing in the code warns you.

#### Telling Them Apart

- **Try to break it.** Write the brute-force oracle and let Hypothesis look for a counterexample. If greedy is wrong, it usually fails on something tiny.
- **Try to prove it** with an exchange argument. If you get stuck, the place you got stuck often *is* the counterexample.
- **Know the famous successes:** interval scheduling by earliest end, minimum spanning trees, Dijkstra with non-negative weights, Huffman codes for compression, and filling a knapsack when you may take *fractions* of items.
- **Know the famous failures:** the whole-item knapsack, coin change in general, and visiting many places by always going to the nearest one next.

> [!NOTE]
> **Wrong can still be useful.** A greedy answer that's usually within a few percent of the best may be exactly what you need when the exact answer is out of reach. Just label it as an approximation, to yourself and to your users.

> **Try It Yourself (8 mins):** (a) Find three meetings where "shortest first" picks fewer than the maximum. (b) Find a set where "earliest start first" does badly. (c) Use `find` from Hypothesis, or a loop, to get the smallest amount where greedy fails for coins 1, 5, 8.

### 23. Dynamic Programming I: From Recursion to a Table

Dynamic programming has a scary name (Richard Bellman later wrote that he picked it partly so the people funding him wouldn't notice it was mathematics) and a simple idea: **solve each subproblem once and write down the answer.** If you can write the slow recursive version, you're most of the way there.

We'll take coin change, which greedy just got wrong, through four steps. Use the same four steps every time.

#### Step 1: Say What a Subproblem Is, in Words

> `fewest(a)` = the smallest number of coins that adds up to exactly `a`.

That sentence is the hardest part and the most valuable. If you can't finish it, you aren't ready to code.

#### Step 2: Write the Recursion

The last coin is *some* coin `c`. Before it, we'd made `a - c` in the best possible way. We don't know which `c`, so try them all:

$$
\text{fewest}(a) = 1 + \min_{c \le a} \text{fewest}(a - c), \qquad \text{fewest}(0) = 0
$$

```python
from math import inf

calls = 0
def fewest(coins, a):
    global calls
    calls += 1
    if a == 0:
        return 0
    return 1 + min((fewest(coins, a - c) for c in coins if c <= a), default=inf)

print(fewest([1, 3, 4], 6), "coins,", calls, "calls")
calls = 0
print(fewest([1, 3, 4], 25), "coins,", calls, "calls")
```
```text
2 coins, 24 calls
7 coins, 229970 calls
```

Correct, and exploding. But there are only 26 *different* questions being asked in that second run, `fewest(0)` through `fewest(25)`. They're just being asked over and over.

#### Step 3: Remember the Answers

This is **memoization**. One line, and the explosion is gone:

```python
from functools import cache

def fewest_memo(coins, amount):
    @cache
    def go(a):
        if a == 0:
            return 0
        return 1 + min((go(a - c) for c in coins if c <= a), default=inf)
    return go(amount)

print(fewest_memo((1, 3, 4), 25), fewest_memo((1, 5, 8), 200))
```
```text
7 25
```

**The cost of any DP** is the number of distinct subproblems times the work for each. Here that's $\text{amount} \times \text{coins}$.

#### Step 4: Turn It Into a Table

The memo version still recurses, so a big amount hits Python's depth limit. Since `fewest(a)` depends only on smaller amounts, just fill them in from small to large. While you're there, record *which* choice won, so you can recover the coins themselves:

```python
def make_change(coins, amount):
    best, last = [0] + [inf] * amount, [None] * (amount + 1)
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a], last[a] = best[a - c] + 1, c
    if best[amount] == inf:
        return None
    out = []
    while amount:                         # follow the choices back
        out.append(last[amount])
        amount -= last[amount]
    return out

print(make_change([1, 3, 4], 6), make_change([5, 8], 7), make_change([1, 5, 8], 15))
```
```text
[3, 3] None [5, 5, 5]
```

#### How to Recognize a DP Problem

Two signs, and you need both:

- **Overlapping subproblems:** the recursion keeps asking the same questions. (If it doesn't, plain divide and conquer is enough.)
- **Optimal substructure:** the best answer is built from best answers to smaller parts. Shortest routes have this. *Longest* routes without repeating a stop don't, because the two halves can interfere with each other.

The wording helps too: "fewest," "longest," "how many ways," "is it possible," with a sequence of choices where earlier ones affect later ones only through some small summary. That summary is your subproblem.

> **Try It Yourself (10 mins):** (a) You climb stairs one or two at a time. How many ways are there to climb 10? Write the sentence, the recursion and the loop. (b) Count the *ways* to make 6 from coins 1, 3, 4, where order doesn't matter. Why must the loop over coins be on the outside? (c) Fill in the `best` table for coins 1, 3, 4 by hand up to 8.

### 24. Dynamic Programming II: Two Classics

Two more DPs, because they're the two shapes you'll meet most: "take it or leave it," and "line up two sequences."

#### The Knapsack: Take It or Leave It

You have a weight limit and a list of items, each with a weight and a value. Which ones do you take? It's also "which features fit in this sprint?" and "which files go in this 25 MB email?"

**The sentence:** `best[w]` = the most value possible with total weight at most `w`, using the items seen so far. For each new item, either leave it (nothing changes) or take it (add its value to the best for the remaining weight).

```python
def knapsack(items, limit):
    best, takes = [0] * (limit + 1), []
    for weight, value in items:
        take = [False] * (limit + 1)
        for w in range(limit, weight - 1, -1):        # downward, so an item is used once
            if best[w - weight] + value > best[w]:
                best[w], take[w] = best[w - weight] + value, True
        takes.append(take)
    chosen, w = [], limit
    for i in reversed(range(len(items))):             # which ones did we take?
        if takes[i][w]:
            chosen.append(i)
            w -= items[i][0]
    return best[limit], chosen[::-1]

items = [(3, 30), (4, 50), (5, 60), (2, 15)]          # (weight, value)
print(knapsack(items, 8))
```
```text
(90, [0, 2])
```

Take items 0 and 2: weight 8, value 90. Greedy by value per pound would start with item 1 (12.5 per pound), add item 0, and stop at 80.

**Why loop downward?** Going down, `best[w - weight]` still describes the world *before* this item. Going up, it might already include this item, and you'd be taking it twice. (If unlimited copies are allowed, going up is exactly what you want.)

The cost is $O(n \cdot \text{limit})$. That looks polynomial, but `limit` is a *number*, not a size: add one digit to it and the work goes up tenfold. The honest name is **pseudo-polynomial**, and it's why knapsack still counts as a hard problem (Section 37).

#### Edit Distance: Lining Up Two Sequences

How many single-character changes turn "kitten" into "sitting"? That number, the **edit distance** (or Levenshtein distance), powers spelling correction and fuzzy search, and its relatives compare DNA and compute file diffs.

**The sentence:** `d[i][j]` = the fewest edits that turn the first `i` letters of `a` into the first `j` letters of `b`.

Look at the *last* step. Either you deleted the last letter of `a`, or inserted the last letter of `b`, or matched the two last letters (free if they're equal, one edit if not):

$$
d_{i,j} = \min \begin{cases} d_{i-1,j} + 1 & \text{delete} \\ d_{i,j-1} + 1 & \text{insert} \\ d_{i-1,j-1} + [a_i \ne b_j] & \text{match or replace} \end{cases}
$$

```python
def edit_table(a, b):
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)]
         for i in range(len(a) + 1)]                  # edges: all deletes or all inserts
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1,
                          d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    return d

def edit_script(a, b):
    d, i, j, out = edit_table(a, b), len(a), len(b), []
    while i or j:
        if i and j and d[i][j] == d[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
            if a[i] != b[j]:
                out.append(f"{a[i]}->{b[j]}")
        elif i and d[i][j] == d[i - 1][j] + 1:
            i -= 1
            out.append(f"delete {a[i]}")
        else:
            j -= 1
            out.append(f"insert {b[j]}")
    return out[::-1]

print(edit_table("kitten", "sitting")[-1][-1], edit_script("kitten", "sitting"))
```
```text
3 ['k->s', 'e->i', 'insert g']
```

![Grid of edit distances between kitten, down the side, and sitting, across the top, with the cells on the best path outlined, ending at 3 in the bottom right corner](figures/edit_distance.svg)

*Figure 10. The whole table for "kitten" and "sitting." Each cell depends only on the cells above, to the left, and diagonally between. The outlined path is the answer read backward.*

Each row needs only the row before it, so if you want the number and not the script, two rows (or one, with care) are enough. You'll use the one-row version in Section 31.

#### When Your DP Is Wrong

Print the table for a tiny case and compare it with one you filled in by hand. The bug is nearly always in the first row, the first column, or the order in which you fill cells. The question to ask is: *when I compute this cell, is everything it needs already final?*

> **Try It Yourself (12 mins):** (a) Compute the edit distance between "cat" and "cart," and between "flaw" and "lawn," by hand. (b) The **longest common subsequence** of "ABCBDAB" and "BDCABA" has length 4. Write the sentence and the recursion, then code it. (c) Change `knapsack` so each item can be used any number of times. What's the best value for the same items at limit 8?

### 25. Finding Text in Text

How do you find a pattern of length $m$ in a text of length $n$? The obvious way tries every starting position and compares, which is usually fast and occasionally awful: searching for "aaaab" in a million a's takes about $n \cdot m$ steps.

#### First: Use What You Have

`pattern in text` and `text.find(pattern)` run well-tuned C code that avoids the worst case. For patterns with structure, use the `re` module. For searching files, `grep` and `ripgrep`. The reason to learn how it works is that the *ideas* turn up in other places.

#### KMP: Never Look Back

The Knuth–Morris–Pratt algorithm notices that when a match fails partway, you already know the letters you just read. You matched them! So work out in advance: *if I've matched this much and then fail, how much of that is also a fresh start?*

For each prefix of the pattern, `back[i]` is the length of the longest proper prefix that's also a suffix. For "abab" that's 2: the ending "ab" could be the start of a new match.

```python
def kmp_table(p):
    back, k = [0] * len(p), 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = back[k - 1]               # fall back to a shorter fresh start
        k += p[i] == p[k]
        back[i] = k
    return back

def kmp_find(text, p):
    """Every position where a non-empty p occurs, overlaps included."""
    back, k, out = kmp_table(p), 0, []
    for i, ch in enumerate(text):
        while k and ch != p[k]:
            k = back[k - 1]
        k += ch == p[k]
        if k == len(p):
            out.append(i - k + 1)
            k = back[k - 1]
    return out

print(kmp_table("ababc"), kmp_find("ababababc", "ababc"), kmp_find("aaaa", "aa"))
```
```text
[0, 0, 1, 2, 0] [4] [0, 1, 2]
```

The text pointer never moves backward, so this works on a stream you can't rewind. The total is $O(n + m)$: `k` goes up by at most one per character, and every fallback brings it down, so there can't be more fallbacks than characters. (Amortized reasoning, third appearance.)

#### Rabin–Karp: Compare Fingerprints

The other big idea is to compare *hashes*. Hash the pattern, hash each window of the text, and look closely only when they agree. The trick is a **rolling hash**, which slides one character along in constant time. Treat the window as a number in some base: subtract the digit leaving on the left, shift, and add the digit arriving on the right.

```python
def rabin_karp(text, p, base=257, mod=(1 << 61) - 1):
    n, m = len(text), len(p)
    if m == 0 or m > n:
        return []
    lead = pow(base, m - 1, mod)          # weight of the leftmost character
    want = have = 0
    for i in range(m):
        want = (want * base + ord(p[i])) % mod
        have = (have * base + ord(text[i])) % mod
    out = []
    for i in range(n - m + 1):
        if have == want and text[i:i + m] == p:      # always verify a hash match
            out.append(i)
        if i + m < n:
            have = ((have - ord(text[i]) * lead) * base + ord(text[i + m])) % mod
    return out

print(rabin_karp("ababababc", "ababc"), rabin_karp("aaaa", "aa"))
```
```text
[4] [0, 1, 2]
```

Rolling hashes shine when you're looking for *many* patterns of the same length at once (put their hashes in a set), finding duplicated passages, or splitting files into chunks for backup tools that store each distinct chunk only once.

#### Know These by Name

- **Aho–Corasick:** a trie plus KMP's fallback idea; finds thousands of patterns in one pass.
- **Suffix arrays:** all the endings of a text, sorted. Then finding any substring is a binary search.
- **Inverted index:** word → list of documents. It's how search engines work, and it's mostly a dictionary.

> [!NOTE]
> **"Character" is slippery.** Python strings are sequences of Unicode code points, and what a person sees as one letter may be several. "é" can be stored two ways that look identical and compare unequal. Normalize (`unicodedata.normalize("NFC", s)`) before you compare text from different sources.

> **Try It Yourself (8 mins):** (a) Compute `kmp_table("aabaaab")` by hand, then check. (b) Use `kmp_table` to find the shortest string that, repeated, makes "abcabcabc." (Hint: length minus the last table entry.) (c) Is "cdeab" a rotation of "abcde"? Answer with a single substring search.

### 26. Graphs: Order, Cycles and Negative Weights

A graph is dots and lines: things, and connections between things. *The "Pro Enough" Guide to Discrete Math* (Sections 28 to 31) introduces them gently, including breadth-first search, depth-first search and Dijkstra's algorithm. Here's the recap, and then two problems that guide didn't work through.

- **Store it** as a dictionary or list of neighbor lists. A full grid of yes/no entries is only worth it for small or very dense graphs.
- **BFS** uses a queue and finds the fewest hops. **DFS** uses a stack or recursion and reveals structure. Both visit everything in $O(V + E)$, for $V$ dots and $E$ lines.
- **Dijkstra** uses a heap and finds the cheapest route when no cost is negative.

> [!TIP]
> **Mark things as seen when you *add* them to the BFS queue, not when you take them out.** Otherwise the same dot can be queued many times, and a big graph quietly eats your memory.

#### Topological Order: What Has to Come First?

Tasks depend on other tasks. Courses have prerequisites, packages need libraries, spreadsheet cells refer to cells. A **topological order** lists everything so that each item comes after whatever it depends on. It exists exactly when there's no cycle.

Kahn's algorithm is what you'd do on a whiteboard. Do anything with no unmet prerequisites. Cross it off. See what that unlocks.

```python
from collections import deque

def topo_order(needs):
    """needs[x] = things x depends on. Returns (order, stuck)."""
    waiting = {x: set(ds) for x, ds in needs.items()}
    for ds in needs.values():
        for d in ds:
            waiting.setdefault(d, set())
    unlocks = {x: [] for x in waiting}
    for x, ds in waiting.items():
        for d in ds:
            unlocks[d].append(x)
    ready = deque(sorted(x for x, ds in waiting.items() if not ds))
    order = []
    while ready:
        d = ready.popleft()
        order.append(d)
        for x in sorted(unlocks[d]):
            waiting[x].remove(d)
            if not waiting[x]:
                ready.append(x)
    return order, sorted(set(waiting) - set(order))

print(topo_order({"serve": ["plate"], "plate": ["pasta", "sauce"],
                  "pasta": ["boil"], "sauce": ["chop"]}))
print(topo_order({"a": ["b"], "b": ["c"], "c": ["b"]}))
```
```text
(['boil', 'chop', 'pasta', 'sauce', 'plate', 'serve'], [])
([], ['a', 'b', 'c'])
```

If anything is left over, it's in a cycle or waiting on one, and you get a useful error message for free. Python has this built in as `graphlib.TopologicalSorter`, which can also hand out ready tasks in batches for parallel work.

Topological order is also dynamic programming in disguise. Process items in that order and each one's prerequisites are already final, so "longest chain of dependencies" (the critical path of a project) takes a single pass.

#### Negative Weights: Bellman–Ford

Dijkstra assumes that adding a step never makes a route cheaper. If some edges are *negative* (a rebate, a downhill stretch that recharges a battery), it can finalize an answer too soon. **Bellman–Ford** makes no such assumption. It just improves every edge, again and again:

```python
from math import inf

def bellman_ford(n, edges, source):
    dist = [inf] * n
    dist[source] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v], changed = dist[u] + w, True
        if not changed:
            return dist
    if any(dist[u] + w < dist[v] for u, v, w in edges):
        raise ValueError("a loop with negative total cost is reachable")
    return dist

print(bellman_ford(4, [(0, 1, 4), (0, 2, 5), (2, 1, -3), (1, 3, 2)], 0))
```
```text
[0, 2, 5, 4]
```

**Why $n - 1$ rounds?** A cheapest route needs at most $n - 1$ edges, and after round $k$ every route of up to $k$ edges has been accounted for. If something *still* improves after that, there's a loop that gets cheaper every time you go around it, so "cheapest" has no answer. That detection is often the reason to use the algorithm. It's $O(VE)$, far slower than Dijkstra, so use it only when you need it.

> **Try It Yourself (10 mins):** (a) Give a build order for `{"app": ["ui", "db"], "ui": ["core"], "db": ["core"], "core": []}`. Is there more than one? (b) Run Dijkstra by hand on the Bellman–Ford example above. What answer does it finalize for dot 1, and what's the truth? (c) In a BFS on a grid maze, what are the dots and lines? Write a function that returns the fewest steps from `S` to `E`.

### 27. A\*, Spanning Trees and Flow

Three more graph tools: one you'll write in Part 4, one you can now build in ten lines, and one you should recognize even if you never implement it.

#### A\*: Dijkstra With a Sense of Direction

Dijkstra explores in all directions equally, like a puddle spreading. If you're going east, that wastes half the effort. **A\*** (say "A star") adds a guess: explore next the place with the smallest *cost so far plus estimated cost to go*.

```python
import heapq

def grid_search(grid, start, goal, guess):
    """Fewest steps from start to goal, plus how many cells were expanded."""
    cost, heap, expanded = {start: 0}, [(guess(start, goal), 0, start)], 0
    while heap:
        _, g, (r, c) = heapq.heappop(heap)
        if g > cost[r, c]:
            continue                                  # stale entry
        expanded += 1
        if (r, c) == goal:
            return g, expanded
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#"
                    and g + 1 < cost.get((nr, nc), float("inf"))):
                cost[nr, nc] = g + 1
                heapq.heappush(heap, (g + 1 + guess((nr, nc), goal), g + 1, (nr, nc)))
    return None, expanded

field = ["." * 40 for _ in range(40)]
no_guess = lambda a, b: 0
blocks = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
print("Dijkstra", grid_search(field, (20, 5), (20, 30), no_guess))
print("A*      ", grid_search(field, (20, 5), (20, 30), blocks))
```
```text
Dijkstra (25, 821)
A*       (25, 26)
```

Same answer, a small fraction of the work. (An empty field is the friendliest case there is. Walls shrink the advantage.)

The guess has one rule: **never overestimate.** An optimistic guess (called **admissible**) keeps the answer exactly right. Straight-line distance at top speed qualifies: no real route can beat it. If the guess also never drops by more than the cost of a step (**consistent**), each place is settled once, just as in Dijkstra. Guess zero everywhere and you *have* Dijkstra. Guess too high and you get a fast answer that may be wrong.

#### Minimum Spanning Tree: Connect Everything Cheaply

Connect all the buildings with the least total cable. Kruskal's algorithm is greedy, and for once greed is provably right: take edges from cheapest to dearest, skipping any that would join two things already connected. That's a union-find question.

```python
def spanning_tree(n, edges):
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    kept = []
    for cost, a, b in sorted(edges):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            kept.append((cost, a, b))
    return kept

tree = spanning_tree(5, [(4, 0, 1), (1, 1, 2), (3, 0, 2), (7, 2, 3), (2, 3, 4), (6, 1, 4)])
print(tree, "total", sum(cost for cost, _, _ in tree))
```
```text
[(1, 1, 2), (2, 3, 4), (3, 0, 2), (6, 1, 4)] total 12
```

The Discrete Math guide has the proof (the *cut property*) and Prim's alternative, which grows one tree outward with a heap.

#### Flow, in Outline

A network of pipes, each with a capacity. How much can get from source to destination? The **maximum flow** idea: find any route with room left, push as much as fits, and repeat. The clever part is that you may also push flow *backward* along a pipe that's in use, which means "undo some of that and reroute it."

The famous theorem is **max-flow min-cut**: the most you can push equals the total capacity of the narrowest bottleneck separating the two ends. So finding the maximum also finds you the weak point.

You'll seldom be asked about pipes. You'll be asked to assign drivers to shifts, reviewers to papers, or to find the fewest links whose failure would split a network. Those are flow problems in costume. When you recognize one, use a library, such as NetworkX in Python or OR-Tools for big ones.

| You want | Use | Cost |
| :--- | :--- | :--- |
| Fewest hops | BFS | $O(V + E)$ |
| Cheapest route, no negatives | Dijkstra | $O((V+E) \log V)$ |
| …and you know where the goal is | A\* | same worst case, usually far less |
| Cheapest route, negatives allowed | Bellman–Ford | $O(VE)$ |
| Every pair, small dense graph | Floyd–Warshall | $O(V^3)$ |
| Valid order, or find a cycle | topological sort | $O(V + E)$ |
| Connect all, cheapest | Kruskal or Prim | $O(E \log V)$ |
| Assignments, bottlenecks | max flow | use a library |

> **Try It Yourself (10 mins):** (a) On a grid where diagonal steps are allowed at the same cost as straight ones, `blocks` is no longer admissible. Give a pair of cells that shows it, and a guess that works. (b) Which edges did `spanning_tree` reject above, and why? (c) You must match 3 people to 3 tasks, each person doing one task they're qualified for. Describe the flow network.

## Part 4: Hopline, a Trip Planner for Port Ellery

### 28. Meet the City

Time to build something that needs most of this at once. **Port Ellery** is a made-up city, generated by code from a fixed random seed so that yours is identical to the one here. It has 1,200 bus stops on a slightly crooked grid, 64 lines running in both directions, about 400,000 stop-to-stop departures a day, and 100,000 named places. **Hopline** is the app: type a few letters, pick two places, and get the trip that arrives earliest.

```mermaid
flowchart TD
    U["Rider types: quiett oter lib"] --> S["Search: sorted index + typo repair"]
    S --> N["Nearest stop: grid of buckets"]
    N --> C{"In the LRU cache?"}
    C -->|"yes"| A["Answer"]
    C -->|"no"| R["Router: A* over the timetable"]
    R --> A
    D["Live delays"] --> H["Scheduler: heap of events"]
    H -->|"changes timetable, clears cache"| R
```
*Figure 11. The pieces of Hopline, each one a structure from Part 2.*

The plan is Figure 1's loop, for real: build the simplest correct version, measure, change *one* thing, check that the answers didn't change, measure again.

![Map of Port Ellery with bus lines in gray and one trip highlighted: walking parts dotted in orange, riding parts solid in blue, with the start marked by a circle and the end by a star](figures/city_map.svg)

*Figure 12. Port Ellery. The highlighted trip is the one printed at the end of this section.*

#### Choosing the Representation

This decision matters more than any algorithm that follows. For each stop, keep a list of **legs**. A leg says: "line 7 goes from here to stop 212, takes 95 seconds, and leaves at these times," with the times in one sorted list.

<!-- from hopline/city.py -->
```python
@dataclass
class Leg:
    """One line's hop from a stop to the next one."""
    to: int
    line: int
    run: int                  # seconds in motion
    deps: list[int]           # departure times, sorted
```

It's an adjacency list whose edges carry a timetable. The alternative, a separate edge for every departure, would mean 400,000 edges to wade through instead of about 4,000 legs. Each stop also has `walks`: the neighboring corners and how many seconds it takes to walk there.

Times are plain integers, seconds after midnight. A trip that starts at 23:50 and ends after midnight simply passes 86,400. Real transit feeds do the same: the widely used GTFS format writes 1:35 a.m. on the same service day as `25:35:00`. It looks odd and saves you from a whole family of midnight bugs.

> [!NOTE]
> **What's simplified.** Changing buses takes no time, every trip of a line runs at the same speed, and fares don't exist. Real planners also balance arrival time against the number of changes. The structure here is the honest core of the problem, not all of it.

#### Check the Data Before You Trust It

Is the map in one piece? If some stop were unreachable, we'd want to know now, not from a confused rider. That's union-find:

```python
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
```
```text
240 pieces by bus alone; 961 stops have a departing bus
1 piece once you may walk
```

Good to know: some corners have no bus at all, so the router must let people walk.

And here's where we're headed:

```bash
cd code && python -m hopline.app "quiett oter lib" "golden fern mus" --at 08:07
```
```text
'quiett oter lib' -> Quiet Otter Library, nearest stop Rowan & Dory
'golden fern mus' -> Golden Fern Music, nearest stop Spruce & Bay
08:07  walk         Rowan & Dory -> Rowan & Eddy  (08:11)
08:12  line 28 back Rowan & Eddy -> Rowan & Ferry  (08:14)
08:17  line 19 out  Rowan & Ferry -> Rowan & Gull  (08:18)
08:20  line 44 back Rowan & Gull -> Tupelo & Osprey  (08:36)
08:36  line X4 out  Tupelo & Osprey -> Tupelo & Zephyr  (08:45)
08:48  line 23 out  Tupelo & Zephyr -> Spruce & Bay  (08:51)
```

(It really is the earliest arrival. It's also five buses, which is why real planners care about changes. That's exercise (c).)

> **Try It Yourself (8 mins):** (a) Why is it safe to keep only one `run` time per leg? What would break if some trips were slower at rush hour? (b) Estimate how many departures the average leg has, from the numbers above. (c) How could you change what a "stop" is in the graph so that changing buses costs two minutes? You don't need to code it.

### 29. The First Router: Slow and Right

How do you find the earliest arrival? It's Dijkstra with one twist. The cost of an edge isn't fixed: it depends on *when you get there*, because you have to wait for the next bus. Cost becomes arrival time, and "relax this edge" becomes "catch the first departure at or after now."

Does Dijkstra still work? It needs one promise: **leaving later never gets you there earlier.** Within a leg, every bus takes the same time, so a later bus arrives later, and the promise holds. (The name for this property is FIFO: first in, first out.) If an express could overtake the local *on the same leg*, we'd have to look past the first departure.

Version 0 uses no clever structures at all. To choose the next stop, scan all the open ones. To find the next bus, scan the timetable from the morning:

<!-- from hopline/route.py -->
```python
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
```

`came` remembers how we reached each stop, so `trace` can walk backward from the target and print a trip. It's the same trick as recovering coins from a DP table.

#### The Referee

Before making it faster, build the thing that will catch us when we break it. The oracle is even dumber than version 0: improve everything until nothing improves.

<!-- from tests/test_hopline.py -->
```python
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
```

Hypothesis generates four hundred tiny random cities of two to six stops, sometimes with a delayed bus, and every router must match the oracle. A second check walks each returned trip step by step: does each step start where the last one ended? Does each bus leave *after* you arrive? Does the final time match the claim? A router that returned the right time with an impossible route would pass the first check and fail the second.

#### The Baseline

Two hundred random trips, starting between 6:00 and 22:00:

<!-- timing -->
```text
v0   median 4.54 ms   worst 13.0 ms
```

Honestly? That's fine for one rider. If this were a class project, you could stop here and nobody would complain. But one Python process needing about 5 milliseconds for each trip tops out at about 200 a second, and the morning rush in a city of any size is going to notice. So we have a reason to continue, and a number to beat.

> **Try It Yourself (8 mins):** (a) What is version 0's cost, in terms of stops $V$, legs $L$ and departures per leg $D$? (b) Which two lines will a heap and a binary search replace? (c) Give a tiny two-bus example where the FIFO promise fails and version 0 returns the wrong time.

### 30. Three Changes, Measured One at a Time

#### Change 1: A Heap for "Who's Next?"

Version 0 scans every open stop to find the earliest. That's Section 12's job description. Replace the scan with `heapq`, and use lazy deletion: when a stop improves, push a new entry, and skip stale ones as they surface.

<!-- from hopline/route.py -->
```python
    while heap:
        t, u = heapq.heappop(heap)
        if t > best[u]:
            continue                                  # stale entry
```

#### Change 2: Binary Search for "When's the Next Bus?"

`deps` is sorted, so scanning it from 5 a.m. is silly. Section 17's boundary search finds the first departure at or after `t`:

<!-- from hopline/route.py -->
```python
            i = bisect_left(leg.deps, t)
            if i < len(leg.deps):
                arr = leg.deps[i] + leg.run
```

#### Change 3: A\* for "Which Way?"

What's a guess that never overestimates? No vehicle or walker in the city moves faster than some top speed in a straight line. Measure that speed from the data (it's 9.29 meters per second, on an express) and the guess is distance divided by top speed.

<!-- from hopline/route.py -->
```python
def route_v3(city, source, target, start, speed):
    """A*: v2 plus 'at best, a straight line at top speed'."""
    goal = city.xy[target]
    return route_v2(city, source, target, start,
                    lambda v: dist(city.xy[v], goal) / speed)
```

Computing the speed from the data rather than typing in "about 9" is a correctness decision. If someone adds a faster line next year, a hard-coded guess would silently start overestimating, and the router would silently start returning second-best trips.

![Two maps of the same trip: on the left Dijkstra has settled stops in every direction around the start; on the right A star has settled a smaller region stretched toward the goal](figures/settled.svg)

*Figure 13. Stops settled for one trip: small dots for untouched, filled markers for settled, a circle for the start and a star for the goal.*

#### The Results

<!-- timing -->
```text
version                 median      worst     stops settled (median)
v0  list and scan      4.54 ms    13.0 ms
v1  + heap             1.12 ms    2.79 ms
v2  + binary search     603 us    1.29 ms       619.5
v3  + A*                362 us    1.13 ms       327.5
```

Three observations worth more than the numbers:

- **The biggest win came first,** from the most obvious waste. It usually does.
- **A\* settled about half as many stops,** not one-thirtieth as it did in the empty field of Section 27. Real networks force detours, and most buses go nowhere near top speed, so the guess is timid. Expect a factor of two or three from A\*, not a miracle.
- **Each change was safe because it was alone.** The tests ran after each one. If you change three things and the answer goes wrong, you have three suspects.

> [!TIP]
> **Keep the old versions in the repository** while you're working. They cost nothing, they're your referees, and "it's 12 times faster" is only a fact if you can still run what it's faster than.

> **Try It Yourself (10 mins):** (a) A rider wants to *arrive by* 9:00 and leave as late as possible. How would you change the search? (b) Double the top speed in `route_v3`. Is the answer still right? Is it faster or slower? What if you halve it? (c) Why does the A\* version keep both `arr + guess(v)` and `arr` in each heap entry?

### 31. Search as You Type

Someone types "q", "qu", "qui". After each keystroke we want the five most popular places whose names start that way, out of 100,000. It has to feel instant.

#### Three Contenders

**Scan.** Check every name. Three lines, obviously right, and our oracle.

**Sorted list.** All the names with a given prefix sit next to each other in sorted order. Two binary searches find the edges of the block, then a heap picks the top five from it:

<!-- from hopline/search.py -->
```python
    def _look(self, prefix):
        lo = bisect_left(self.keys, prefix)
        hi = bisect_left(self.keys, prefix + "\U0010ffff")
        return heapq.nsmallest(TOP, (r[1] for r in self.rows[lo:hi]), key=by_rank)
```

(`"\U0010ffff"` is the largest character there is, so `prefix` plus that sorts after everything beginning with `prefix`.)

**Trie.** One node per prefix, and each node *stores its top five in advance*. Lookup walks one step per letter and reads the answer.

<!-- timing -->
```text
typed              matches       scan     sorted       trie
q                    3,344     3.6 ms     176 us       57 ns
qui                  3,344     3.6 ms     175 us       94 ns
quiet ot                32     3.2 ms     3.7 us      184 ns
quiet otter li           1     3.1 ms     0.7 us      307 ns

memory for the index                       14 MB      172 MB
time to build                             74 ms     458 ms
```

The trie wins every row, by a mile. So we ship the trie?

**Look at the units.** A person can't tell 175 microseconds from 94 nanoseconds. Meanwhile the trie takes twelve times the memory and six times as long to build. The sorted list's only weakness is short prefixes that match thousands of names. But there are very few short prefixes! So answer those in advance and keep them in a dictionary:

<!-- from hopline/search.py -->
```python
        for n in range(1, short + 1):
            for prefix in {k[:n] for k in self.keys}:
                self.ready[prefix] = self._look(prefix)
```

Now one- and two-letter prefixes take about 70 nanoseconds too, for a trivial amount of memory. That's what Hopline ships. **The fastest structure isn't automatically the right one.** The right one is the simplest that meets the need with room to spare.

#### Fixing Typos

"quiett oter libary" matches nothing. Comparing it against 100,000 names with edit distance would be slow, but look at the data: those names are built from only 160 *distinct words*. So repair one word at a time against that small vocabulary, then search again.

<!-- from hopline/search.py -->
```python
def edits(a, b, limit):
    """Edit distance between a and b, or limit + 1 as soon as it must exceed limit."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        diag, row[0] = row[0], i
        for j, cb in enumerate(b, start=1):
            diag, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, diag + (ca != cb))
        if min(row) > limit:
            return limit + 1
    return min(row[-1], limit + 1)
```

It's Section 24's table squeezed into a single row, with an early exit: values along a path never go down, so once a whole row is over the limit, the answer will be too. The `min` on the last line is there because of Section 6. An earlier version returned `row[-1]`, and the tests passed several times before Hypothesis tried "bb" against "aaaa" with a limit of 2 and got 4 back instead of the promised 3. Random tests are worth rerunning.

```python
from hopline.city import make_places
from hopline.search import Speller, edits

speller = Speller(make_places())
print(speller.fix("quiett oter libary"))
print(speller.fix("quite oter"), edits("quite", "quiet", 3), edits("quite", "quick", 3))
```
```text
quiet otter library
quick otter 2 2
```

The second line is a lesson. A person sees "quite" and knows that two letters were swapped. Plain edit distance charges 2 for a swap, the same as "quick," and the tie goes to whichever sorts first. Counting a swap of neighbors as *one* edit (the **Damerau** variation) fixes this case, and it's exercise (b). The algorithm did exactly what we asked. We asked the wrong question.

#### Nearest Stop

The rider picks a place; which stop is closest? Checking all 1,200 distances takes about 77 microseconds. Instead, drop the stops into square buckets, 400 meters on a side, keyed by `(int(x // 400), int(y // 400))` in a dictionary. Look in the rider's own square, then the ring around it, then the next ring:

<!-- from hopline/search.py -->
```python
        for ring in range(last + 1):
            if best <= (ring - 1) * self.cell:        # no farther ring can beat it
                break
```

About 1.5 microseconds. The stopping rule is where the bugs live: it's tempting to stop at the first ring that contains a stop, but a point near the edge of its square can have a closer neighbor in the *next* ring. Everything in ring $r$ is at least $r - 1$ cells away, so stop only when the best so far beats that.

This is **spatial hashing**, and games use it constantly for collisions. For unevenly spread points, look up **k-d trees** and **R-trees**.

> **Try It Yourself (12 mins):** (a) Why does `SortedIndex` lowercase the names once, when it's built, instead of on each search? (b) Extend Section 24's `edit_table` so that swapping two neighboring letters costs 1. Check that "quite" to "quiet" becomes 1. (c) In the nearest-stop search, draw a point and two stops where "stop at the first non-empty ring" gives the wrong answer.

### 32. A Cache That Knows What to Forget

At 8:05 on a weekday, a lot of people ask for the same trips. Why compute one twice? A **cache** keeps recent answers. The hard part is that memory is finite, so when it's full, something has to go. The classic policy is **LRU**: evict the entry that was *least recently used*.

We need three things, all in $O(1)$: find an entry by key, mark it as just used, and find the oldest. A dictionary does the first. A linked list ordered by recency does the other two. Neither can do it alone; together they're perfect. It's the most famous pairing in this guide, and it's Section 8's sentinel ring with a job.

<!-- from hopline/cache.py -->
```python
    def get(self, key, make):
        """The cached value for key, or make() stored and returned."""
        node = self.nodes.get(key)
        if node is not None:
            self.hits += 1
            self._unlink(node)
            self._push_newest(node)
            return node.value
        self.misses += 1
        value = make()
        if len(self.nodes) >= self.capacity:
            oldest = self.end.prev
            self._unlink(oldest)
            del self.nodes[oldest.key]
        node = _Node()
        node.key, node.value = key, value
        self.nodes[key] = node
        self._push_newest(node)
        return value
```

Each node stores its own key, which looks redundant until you evict one: you find the oldest through the list, and need its key to delete it from the dictionary.

In Python you'd normally use `functools.lru_cache`, or an `OrderedDict` with `move_to_end`. Our tests use exactly that `OrderedDict` version as the oracle.

#### Choosing the Key

The key decides whether a cache is useful, and whether it's *correct*. The obvious key is `(from, to, time)`. But with time in seconds, two people asking a moment apart never share an answer. So Hopline rounds the start **up** to the next whole minute first. Rounding up means the rider may be told to leave up to 59 seconds later than they could, never earlier than they can. Rounding down would sometimes recommend a bus that's already gone.

#### Does It Help?

Simulate a rush hour: 20,000 requests over 60 minutes, drawn from 3,000 routes, where a few are very popular and most are rare. (Popularity in real systems tends to look like that.)

<!-- timing -->
```text
capacity       hit rate
     100             3%
   1,000            22%
   5,000            40%
  20,000            44%      never full: the rest are first-time requests

20,000 requests, no cache     9.2 s
20,000 requests, 5,000 slots  5.5 s
one hit                       0.3 us
```

A hit is more than a thousand times faster than a search, yet the total falls by only about 40%, because **the misses dominate**. If 40% of the work becomes free, you still pay for the other 60%. That's Amdahl's law, and it's why improving a hit rate from 90% to 95% (halving the misses) is worth more than it sounds.

Notice also the shape: from 5,000 slots to 20,000 costs four times the memory for four more points. Plot the hit rate against size before you buy memory.

> **Try It Yourself (8 mins):** (a) With capacity 2, requests arrive for A, B, A, C, B. Which are hits, and what's in the cache at the end? (b) What access pattern makes LRU fail completely, with a cache of size 100? (c) If the hit rate is 40% and hits are free, what's the best possible speedup? What about 95%?

### 33. When the Bus Is Late

The timetable is a promise. Then it rains. Hopline has to accept news like "the 7:55 on line 9 is running four minutes late" and get every later answer right.

#### A Scheduler Is a Heap With a Clock

Delays are announced now and take effect later; so do planned closures and cache cleanups. The scheduler answers one question over and over: *what's due next?*

<!-- from hopline/schedule.py -->
```python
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
```

Everything from Section 12 shows up: the ticket is the tiebreaker, and canceling is lazy. We forget the action, and the heap entry is ignored when it surfaces. Time is a number you pass in rather than the real clock, which means tests can run a whole day in a millisecond.

#### Applying a Delay

For each leg of the late trip, remove the old departure from the sorted list and insert the new one with `insort`. That's $O(D)$ shifting for $D$ departures, on lists of about a hundred items. A balanced tree would have a better big-O and lose. The list stays sorted, so binary search still works. And since each leg still has a single running time, the FIFO promise from Section 29 survives, even when the late bus is overtaken by the one behind it.

#### The Cache Is Now Lying

Every cached trip might be wrong. The simple fix is to throw them all away:

<!-- from hopline/app.py -->
```python
    def delay(self, line, trip_start, late, from_index=0):
        self.city.delay(line, trip_start, late, from_index)
        self.cache.clear()
```

That feels wasteful, and here's a tempting improvement: remember which lines each cached trip uses, and discard only those that ride the late bus. A trip that doesn't use it can't be affected. Right?

```python
from hopline.city import City, add_line, clock
from hopline.route import route_v2

town = City(names=["Home", "Corner", "Office"], xy=[(0, 0), (300, 0), (4000, 0)],
            legs=[[], [], []], walks=[[], [], []])
town.walks[0].append((1, 240))                              # 4 minutes to the corner
add_line(town, "9", [1, 2], [600], [7 * 3600 + 3600 + 120, 8 * 3600 + 1200])

for news in ("on time", "8:02 bus is 5 minutes late"):
    if news != "on time":
        town.delay(0, 8 * 3600 + 120, 300)
    arrive, steps = route_v2(town, 0, 2, 8 * 3600)
    print(f"{news}: catch the {clock(steps[-1][2])}, arrive {clock(arrive)}")
```
```text
on time: catch the 08:20, arrive 08:30
8:02 bus is 5 minutes late: catch the 08:07, arrive 08:17
```

You leave home at 8:00 and reach the corner at 8:04, too late for the 8:02. Your cached trip uses the 8:20 and never touches the 8:02. Then the 8:02 runs late, and suddenly you can catch it. **A delay can make other people's trips better,** so the "smart" invalidation would keep serving a stale, worse answer. It's not a contrived case, either: delaying single trips in the full city turns up examples right away.

Clearing everything is simple and correct. If you needed better, you'd let answers expire after a short time, or clear only when a delay touches the relevant hours. Start with correct.

#### The Departure Board

"What are the next five buses from here?" Each line's departures are already sorted, so this is a merge of sorted streams, stopping early:

<!-- from hopline/schedule.py -->
```python
def upcoming(leg, now):
    first = bisect_left(leg.deps, now)
    return ((dep, leg.line, leg.to) for dep in islice(leg.deps, first, None))


def board(city, stop, now, n=5):
    """The next n departures from a stop, merged from every line that serves it."""
    return list(islice(heapq.merge(*(upcoming(leg, now) for leg in city.legs[stop])), n))
```

It takes about 3 microseconds, because nothing beyond the fifth departure is ever computed.

Why is `upcoming` a separate function? An earlier draft put that expression directly inside the loop over legs. Generators are lazy, so by the time each one ran, the loop variable `leg` had moved on, and buses were listed under the wrong line. The times were perfect. Only the comparison against a plain sorted list caught it.

> **Try It Yourself (8 mins):** (a) What would happen to equal-time events in the scheduler if `heappush` stored `(time, action)` with no ticket? (b) Someone schedules and cancels a million events. What happens to the heap, and how would you fix it? (c) Rewrite `board` without `merge`, by collecting the next five from each line and sorting. When is that better?

### 34. Change the Algorithm, Not the Code

We've been polishing Dijkstra. Is there a different way to see the problem?

Buses can't go back in time. So put *every* departure of the day in one array, sorted by time, and read it once from your start time onward. For each entry, ask: can I be at that stop by then? If so, does it get me to the next stop sooner? By the time you read a departure, everything that could have brought you to it is already behind you. That's a DP over time, and no priority queue is needed for the rides. It's called the **Connection Scan Algorithm**, published in 2013 by researchers in Karlsruhe.

<!-- from hopline/route.py -->
```python
    for i in range(bisect_left(connections, (start,)), len(connections)):
        dep, arr, u, v, line = connections[i]
        if dep >= best[target]:
            break                                     # nothing later can help
        if best[u] <= dep and arr < best[v]:
            best[v] = arr
            came[v] = (u, line, dep, arr)
            todo.append((arr, v))
            walk_from_todo()
```

It's simple and elegant, it passes every test, and in Python it's **eight times slower than what we had**: 2.81 ms against 362 µs.

What went wrong? Nothing. It reads *every* departure in the city during your trip, thousands of them, most on the far side of town. A\* never looks at those. The scan's advantage is that each look is nearly free: consecutive entries in one flat array, just what caches love. But in Python, "one flat array" is a list of pointers to tuples of pointers to integers. The interpreter's overhead buries the benefit.

#### Same Algorithm, Real Arrays

So give it the memory layout it was designed for. `code/c/scan.c` is the same algorithm over an array of plain C structs, called from Python with `ctypes`:

<!-- from c/scan.c -->
```c
    for (int i = lo; i < nhops && hops[i].dep < best[target]; i++) {
        const hop *h = &hops[i];
        if (best[h->from] <= h->dep && h->arr < best[h->to]) {
            best[h->to] = h->arr;
            spread(h->to, best, target, first, walk_to, walk_secs, ring, nstops, waiting);
        }
    }
```

<!-- timing -->
```text
version                          median      worst
v3  A* in Python                 362 us    1.13 ms
connection scan in Python       2.81 ms    9.44 ms
connection scan in C            59.5 us     205 us
```

Nearly fifty times faster than its Python twin. To be fair, that isn't a verdict on the *algorithm*: A\* in C would be much faster too. (Our C version also returns only the arrival time, not the route.) The lesson is that an algorithm, a language and a memory layout are one package, and you have to measure the package.

![Horizontal bar chart on a log scale of median time per trip for six versions of the router, from version 0 at the top to the C scan at the bottom, each bar labeled with its time](figures/scoreboard.svg)

*Figure 14. The whole story, on a logarithmic scale. The hatched bars are the connection scan.*

#### The Bug That Wasn't Wrong

The first draft of that C program was *slower* than the Python one, at about 6 ms, while returning perfect answers. The culprit was one word. When a stop improves, the improvement must spread to its neighbors on foot, and the stops waiting to be processed were kept in a **stack**. Here's the effect in Python, counting how many stops get processed to spread walking times over the whole city:

```python
from collections import deque
from math import inf
from hopline.city import make_city

def spread(city, start, take):
    best, waiting, processed = [inf] * len(city.names), deque([start]), 0
    best[start] = 0
    while waiting:
        u = take(waiting)
        processed += 1
        for v, secs in city.walks[u]:
            if best[u] + secs < best[v]:
                best[v] = best[u] + secs
                if v not in waiting:
                    waiting.append(v)
    return processed

small = make_city(width=16, height=12, n_lines=2)
print("queue:", spread(small, 0, deque.popleft))
print("stack:", spread(small, 0, deque.pop))
```
```text
queue: 192
stack: 28755
```

That's a small 16-by-12 corner of a city. On the full map, starting from the middle, the queue processes 1,200 stops and the stack about 4.2 million. A stack dives down one long, winding path and assigns terrible times to everything along it, then has to correct them all, over and over. A queue spreads outward evenly, so nearly every first answer is already right. Same loop, same result, thousands of times the work. The C code now uses Section 9's ring buffer.

#### What Hopline Taught

1. The representation (legs with sorted times) made every later improvement possible.
2. The biggest wins were the plain ones: a heap, a binary search, a precomputed dictionary.
3. The theoretically best structure lost twice, to something simpler that was good enough.
4. Correctness bugs and speed bugs both hid behind right-looking output. The oracle caught one kind; the benchmark caught the other.

> **Try It Yourself (10 mins):** (a) Roughly how many connections does the scan read for a 45-minute trip, if about 400,000 departures are spread over 19 hours? (b) A delay changes about 30 connections in the sorted array. What does updating it cost, compared with updating the legs? (c) Suppose you need arrival times from one stop to *all* the others. Which algorithm looks better now, and why?

## Part 5: The Real World

### 35. Useful Lies: Randomness and Approximate Structures

What if you gave up a little certainty? It turns out you can buy an astonishing amount of memory with it.

#### Randomness as a Tool

We've used randomness twice already: a random pivot protects quicksort from bad inputs, and a secret random seed protects hash tables from attackers. In both cases the *answer* is always right and only the running time is up to chance. Those are called **Las Vegas** algorithms. The other kind, **Monte Carlo**, has fixed time and a small, controllable chance of being wrong. If a random check misses a fault with probability at most 1/4, twenty independent checks miss it with probability at most $4^{-20}$, under one in a trillion. That's how cryptography software tests huge numbers for primality.

#### Bloom Filters: "Definitely Not" or "Probably"

A **Bloom filter** is a set that never stores its items. It's a row of bits. To add an item, hash it $k$ ways and turn on those $k$ bits. To check, look at the same bits: if any is off, the item was *definitely never added*. If all are on, it was *probably* added, or else other items happened to light up the same bits.

```python
import hashlib
from math import ceil, log

class Bloom:
    def __init__(self, expected, error):
        self.m = ceil(-expected * log(error) / log(2) ** 2)      # bits
        self.k = max(1, round(self.m / expected * log(2)))       # hashes per item
        self.bits = bytearray(self.m // 8 + 1)

    def _spots(self, item):
        h = hashlib.blake2b(item.encode(), digest_size=16).digest()
        a, b = int.from_bytes(h[:8]), int.from_bytes(h[8:]) | 1
        return ((a + i * b) % self.m for i in range(self.k))     # k hashes from 2

    def add(self, item):
        for s in self._spots(item):
            self.bits[s // 8] |= 1 << s % 8

    def __contains__(self, item):
        return all(self.bits[s // 8] >> s % 8 & 1 for s in self._spots(item))

seen = Bloom(100_000, 0.01)
for i in range(100_000):
    seen.add(f"user{i}")
missed = sum(f"user{i}" not in seen for i in range(100_000))
false_alarms = sum(f"guest{i}" in seen for i in range(100_000))
print(f"{len(seen.bits) // 1000} KB, {seen.k} hashes, "
      f"missed {missed}, false alarms {false_alarms / 100_000:.2%}")
```
```text
119 KB, 7 hashes, missed 0, false alarms 1.03%
```

About ten bits per item for a 1% error rate, however long the items are. Databases put one in front of each file on disk: "is this key in here?" If it says no, that's a slow disk read avoided. The catch is that you can't remove items (turning off a bit might erase someone else), and if you add far more than you planned for, nearly everything looks present.

![Line chart of false positive rate against bits per item for a Bloom filter, falling in a straight line on a log scale, with measured points sitting on the predicted curve](figures/bloom.svg)

*Figure 15. Every extra five bits or so per item cuts the false alarms about tenfold. Markers are measured; the line is theory.*

#### HyperLogLog: Counting a Crowd by Its Luckiest Member

How many *different* visitors came today? Exactly answering means remembering all of them. **HyperLogLog** estimates it in a few kilobytes. Flip a coin until you get heads, and remember your longest run of tails. If your best streak is 10, you've probably played about a thousand rounds. Hashes are coin flips: a hash that starts with many zero bits is rare, so the longest run of zeros you've seen hints at how many *distinct* items there were. Repeats don't matter, since the same item gives the same hash.

One streak is a noisy guess, so split the items into many groups, keep a record for each, and average cleverly:

```python
def hll_estimate(items, p=12):
    m = 1 << p                                      # number of groups
    longest = [0] * m
    for item in items:
        h = int.from_bytes(hashlib.blake2b(item.encode(), digest_size=8).digest())
        group, rest = h >> (64 - p), h & ((1 << (64 - p)) - 1)
        zeros = (64 - p) - rest.bit_length()
        longest[group] = max(longest[group], zeros + 1)
    return 0.7213 / (1 + 1.079 / m) * m * m / sum(2.0 ** -r for r in longest)

visits = (f"user{i % 300_000}" for i in range(900_000))    # everyone visits 3 times
guess = hll_estimate(visits)
print(f"about {guess:,.0f} distinct, off by {abs(guess - 300_000) / 300_000:.1%}")
```
```text
about 295,042 distinct, off by 1.7%
```

The typical error is about $1.04/\sqrt{m}$, so 1.6% here, with 4,096 tiny counters. Redis has this built in as `PFADD` and `PFCOUNT`, using at most 12 KB for a typical error of 0.81%. (Our version skips the correction needed for small counts.) Even better, two of these can be merged by taking the larger value in each group, so a hundred servers can count separately and combine.

#### Skip Lists: Balance by Coin Flip

A **skip list** is a sorted linked list with express lanes. Every node is in the bottom lane; flip a coin for each to decide whether it's also in the next lane up, and again for the one above. Searching starts in the fastest lane and drops down when it would overshoot. You get $O(\log n)$ *expected* search, insert and delete, with no rotations at all. Redis uses one for its sorted sets, and the idea is popular for data shared between threads, because inserting changes only a few nearby links.

> **Try It Yourself (8 mins):** (a) A Bloom filter says "no." Can it be wrong? It says "yes." Can it be wrong? (b) How many bits per item do you need for a 0.1% error rate? (Use the formula in the code.) (c) A teammate wants to use a Bloom filter to decide who's banned from a site. What goes wrong, and for whom?

### 36. Too Big for Memory, Too Many Threads

Both of these deserve their own books. Here's enough to recognize them and not get hurt.

#### When the Data Doesn't Fit

If data lives on disk, stop counting steps and start counting **block transfers**. Reading one byte costs about as much as reading several kilobytes, so the winning designs read and write in big sequential chunks.

**External merge sort** is the classic. Read as much as fits in memory, sort it, and write it out as a sorted run. Repeat. Then merge all the runs at once with a heap, holding only a small buffer from each:

```python
import heapq
import tempfile

def sort_big_file(lines, chunk_size, out):
    """Sort lines (each ending in a newline), holding about chunk_size at a time."""
    runs = []
    chunk = []
    def flush():
        run = tempfile.TemporaryFile("w+")
        run.writelines(sorted(chunk))
        run.seek(0)
        runs.append(run)
        chunk.clear()
    for line in lines:
        chunk.append(line)
        if len(chunk) == chunk_size:
            flush()
    if chunk:
        flush()
    out.writelines(heapq.merge(*runs))
    for run in runs:
        run.close()
    return len(runs)

with tempfile.TemporaryFile("w+") as out:
    lines = (f"{i * 7919 % 10_007:05d}\n" for i in range(10_007))
    runs = sort_big_file(lines, 1_000, out)
    out.seek(0)
    result = out.read().split()
print(runs, "runs;", result[:3], result == sorted(result), len(result))
```
```text
11 runs; ['00000', '00001', '00002'] True 10007
```

Sorted runs that get merged later are also the heart of many modern databases. The **log-structured merge tree** (LSM tree) collects writes in memory, flushes them as sorted files, and merges files in the background, with Bloom filters to skip files that can't contain a key. B-trees update in place and favor reads; LSM trees write sequentially and favor writes.

Before you build any of this: `sort` on the command line already does an external sort, SQLite handles more data than most people expect, and a machine with a lot of memory may cost less than your week.

#### When There's More Than One Thread

An operation as innocent as `count += 1` is three steps: read, add, write. Two threads can both read 5 and both write 6. Every structure in this guide breaks in some similar way when two threads change it at once. A rotation half done is a tree with a missing branch.

In order of how often you should choose them:

1. **Don't share.** Give each worker its own data and combine at the end. HyperLogLog's merge is a lovely example.
2. **Pass messages** through a queue somebody else has already made safe (`queue.Queue` in Python). One thread owns the structure; the rest send requests.
3. **One lock** around the whole structure. Boring and correct, and often fast enough.
4. **Several locks:** for example, one per section of a hash table. More speed, and now you can deadlock. If you ever need two locks at once, always take them in the same order.
5. **Lock-free structures,** built from the processor's atomic compare-and-swap instruction. Use a well-known library's. Writing your own is a specialty.

> [!WARNING]
> **"But Python has the GIL."** The global interpreter lock makes single operations such as `list.append` safe. It never made *sequences* of them safe: "if the key isn't there, add it" can interleave with another thread. And the free-threaded builds of Python, officially supported since 3.14, don't have that lock at all. Write code that would be right without it.

> **Try It Yourself (6 mins):** (a) You must sort 100 GB with 4 GB of memory. How many runs, roughly? If the merge gives each run an equal buffer, how big is each? (b) Which structure in Hopline would break first if two threads called `plan` at once, and what's the simplest fix? (c) Why is merging 25 runs in one pass better than merging them two at a time?

### 37. Problems Nobody Can Solve Quickly

Some problems look just like the ones you've been solving and are, as far as anyone knows, completely different. Being able to spot them saves you weeks.

- Fewest edges between A and B: easy (BFS). A route that visits *every* stop exactly once: hard.
- Connect all the cities with the least cable: easy (spanning tree). The shortest round trip through all of them: hard. That's the **traveling salesman problem**, or TSP.
- Schedule the most meetings in one room: easy (greedy). Fit weighted items exactly into a budget: hard.

#### P, NP and NP-Hard in Plain Words

**P** is the set of yes/no problems you can *solve* in polynomial time. **NP** is the set where, if the answer is yes, someone can show you a proof that you can *check* in polynomial time. Sudoku is the feel of it: filling in the grid is hard, checking a filled grid is easy.

A problem is **NP-hard** if a fast method for it would give you a fast method for *everything* in NP. Problems that are both NP-hard and in NP are **NP-complete**, and thousands of practical ones are known. They stand or fall together. Either all of them have fast algorithms or none do, and nobody has proved which. That's the **P versus NP** question, with a \$1 million prize from the Clay Mathematics Institute still unclaimed. Most experts expect the answer is "none do."

"NP" does *not* stand for "not polynomial." It means *nondeterministic polynomial*, and everything in P is also in NP.

#### Spotting One

Suspect NP-hardness when you must choose a *subset* or an *ordering*, choices interfere with each other globally, and every greedy idea has a counterexample. Then look it up under its classic name: knapsack, bin packing, set cover, graph coloring, job-shop scheduling, satisfiability, TSP. If your problem contains one of those as a special case, stop hunting for the perfect fast algorithm.

#### What to Do About It

"NP-hard" means *no known algorithm is fast on every input*. It doesn't mean give up. Yours may be small, or friendly, or tolerant of "good enough."

1. **Is it small?** Twenty items have about a million subsets. Just try them all.
2. **Is a number small?** Knapsack's table is quick when the limit is modest.
3. **Is your case special?** Hard on general graphs, easy on trees, is a common pattern.
4. **Use a solver.** Modern constraint and integer-programming solvers are astonishing. OR-Tools from Google is free and open source, and its CP-SAT solver handles many real scheduling problems. The largest TSP route proved optimal so far has 85,900 stops.
5. **Use an approximation with a guarantee,** where one exists.
6. **Use a heuristic:** start with something reasonable and keep improving it.

Here's number 6 against number 1 on a small round trip. Start greedy (always go to the nearest unvisited stop), then repeatedly reverse any stretch of the route when that makes it shorter. That improvement step is called **2-opt**.

```python
import random
from itertools import pairwise, permutations
from math import dist

def length(tour):
    return sum(dist(a, b) for a, b in pairwise(tour + tour[:1]))

def nearest_first(points):
    left, tour = set(points[1:]), [points[0]]
    while left:
        tour.append(min(left, key=lambda p: (dist(tour[-1], p), p)))
        left.remove(tour[-1])
    return tour

def two_opt(tour):
    improved = True
    while improved:
        improved = False
        for i in range(1, len(tour) - 1):
            for j in range(i + 1, len(tour)):
                new = tour[:i] + tour[i:j + 1][::-1] + tour[j + 1:]
                if length(new) < length(tour) - 1e-9:
                    tour, improved = new, True
    return tour

rng = random.Random(12)
points = [(rng.randrange(100), rng.randrange(100)) for _ in range(9)]
greedy = nearest_first(points)
exact = min(length([points[0], *rest]) for rest in permutations(points[1:]))
print(f"nearest first {length(greedy):.1f}, with 2-opt {length(two_opt(greedy)):.1f}, "
      f"best possible {exact:.1f}")
```
```text
nearest first 222.6, with 2-opt 217.8, best possible 217.8
```

Nine points means 40,320 orders to check. Twenty would mean over $10^{17}$. The heuristic doesn't care.

> **Try It Yourself (8 mins):** (a) Sort these into "known fast" and "NP-hard": fewest coins with small amounts; coloring a map with the fewest colors; the longest route without repeating a stop; matching people to jobs. (b) At a billion orders per second, how long would brute force take for 20 cities with the start fixed? (c) Your boss wants the *optimal* delivery route for 60 stops by tomorrow. What do you say, in two sentences?

### 38. Picking a Structure

Don't start from the structures. Start from the **questions you'll ask, and how often**. Write them down with rough counts: "look up by ID, constantly; insert, sometimes; list in date order, once a day." Then pick what makes the frequent questions cheap.

```mermaid
flowchart LR
    A{"What do you ask most?"} -->|"by position"| B["Dynamic array"]
    A -->|"is it there? what goes with it?"| C["Hash table"]
    A -->|"next, nearest, range"| D{"Does it change often?"}
    A -->|"smallest or most urgent"| E["Heap"]
    A -->|"first in, last in"| F["Deque or stack"]
    A -->|"starts with..."| G["Sorted array or trie"]
    A -->|"are these connected?"| H["Union-find or graph search"]
    D -->|"rarely"| I["Sorted array + binary search"]
    D -->|"yes"| J["Balanced tree, B-tree, SortedDict"]
```
*Figure 16. A starting point, not a law.*

| Structure | Find by key | Insert | Delete | Smallest | In order | Note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Dynamic array | $n$ | 1 at end* | $n$ | $n$ | sort first | the default |
| Sorted array | $\log n$ | $n$ | $n$ | 1 | yes | superb for reading |
| Hash table | 1 expected | 1 expected* | 1 expected | $n$ | no | the workhorse |
| Balanced tree | $\log n$ | $\log n$ | $\log n$ | $\log n$ | yes | does everything decently |
| Binary heap | $n$ | $\log n$ | $\log n$ (top) | 1 | no | only knows the top |
| Linked list | $n$ | 1 at a known node | 1 at a known node | $n$ | no | needs a handle |
| Trie | word length | word length | word length | easy | yes | prefixes; memory-hungry |

*(\* = amortized.)*

#### Combine Them

Real designs often pair two structures, each covering the other's weakness. An LRU cache is a dictionary plus a linked list. A leaderboard is a dictionary (player to score) plus a sorted structure (score to player). A set with a fast "give me a random member" is a dictionary (item to position) plus an array. The price is keeping both in step on every change, so put them inside one class and let nobody touch the parts.

#### Defaults That Rarely Embarrass You

- Start with a list and a dictionary. They cover a surprising share of all programs.
- If the data must outlive the program, or several people need it, use a database.
- Prefer the standard library to your own version, and your own simple version to a clever package you don't understand.
- Under about a hundred items, almost anything works. Pick the clearest.

> **Try It Yourself (10 mins):** Pick structures for each. (a) A game's top 100 scores, updated constantly. (b) Undo and redo in an editor. (c) "Has this web address been crawled?" for a billion addresses, where a few wrong skips are acceptable. (d) A parking garage that always assigns the lowest-numbered free spot. (e) A set that supports add, remove and *uniformly random member*, all in constant time. Sketch the code for this one.

### 39. Interviews, Honestly

Algorithm interviews are a strange ritual. They test a real skill (reasoning about code out loud) under unreal conditions (a stranger, a timer, a problem you'll never see at work). You can be a very good engineer and be bad at them, and the reverse. But since many companies still use them, here's how to prepare without letting it eat your life.

#### In the Room

1. **Repeat the problem back and ask about it.** How big is the input? Can it be empty? Duplicates? Is it sorted? The size nearly tells you the intended complexity: 20 items allows $2^n$, a few thousand allows $n^2$, a million means $n \log n$ or better.
2. **Work a small example by hand,** out loud. You'll often do the algorithm before you've named it.
3. **State the brute force and its cost.** It proves you understood, and it's a fallback.
4. **Look for the waste.** What gets recomputed? What gets searched for repeatedly? Would sorting help? Would a dictionary?
5. **Agree on a plan before you write code.**
6. **Write plain code with good names.** Say your invariant.
7. **Test it yourself** on the example, then on empty, single-item, and all-the-same inputs. Finding your own bug counts in your favor.

If you're stuck, say what you're thinking and where it breaks. Silence is the only thing nobody can give you credit for.

#### Clues in the Question

| If you hear… | Try… |
| :--- | :--- |
| "sorted," or "smallest X that still works" | binary search |
| "contiguous," "substring," "at most k" | sliding window, prefix sums |
| "top k," "k closest," "merge k" | heap |
| "count," "group," "seen before" | dictionary |
| "all combinations," "every arrangement" | backtracking |
| "fewest," "how many ways," "best total" | dynamic programming (check greedy first) |
| "depends on," "before" | topological sort |
| "connected," "islands," "groups" | BFS, DFS or union-find |
| "next greater," "matching" | stack |

#### Practicing Without Burning Out

- **Learn patterns, not problems.** Do three or four problems of one kind, then write one paragraph on what they had in common.
- **Use a timer to learn, not to suffer.** Try for 25 to 30 minutes. If you're stuck, read the solution, close it, and write it yourself. Come back in a few days and do it from scratch.
- **Practice talking.** Explain solutions out loud to a friend, or to a chair.
- **Stop at enough.** A steady hour a day for a month or two beats a panicked marathon.

LeetCode and NeetCode are the usual places to practice interview-style questions. The CSES Problem Set and Codeforces lean toward competitive programming. Advent of Code (12 puzzles each December, since 2025) is the most fun.

#### AI in the Room

The rules are changing and they aren't consistent. Some companies now run interviews where an AI assistant is allowed, or even expected; many others forbid it and treat it as cheating. **Ask the recruiter, in writing, and follow the answer.** Where it's allowed, the skill being judged moves up a level: can you tell whether the generated code is correct, what it costs, and where it breaks? That's Parts 1 and 5 of this guide.

And keep it in proportion. An interview that goes badly is one noisy measurement. You know from Section 2 what to do with those.

> **Try It Yourself (25 mins):** Set a timer and talk out loud. *Given a list of daily temperatures, return, for each day, how many days until a warmer one (0 if never).* Start with the brute force and its cost, then find the waste. (Hint: which earlier days are still waiting for an answer, and what's true about their temperatures?)

### 40. My Algorithm Is Wrong or Slow, Now What?

Don't stare, and don't start changing things at random. First decide which problem you have, because the fixes have nothing in common.

#### It Gives the Wrong Answer

1. **Shrink the input.** Find the smallest case that fails. Let Hypothesis do it, or cut the input in half and see which half still fails. A bug on 4 items is nearly solved; a bug on 40,000 is a mystery novel.
2. **Do that case by hand,** then compare step by step with what the code does. Print the loop variables, or use `breakpoint()`.
3. **Check the invariant** with an `assert` inside the loop. The first pass where it fails is where the bug is.
4. **Walk the edges:** empty; one item; two items; all equal; already sorted; reversed; negative numbers; the target first, last, and missing.
5. **Question the specification.** What *should* happen for ties, for duplicates, for an empty list? Half of all "wrong answers" are disagreements about the question.

| Symptom | Usual suspect |
| :--- | :--- |
| Off by one | `<` or `<=`; `mid` or `mid + 1`; is the end included? |
| Every saved result is identical, or empty | You stored the working list, not a copy of it |
| Right the first time, wrong the second | A mutable default argument, or leftover state |
| Loops forever | Nothing shrinks on some branch; `low = mid` |
| Keys vanish from a dictionary | A key changed after insertion; `__eq__` without a matching `__hash__` |
| Right on small inputs, wrong on large | Integer overflow (C, Java), float rounding, or a greedy choice that only usually works |
| Shortest path isn't shortest | Negative edges; A\* guess too high; stale heap entries not skipped |
| DP is off by a little | First row or column; fill order; item reused because the loop goes up |
| Changes from run to run | Depends on set order, unseeded randomness, or threads |

#### It's Right but Slow

1. **Measure.** Profile it. The slow part is often not where you'd bet.
2. **Do the doubling test** (Section 4). Ratio near 2? The algorithm is fine, so work on constants. Near 4 or worse? You have a hidden loop, and no amount of polishing will save you.
3. **Look for the hidden loop:** `in` on a list, `pop(0)`, `insert(0, …)`, slicing inside a loop, string `+=`, a query per row, sorting inside a loop.
4. **Look for repeated work.** Cache it, precompute it, or keep it up to date as you go.
5. **Reach for a better arrangement** (Section 38).
6. **Only then tune constants:** built-ins instead of Python loops, NumPy for numbers, a flat layout, a compiled language for the innermost loop.
7. **Check that the answers didn't change,** and measure again.

If memory is the problem, the same list applies: use generators instead of lists, arrays of numbers instead of lists of objects, and stream instead of loading.

> [!TIP]
> **Stop when it's fast enough.** Decide the target before you start ("under 50 ms for the biggest customer"). Without one, optimization is a hobby. Hopline's version 3 meets any reasonable target for one city. The C version was for learning.

#### Where to Go Next

Pick one of these and build it, with an oracle and a benchmark: a text editor's buffer, a spell checker, a maze generator and solver, a tiny search engine for your own notes, or a file-sync tool that sends only the chunks that changed. You'll use most of this guide without planning to.

That's the real definition of pro enough. Not that you remember how to delete from an AVL tree, but that when something is slow or wrong, you know which question to ask next.

> **Try It Yourself (10 mins):** This function is meant to return the items that appear in both lists, without repeats, in the order of the first. It's slow *and* it has a bug. Find both. `def common(a, b, out=[]): [out.append(x) for x in a if x in b and x not in out]; return out`

## Appendix A: The "Pro Enough" Algorithms Cheat Sheet

### How Big Is Too Big?

Rough sizes that finish in about a second in plain Python. Compiled code handles 20 to 100 times more work.

| Growth | Largest comfortable $n$ | Typical method |
| :--- | :--- | :--- |
| $O(n!)$ | 9 or 10 | try every order |
| $O(2^n)$ | about 20 | try every subset |
| $O(n^3)$ | about 200 | three nested loops |
| $O(n^2)$ | a few thousand | every pair, simple DP |
| $O(n \log n)$ | about a million | sort, heap |
| $O(n)$ | several million | one pass |
| $O(\log n)$ | anything | binary search |

### Python: What to Type

| Job | Code | Cost |
| :--- | :--- | :--- |
| Stack | `s = []; s.append(x); s.pop()` | $O(1)$ |
| Queue | `q = deque(); q.append(x); q.popleft()` | $O(1)$ |
| Last $k$ items | `deque(maxlen=k)` | $O(1)$ each |
| Seen before? | `x in some_set` | $O(1)$ expected |
| Count things | `Counter(xs)`; `.most_common(k)` | $O(n)$; $O(n \log k)$ |
| Group things | `d = defaultdict(list); d[key].append(x)` | $O(n)$ |
| Smallest next | `heapq.heappush(h, x)`; `heapq.heappop(h)` | $O(\log n)$ |
| Top $k$ | `heapq.nlargest(k, xs, key=f)` | $O(n \log k)$ |
| Merge sorted streams | `heapq.merge(a, b, c)` | $O(\log k)$ each |
| First index with `xs[i] >= v` | `bisect_left(xs, v)` | $O(\log n)$ |
| First index with `xs[i] > v` | `bisect_right(xs, v)` | $O(\log n)$ |
| Sort by two fields | `sorted(xs, key=lambda x: (-x.score, x.name))` | $O(n \log n)$ |
| Running totals | `[0, *accumulate(xs)]` | $O(n)$ |
| Remember results | `@functools.cache` | per distinct call |
| Dependency order | `graphlib.TopologicalSorter(needs).static_order()` | $O(V + E)$ |
| Sorted and changing | `SortedDict`, `SortedList` (sortedcontainers) | about $O(\log n)$ |

### Hidden Loops (Things That Look Like One Step)

| Looks innocent | Really costs | Instead |
| :--- | :--- | :--- |
| `x in some_list` | $O(n)$ | a set |
| `xs.pop(0)`, `xs.insert(0, x)` | $O(n)$ | `deque` |
| `s += piece` in a loop | up to $O(n)$ each | collect, then `"".join(parts)` |
| `xs[1:]` in a recursive call | $O(n)$ | pass an index |
| `min(xs)` in a loop | $O(n)$ | a heap |
| `sorted(xs)` in a loop | $O(n \log n)$ | sort once, or `insort` |
| `del xs[i]` while filtering | $O(n)$ | build a new list |

### Templates

| Technique | Skeleton |
| :--- | :--- |
| Boundary search | `while lo < hi: mid = (lo+hi)//2;` if test: `hi = mid`, else `lo = mid+1` |
| Sliding window | for each right edge: add it; while the rule is broken: remove left, advance left |
| BFS | queue; mark as seen when *adding*; pop, visit neighbors |
| DFS, no recursion | stack; pop; skip if seen; push neighbors |
| Dijkstra | heap of `(cost, node)`; pop; skip if stale; relax neighbors |
| Backtracking | choose; recurse; un-choose; copy when saving |
| DP | sentence, recursion, `@cache`, table, trace back |
| Greedy | sort by the right key; take if it fits; *prove it or test it* |
| Union-find | `find` with path halving; link the small root under the big one |

### Sorting at a Glance

| Need | Use |
| :--- | :--- |
| Nearly anything | the library sort |
| Ties must keep their order | a stable one (Python and JavaScript always are) |
| Small integers | counting or radix sort |
| Doesn't fit in memory | external merge sort |
| Only the middle or the $k$-th | quickselect |

### Before You Say "Done"

- Empty, one item, all equal, sorted, reversed, negatives, duplicates.
- Compared with a brute-force version on small random inputs.
- Doubling test on realistic data.
- One comment stating the invariant.

## Appendix B: The "Pro Enough" Glossary

### A

- **A\* (A star):** Shortest-path search that adds an optimistic estimate of the remaining cost to focus the exploration.
- **Abseil:** Google's open-source C++ library, home of the original Swiss tables.
- **Adjacency list:** A graph stored as a list of neighbors for each vertex.
- **Admissible:** Describes an A\* estimate that never overestimates the true remaining cost.
- **Advent of Code:** A yearly December set of small programming puzzles.
- **Aho–Corasick:** An algorithm that finds many patterns in one pass, using a trie with fallback links.
- **Algorithm:** A precise, finite recipe for turning inputs into outputs.
- **Amdahl's law:** The overall speedup is limited by the part you didn't speed up.
- **Amortized cost:** Average cost per operation over a whole sequence, guaranteed, with rare expensive steps paid for by cheap ones.
- **Array:** Equal-sized slots side by side in memory, reachable by index in one step.
- **`array.array`:** A Python standard-library type that stores plain numbers contiguously.
- **AVL tree:** A binary search tree that keeps the heights of each node's two sides within one of each other.

### B

- **B-tree:** A balanced search tree with many keys per node; the standard database index.
- **Backtracking:** Exploring choices one at a time and undoing each before trying the next.
- **Bellman–Ford:** A shortest-path algorithm that allows negative weights and detects negative loops.
- **BFS (Breadth-First Search):** Exploring a graph in rings, nearest first, using a queue.
- **Big-O:** Notation for how cost grows with input size, ignoring constant factors.
- **Binary search:** Finding a boundary in ordered data by halving the range each step.
- **`bisect`:** Python's binary search module.
- **Bloom filter:** A compact set that can say "definitely not" or "probably."
- **BST (Binary Search Tree):** A tree with smaller keys to the left and larger keys to the right of every node.
- **Bucket:** A slot, or small group of items, that a hash or grid cell maps to.

### C

- **Cache:** A small fast store of recently used data, in hardware or in software.
- **Cache line:** The chunk in which data moves between memory and the processor's cache, commonly 64 or 128 bytes.
- **Chaining:** Handling hash collisions by keeping a list in each slot.
- **Codeforces:** A competitive programming site with regular contests.
- **Collision:** Two keys that hash to the same slot.
- **Compare-and-swap:** An atomic processor instruction that updates a value only if it hasn't changed.
- **Connection Scan Algorithm:** Transit routing by one pass over all departures in time order.
- **Consistent:** Describes an A\* estimate that never drops by more than the cost of the step taken.
- **Counting sort:** Sorting small integers by tallying how many there are of each.
- **`cProfile`:** Python's built-in profiler.
- **CP-SAT:** The constraint solver in OR-Tools.
- **CSES Problem Set:** A free collection of classic algorithm problems.
- **`ctypes`:** Python's built-in way to call functions in C libraries.
- **Cut property:** The cheapest edge crossing any split of a graph belongs to some minimum spanning tree.

### D

- **DAG (Directed Acyclic Graph):** A graph with one-way edges and no cycles.
- **Damerau distance:** Edit distance that also counts swapping two neighbors as one edit.
- **Data structure:** A way of arranging data so that certain questions are cheap.
- **Deque:** A double-ended queue; fast at both ends.
- **DFS (Depth-First Search):** Exploring a graph by going as deep as possible, then backing up.
- **Difference array:** Storing changes between neighbors so that a range update takes two steps.
- **Differential testing:** Checking one implementation against another on many inputs.
- **Dijkstra's algorithm:** Cheapest paths from one source when no edge is negative.
- **Divide and conquer:** Splitting a problem into independent parts, solving each, and combining.
- **Doubling test:** Doubling the input and reading the growth from the time ratio.
- **DP (Dynamic Programming):** Solving each overlapping subproblem once and storing the answer.
- **Dynamic array:** An array that grows by copying itself into a bigger block; Python's `list`.

### E

- **Edit distance (Levenshtein distance):** The fewest insertions, deletions and replacements that turn one string into another.
- **Exchange argument:** Proving a greedy choice safe by swapping it into an optimal solution.
- **External merge sort:** Sorting data bigger than memory by writing sorted runs and merging them.

### F

- **Fenwick tree:** An array-based structure for changing values and range sums, both in logarithmic time.
- **FIFO (First In, First Out):** Queue order. In routing: leaving later never gets you there earlier.
- **Floyd–Warshall:** All-pairs shortest paths in cubic time.
- **Floyd's cycle finding:** Detecting a loop with one slow and one fast walker.
- **Free-threaded Python:** Builds of CPython without the global interpreter lock.

### G

- **GIL (Global Interpreter Lock):** The lock that lets only one thread run Python code at a time in standard builds.
- **Graph:** Things (vertices) and connections between them (edges).
- **`graphlib`:** Python's topological sorting module.
- **Greedy algorithm:** One that always takes the best-looking next step and never reconsiders.
- **GTFS (General Transit Feed Specification):** A widely used format for publishing transit timetables.

### H

- **Hash flooding:** An attack that sends many colliding keys to slow a server down.
- **Hash function:** A function that turns a key into a scrambled-looking integer.
- **Hash table:** A structure that finds keys by computing where they should be.
- **hashbrown:** The Swiss-table crate behind Rust's standard `HashMap`.
- **Heap:** A tree, stored in an array, in which every parent comes before its children.
- **`heapq`:** Python's heap module.
- **Heapsort:** Sorting by building a heap and repeatedly removing the top.
- **Heuristic:** A rule that usually helps but isn't guaranteed; also the estimate used by A\*.
- **Huffman coding:** A greedy method that gives common symbols shorter codes.
- **HyperLogLog:** A tiny structure that estimates how many distinct items it has seen.
- **Hypothesis:** Python's property-based testing library.

### I

- **Insertion sort:** Sliding each item into place among those already sorted.
- **Interval scheduling:** Choosing the most non-overlapping intervals; solved by earliest finish.
- **Introsort:** Quicksort that switches to heapsort if recursion gets too deep.
- **Intrusive list:** A linked list whose pointers live inside the stored objects.
- **Invariant:** A statement that stays true every time a loop or operation completes.
- **Inverted index:** A map from each word to the documents that contain it.

### K

- **k-d tree:** A tree that splits points by alternating coordinates, for nearest-neighbor searches.
- **Kadane's algorithm:** A one-pass method for the contiguous run with the largest sum.
- **Kahn's algorithm:** Topological sorting by repeatedly removing items with no unmet needs.
- **KMP (Knuth–Morris–Pratt):** Substring search that never moves backward in the text.
- **Knapsack problem:** Choosing items to maximize value within a weight limit.
- **Kruskal's algorithm:** Building a spanning tree by adding the cheapest edges that join separate pieces.

### L

- **Las Vegas algorithm:** Always right, with a running time that depends on chance.
- **Lazy deletion:** Marking entries as dead and discarding them when they surface.
- **LeetCode, NeetCode:** Sites for practicing interview-style problems.
- **LIFO (Last In, First Out):** Stack order.
- **Linear probing:** On a collision, trying the next slot, then the next.
- **Linked list:** Nodes that each point to the next one.
- **Load factor:** How full a hash table is: items divided by slots.
- **Lock-free:** Built so that no thread can block the others by holding a lock.
- **Longest common subsequence:** The longest sequence that appears in order, not necessarily contiguously, in two strings.
- **LRU (Least Recently Used):** A cache policy that evicts whatever has gone unused longest.
- **LSM tree (Log-Structured Merge tree):** Storage that writes sorted files and merges them in the background.

### M

- **Master theorem:** A shortcut for the cost of divide-and-conquer recurrences.
- **Max-flow min-cut:** The most that can flow equals the capacity of the tightest bottleneck.
- **Memoization:** Caching a function's results by its arguments.
- **Merge sort:** Splitting in half, sorting each half, and merging.
- **Monte Carlo algorithm:** Fixed running time, with a small chance of a wrong answer.
- **MST (Minimum Spanning Tree):** The cheapest set of edges that connects everything.

### N

- **NaN (Not a Number):** A floating-point value that isn't equal to anything, itself included, and breaks sorting.
- **NetworkX:** A Python library of graph algorithms.
- **Node:** One element of a linked structure. In graphs, another word for vertex.
- **NP:** Yes/no problems whose "yes" answers can be checked in polynomial time.
- **NP-complete:** NP-hard and also in NP.
- **NP-hard:** At least as hard as everything in NP; no fast method is known for all inputs.
- **NumPy:** Python's library for fast arrays of numbers.

### O

- **Open addressing:** Handling collisions by finding another slot in the same array.
- **Optimal substructure:** The best answer is built from best answers to smaller parts.
- **OR-Tools:** Google's open-source optimization library.
- **Oracle:** A trusted, usually slow, implementation used to check a fast one.
- **`OrderedDict`:** A Python dictionary with cheap reordering, handy for LRU caches.
- **Overlapping subproblems:** The same smaller questions coming up repeatedly.

### P

- **P:** Problems solvable in polynomial time.
- **Partition:** Rearranging items around a pivot.
- **Path halving:** Pointing nodes at their grandparents while climbing in union-find.
- **Pattern-defeating quicksort:** A hybrid quicksort that copes with common awkward patterns; used by Go.
- **Pivot:** The item that quicksort or quickselect splits around.
- **Powersort:** A near-optimal rule for the order in which to merge runs; used in CPython's sort.
- **Prefix sum:** The running total up to each position; differences give range sums.
- **Prim's algorithm:** Growing a spanning tree outward from one vertex.
- **Priority queue:** A collection from which the most urgent item comes out first.
- **Probe:** One slot examined during a hash table lookup.
- **Property-based testing:** Generating many inputs and checking general rules rather than single examples.
- **Pruning:** Abandoning a branch of a search as soon as it can't succeed.
- **Pseudo-polynomial:** Polynomial in a number's value but not in its number of digits.

### Q

- **Queue:** First in, first out.
- **Quickselect:** Finding the $k$-th smallest item by partitioning and keeping one side.
- **Quicksort:** Partitioning around a pivot and sorting each side.

### R

- **R-tree:** A tree of nested rectangles for spatial data.
- **Rabin–Karp:** Substring search that compares rolling hashes.
- **Radix sort:** Sorting numbers digit by digit with a stable pass for each.
- **Radix tree:** A trie with single-child chains merged into one edge.
- **Recurrence:** An equation giving the cost at size $n$ in terms of smaller sizes.
- **Red-black tree:** A balanced search tree with looser rules than AVL; common in standard libraries.
- **Redis:** An in-memory data store that uses hash tables, skip lists and HyperLogLog.
- **Relax:** To improve a tentative distance using one edge.
- **Ring buffer:** A fixed array used as a queue that wraps around.
- **ripgrep:** A fast command-line text search tool.
- **Rolling hash:** A hash that can slide along by one item in constant time.
- **Rotation:** A local rearrangement that changes a tree's heights but not its order.
- **Run:** A stretch of data that's already sorted.

### S

- **Segment tree:** A tree over ranges that supports updates and range questions in logarithmic time.
- **Sentinel:** A dummy element that removes edge cases.
- **SipHash:** The keyed hash Python uses for strings and bytes.
- **Skip list:** A sorted linked list with randomly chosen express lanes.
- **Sliding window:** A moving stretch of a sequence, updated at its edges.
- **`sortedcontainers`:** A Python package of sorted lists, dictionaries and sets.
- **Spatial hashing:** Bucketing points by grid cell.
- **SQLite:** A small embedded database that stores everything in one file.
- **Stable sort:** One that keeps equal items in their original order.
- **Stack:** Last in, first out.
- **Suffix array:** All the endings of a text, in sorted order.
- **Swiss table:** A hash table design that checks groups of slots at once with vector instructions.

### T

- **`timeit`:** Python's built-in micro-benchmark tool.
- **Timsort:** A stable merge sort that exploits existing runs; the basis of Python's sort.
- **Tombstone:** A marker left where a hash table entry was deleted.
- **Topological order:** An ordering in which everything comes after what it depends on.
- **Trie:** A tree in which each edge is a character and each path is a prefix.
- **TSP (Traveling Salesman Problem):** Finding the shortest round trip through every point.
- **Two pointers:** Moving two indexes through data so that each step rules something out.
- **2-opt:** Improving a route by reversing stretches of it.

### U

- **Union-find (disjoint-set):** A structure that tracks which items are in the same group.
- **`uv`:** A fast Python package and project manager.

### V

- **Vertex:** A point in a graph.

### W

- **Worst case:** The most a method can cost on any input of a given size.

## Appendix C: Where to Learn More

### Books

- **Aditya Bhargava, *Grokking Algorithms* (Manning, 2nd edition):** illustrated and very gentle. The best first book if this guide felt fast.
- **Steven Skiena, *The Algorithm Design Manual* (Springer, 3rd edition):** practical and opinionated. The second half is a catalog of problems you can look yours up in.
- **Tim Roughgarden, *Algorithms Illuminated* (Omnibus Edition):** clear explanations of why things work, at an undergraduate pace.
- **Cormen, Leiserson, Rivest and Stein, *Introduction to Algorithms* (MIT Press, 4th edition):** the standard reference, known as CLRS. Rigorous and huge. Look things up in it; few people read it straight through.
- **Robert Sedgewick and Kevin Wayne, *Algorithms* (Addison-Wesley, 4th edition):** strong on implementation, in Java.
- **Jon Bentley, *Programming Pearls* (Addison-Wesley, 2nd edition):** short essays on thinking clearly about small programs. Old and still delightful.
- **Donald Knuth, *The Art of Computer Programming* (Addison-Wesley):** the deep end. Volume 3 covers sorting and searching.

### Free Online

- **Jeff Erickson, *Algorithms* ([algorithms.wtf](http://algorithms.wtf)):** a complete, witty university textbook under CC BY 4.0. Superb on recursion and dynamic programming.
- **Pat Morin, *Open Data Structures* ([opendatastructures.org](https://opendatastructures.org/)):** careful, readable, and free to reuse.
- **Sergey Slotin, *Algorithms for Modern Hardware* ([en.algorithmica.org/hpc](https://en.algorithmica.org/hpc/)):** what caches and vector instructions do to everything you learned.
- **MIT OpenCourseWare 6.006 (Spring 2020):** full lectures, notes and problem sets for a first course.
- **VisuAlgo ([visualgo.net](https://visualgo.net/)):** animations of most structures in this guide. Watch the rotations.
- **CPython's own notes:** `Objects/listsort.txt` in the source tree explains Python's sort in friendly prose. The comments at the top of `Objects/dictobject.c` do the same for dictionaries.

### Practice

- **Exercism ([exercism.org](https://exercism.org/)):** free exercises with mentoring, in dozens of languages.
- **CSES Problem Set ([cses.fi/problemset](https://cses.fi/problemset/)):** a well-chosen ladder of classic problems.
- **LeetCode, NeetCode, Codeforces, Advent of Code:** see Section 39.

### Papers Worth Trying

- **"Connection Scan Algorithm"** (Dibbelt, Pajor, Strasser and Wagner; arXiv 1703.05997) for the full version of Section 34.
- **"Round-Based Public Transit Routing"** (Delling, Pajor and Werneck) for routing that also minimizes changes.
- **"Breaking the Sorting Barrier for Directed Single-Source Shortest Paths"** (Duan and others, 2025; arXiv 2504.17033). Hard going, but the introduction is readable and shows that the subject is still moving.

### Elsewhere in This Series

*The "Pro Enough" Guide to Discrete Math* (proofs, recurrences, graphs), *Python* (the language and its profiler), *C* and *Rust* (memory layout and ownership), *Creating & Managing Databases* (B-tree indexes at work), *Compiler Design* (parsing, graphs and register allocation), *Modern GPU Design* (when one processor isn't enough), and *Mathematical Proofs* (for invariants with the gloves off).

## Appendix D: Answers to the Try It Yourself Problems

**§1.** (a) $n(n-1)/2$; for $n = 4$ that's 6. (b) Only `dup_pairs`. (c) $(252, 105) \to (105, 42) \to (42, 21) \to (21, 0)$, so 21.

**§2.** The list column grows roughly in proportion to $n$; the set column stays flat. `0 in xs` is fast because 0 is the first item, so the scan stops at once. Best case and worst case are different questions.

**§3.** (a) $O(nm)$. (b) $O(\log n)$. (c) $O(n^2)$: copies of length $1 + 2 + \cdots + n$. (CPython can sometimes extend in place, but don't rely on it.) (d) $O(n \log n)$; use `min(xs)`, which is $O(n)$. (e) Five times the input is 25 times the work: about 50 s.

**§4.** (a) Ratios near 2: linear, or $n \log n$. (b) After the first call the list is already sorted, so you time the easy case. Use `sorted(xs)`, or sort a fresh copy each time; both now include the cost of making a copy. (c) Depends on your machine; on ours it was about a thousand.

**§5.** (a) *`m` is the largest of the items looked at so far.* (b) `[9, 5, 9]` stays `[9, 5, 9]`; `[5, 9, 1]` becomes `[5, 1, 9]`. (c) The greatest common divisor of the pair never changes. The second number gets strictly smaller and can't go below 0.

**§6.** (a) The output equals `sorted(output)`, has $k$ items (or all of them, if there are fewer), and equals the first $k$ of the sorted input. That last one is really an oracle; without it, say: *the output's items all come from the input, counting duplicates, and nothing left behind is smaller than the largest item returned.* (b) `[1, 0, 1]`. (c) `here`: 2, −1, 4, 3, 5, 0, 3. `best`: 2, 2, 4, 4, 5, 5, 5.

**§7.** (a) 15: growing at sizes 1, 2, 4 and 8. (b) At the boundary, alternating append and pop resizes every time. Shrink to half only when it's a quarter full. (c) `xs[i] = xs[-1]; xs.pop()`.

**§8.** (a) `prev = None`; while `head`: `head[1], prev, head = prev, head, head[1]`; return `prev`. (Python evaluates the right side first, but assigns left to right, so `head[1]` has to be set before `head` moves.) (b) `slow = fast = head`; while `fast and fast[1]`: move `slow` one step and `fast` two; return `True` if `slow is fast`. Otherwise return `False` at the end. (c) Once both are in the loop, the gap between them shrinks by exactly one per step, so it must reach zero.

**§9.** (a) When full, write at `head`, then advance `head` by one and leave `count` alone. (b) Each item is pushed twice and popped twice at most, whatever the order of operations. (c) `deque([3, 4, 5], maxlen=3)`.

**§10.** (a) 3 → slot 3, 11 → 4, 19 → 5, and 4 → 6 (4 and 5 are taken). (b) Both 19 and 4: each search starts at or passes through slot 4, finds it empty, and gives up. (c) `def __contains__(self, key): return self._find(key)[1]`.

**§11.** (a) The word's letters in sorted order: `"".join(sorted(word))`. (b) Otherwise equal objects would usually have different hashes, and lookups would silently fail. An error now beats a mystery later. (c) For each `x`, check whether `target - x` is in the set of numbers seen so far, *then* add `x`.

**§12.** (a) The first is valid. The second isn't: 4 has a child 3. (b) `[2, 3, 5, 7, 4, 9]`. (c) Push until the heap holds `k`; after that, call `heapq.heappushpop(h, x)` for each item. (d) A max-heap of the smaller half and a min-heap of the larger half, with sizes within one of each other. The median is at one or both tops.

**§13.** (a) Inserting 4 unbalances the root, 5. It's a zigzag (left, then right), so it takes two rotations. The result has 3 on top, with 2 (over 1) on the left, and 5 (over 4 and 8) on the right. (b) Walk down with `best = None`: if `t.key <= x`, set `best = t.key` and go right; otherwise go left. (c) It's the next key in order, so replacing with it keeps everything sorted. The largest key on the left works equally well.

**§14.** (a) $100^5 = 10^{10}$, so 5 levels; a binary tree needs 34. (b) The five keys are 10, 20, 25, 30, 40; the middle one, 25, moves up. (c) `d.peekitem(d.bisect_left(8 * 60 + 15))` gives `(500, 'B')`, since 08:15 is 495. Check that the index is in range first.

**§15.** (a) 8: the root, t, to, te, tea, ten, i, in. (b) Walk down letter by letter and remember the last position where `node.word` was true. (c) A hash of the whole text tells you nothing about its prefixes. You can look up each prefix separately, longest first.

**§16.** (a) Two groups: {0, 1, 2, 3} and {4, 5}. Repeating any of the four changes nothing. (b) Number the cells, union each `#` with its `#` neighbors to the right and below, and count the distinct `find` results among `#` cells. (c) Stop as soon as `groups` reaches 1.

**§17.** (a) `first_true(0, len(xs), lambda i: xs[i] > v) - 1`. (b) `first_true(0, n + 1, lambda i: (i + 1) ** 2 > n)` gives 1,414. (c) It can loop forever. With `low = 0, high = 2` and a test that's true only from index 2, `mid` is 1, then `low = 1`, and `mid` is 1 again, forever.

**§18.** (a) 10. In general it's the number of **inversions**: pairs that are out of order. (b) Stability. On ties, items from the right half would jump ahead. (c) Every split is lopsided, so it's quadratic: about 50 million comparisons, and recursion about 10,000 deep, which crashes Python. (d) `[4],[1] → [1,4]`; `[3],[2] → [2,3]`; then `[1,2,3,4]`.

**§19.** (a) `sorted(xs, key=lambda s: (s[0], int(s[1:])))` gives a2, a10, b9, b10. (b) `key=lambda w: (-len(w), w)`. (c) 21.8, so at least 22. (d) After the ones pass: 21, 11, 12. The tens pass must keep 11 before 12. If it doesn't, you can get 12, 11, 21.

**§20.** (a) `[3,4]`, `[3,4,-7,1,6]`, `[-7,1,6,7]`, `[1,6]`, `[7]`. (b) Extend right, adding to the total. While the total is at least `t`, record the length, then drop the leftmost item. (c) Differences `[1, 1, 0, -1, 1, -1, 0]` (index 7 falls off the end), so the running totals are 1, 2, 2, 1, 2, 1, 1.

**§21.** (a) $2^n$. (b) Keep a stack of `(node, depth)` pairs and track the largest depth seen. (c) Faster: $3T(n/2) + n$ is $O(n^{\log_2 3})$, about $n^{1.585}$.

**§22.** (a) (1, 5), (4, 7), (6, 10): shortest first takes (4, 7) and blocks both others. (b) (0, 100), (1, 2), (3, 4). (c) 10: greedy pays 8 + 1 + 1, but 5 + 5 is better.

**§23.** (a) `ways(n)` = the number of ways to climb exactly `n` stairs = `ways(n-1) + ways(n-2)`. For 10 stairs it's 89. (b) 4 ways: 1×6, 3+1+1+1, 3+3, 4+1+1. With coins outside, each coin type is considered once, in a fixed order, so 3+1 and 1+3 aren't counted separately. (c) 0, 1, 2, 1, 1, 2, 2, 2, 2.

**§24.** (a) 1 and 2. (b) `L(i, j)` = the longest common subsequence of the first `i` and first `j` letters. If the last letters match, it's `L(i-1, j-1) + 1`; otherwise it's `max(L(i-1, j), L(i, j-1))`. (c) Loop upward. The best is 100: two of the (4, 50) item.

**§25.** (a) `[0, 1, 0, 1, 2, 2, 3]`. (b) The last entry is 6 and the length is 9, so the unit is 3 letters: "abc." (It works because 9 is divisible by 3.) (c) Check that the lengths match and that `"cdeab" in "abcde" * 2`. Yes.

**§26.** (a) core, db, ui, app; db and ui can swap. (b) It finalizes dot 1 at 4 before looking at dot 2. The truth is $5 - 3 = 2$. (c) Dots are open cells; lines join neighboring open cells. Use a queue of `(cell, steps)` and mark cells when you add them.

**§27.** (a) From (0, 0) to (1, 1), `blocks` says 2, but one diagonal step does it. Use the larger of the two differences. (b) $(4, 0, 1)$: 0 and 1 were already joined through 2. $(7, 2, 3)$: already joined through 1 and 4. (c) Source → each person → each task they can do → sink, with every capacity 1. A flow of 3 is a full assignment.

**§28.** (a) A constant time keeps arrivals in the same order as departures, so the first bus you can catch is the best. If a later bus could be quicker, it might overtake. (b) About $400{,}000 / 4{,}000 = 100$. (c) Make a separate node for each (stop, line) pair, plus one for the stop itself. Getting off is free and boarding costs two minutes (or the reverse).

**§29.** (a) About $O(V^2 + L \cdot D)$. (b) `min(open_stops, …)` and the `for dep in leg.deps` loop. (c) From A to B, bus 1 leaves at 8:00 and takes 60 minutes; bus 2 leaves at 8:10 and takes 20. If both are stored on one leg, "first departure" arrives at 9:00 instead of 8:30.

**§30.** (a) Run it backward from the target: start at 9:00, follow legs in reverse, and take the *latest* departure that arrives in time. (b) Doubled: still right, but slower, since the guess is weaker (471 stops settled in the median rather than about 328). Halved: faster (142), but no longer guaranteed. On our 200 test trips, 6 came back later than the best. (c) The first value decides the order; the second is the real arrival time, needed to detect stale entries and to continue the search.

**§31.** (a) Once instead of 100,000 times per keystroke. (b) Add: if `i > 1 and j > 1 and a[i-1] == b[j-2] and a[i-2] == b[j-1]`, also consider `d[i-2][j-2] + 1`. Then "quiet" is 1 away and "quick" is still 2. (c) Put the rider just inside the right edge of a square, one stop in the far left corner of the same square, and another just across the right edge.

**§32.** (a) A miss, B miss, A hit, C miss (evicts B), B miss (evicts A). The cache ends with B and C. (b) Cycling through 101 different keys in order: each is evicted just before it's needed again. (c) $1/0.6 \approx 1.67$ times; $1/0.05 = 20$ times.

**§33.** (a) Python would compare the two functions and raise `TypeError`. (b) The dead entries stay until their time comes, holding memory. Rebuild the heap from the live ones when more than half are dead. (c) Take `leg.deps[i:i + n]` from each leg, combine, sort and slice. It's simpler, and just as good when few lines serve the stop.

**§34.** (a) About $400{,}000 / 19 \times 0.75 \approx 16{,}000$. (b) Each insertion or removal shifts a 400,000-entry array, about 60 times over. The legs version shifts lists of about 100. (c) The scan. With no single target A\* has nothing to aim for, while the scan was reading everything anyway.

**§35.** (a) "No" is never wrong. "Yes" can be. (b) About 14.4 bits. (c) Some innocent people would be blocked, and since you can't look inside, nobody could say why. Use the filter only as a first check, and confirm every "yes" against the real list.

**§36.** (a) 25 runs; about 160 MB each. (b) The cache: two threads could relink the list at once and corrupt it. Put one lock around `get`, or give each thread its own planner. (c) Each pass reads and writes all 100 GB. One pass beats five.

**§37.** (a) Coins with small amounts: fast (DP). Map coloring: NP-hard. Longest route without repeats: NP-hard. Matching: fast. (b) $19! / 10^9$ seconds is about 3.9 years. (c) Something like: "I can have a very good route today, and probably prove how close to optimal it is. A guaranteed optimum for 60 stops may well be possible with a solver, but I can't promise when it finishes."

**§38.** (a) A dictionary plus a sorted list (or `SortedDict`). A min-heap of 100 also works if scores only go up and you handle repeats. (b) Two stacks. (c) A Bloom filter. (d) A min-heap of free spots. (e) A list of items plus a dictionary from item to its index. To remove, move the last item into the hole, update its index, then pop. For a random member, use `random.choice` on the list.

**§39.** Brute force looks ahead from each day: $O(n^2)$. The days still waiting always have non-increasing temperatures, so keep them on a stack. For each new day, pop every colder day and record the difference in days, then push today. Each day is pushed and popped at most once, so it's $O(n)$. For `[70, 71, 69, 72]` the answer is `[1, 2, 1, 0]`.

**§40.** Bug: `out=[]` is created once and shared between calls, so results from the last call leak into the next. Slow: `x in b` and `x not in out` are both hidden loops. Fix: `out, seen, want = [], set(), set(b)`, then for each `x` in `a`, append it if it's in `want` and not in `seen`, and add it to `seen`.
