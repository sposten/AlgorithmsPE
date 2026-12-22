"""Section 33: When the Bus Is Late (listings from the guide)."""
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
