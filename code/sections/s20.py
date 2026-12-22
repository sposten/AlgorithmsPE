"""Section 20: Two Pointers, Sliding Windows and Prefix Sums (listings from the guide)."""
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

from itertools import accumulate

riders = [12, 30, 25, 8, 14, 40, 33]
p = [0, *accumulate(riders)]
print(p)
print("days 2-4:", p[5] - p[2], " whole week:", p[7] - p[0])

from collections import Counter

def stretches_summing_to(xs, k):
    seen, total, found = Counter([0]), 0, 0
    for x in xs:
        total += x
        found += seen[total - k]
        seen[total] += 1
    return found

print(stretches_summing_to([3, 4, -7, 1, 6, 7], 7))
