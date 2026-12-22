"""Section 31: Search as You Type (listings from the guide)."""
from hopline.city import make_places
from hopline.search import Speller, edits

speller = Speller(make_places())
print(speller.fix("quiett oter libary"))
print(speller.fix("quite oter"), edits("quite", "quiet", 3), edits("quite", "quick", 3))
