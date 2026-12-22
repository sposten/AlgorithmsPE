"""Section 3: Big-O: How Cost Grows (listings from the guide)."""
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
