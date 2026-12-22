"""Section 25: Finding Text in Text (listings from the guide)."""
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
