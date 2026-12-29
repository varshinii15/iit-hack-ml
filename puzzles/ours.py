"""Extra puzzle types for this team. To add another, write a function like these and list it in OURS.

answer types: name integer decimal day direction word sequence time. Afterwards run: python tests/test_puzzles.py"""
import math

from .common import hhmm, join, pack


def well_climb(rng, level):
    """A climber gains height by day and slips back at night, but not after reaching the top."""
    up = rng.randint(3, 6 + level)
    slip = rng.randint(1, up - 1)
    depth = rng.randint(up + 1, up + 8 * level + 4)
    gain = up - slip
    before = -(-(depth - up) // gain)  # full day-and-night rounds needed first
    days = before + 1
    who = rng.choice(["snail", "frog", "monkey", "lizard"])
    steps = [f"Each full day and night gains {up} - {slip} = {gain} m.",
             f"On the last day it climbs {up} m and is out, so it must first reach at least {depth} - {up} = {depth - up} m.",
             f"Full rounds needed: {depth - up} / {gain}, rounded up = {before}.",
             f"After {before} round{'s' if before != 1 else ''} it is at {before * gain} m; the next day it reaches {before * gain} + {up} = {before * gain + up} m, which is enough.",
             f"Days = {before} + 1 = {days}."]
    q = f"A {who} is at the bottom of a well {depth} m deep. Every day it climbs {up} m and every night it slips back {slip} m. On which day does it reach the top? Give the number of the day."
    return pack(rng, q, days, "integer", steps)


def bells_together(rng, level):
    """Things that repeat at different intervals and happen together again after the LCM."""
    k = 2 if level < 3 else 3
    while True:
        iv = rng.sample([4, 5, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 25, 30, 36, 40, 45], k)
        l = math.lcm(*iv)
        if max(iv) < l <= 720:
            break
    start = rng.randrange(6 * 60, 12 * 60, 5)
    thing = rng.choice(["bells ring", "lamps flash", "buses leave the stand"])
    steps, cur = [], iv[0]
    for x in iv[1:]:
        steps.append(f"LCM of {cur} and {x} = {math.lcm(cur, x)}.")
        cur = math.lcm(cur, x)
    q = f"{len(iv)} {thing} at intervals of {join(iv)} minutes. They all do so together at {hhmm(start)}. "
    if rng.random() < .5:
        steps.append(f"{hhmm(start)} + {l // 60} h {l % 60} min = {hhmm(start + l)}.")
        return pack(rng, q + "At what time will they next do so together?", hhmm(start + l), "time", steps)
    m = rng.randint(2, 4) * l + rng.randint(0, l - 1)
    steps.append(f"In {m} minutes this happens {m} / {l}, rounded down = {m // l} more times.")
    steps.append(f"With the first time: {m // l} + 1 = {m // l + 1}.")
    return pack(rng, q + f"Counting that first time, how many times do they do so together from then until {m} minutes later?", m // l + 1, "integer", steps)


OURS = {"well_climb": well_climb, "bells_together": bells_together}
