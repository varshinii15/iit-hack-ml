"""Six puzzle types that are ONLY used for testing. No model is ever trained on them, so they give an honest 'unseen' score."""
from .common import join, names, ordinal, pack


def _out(rng, q, a, t):
    return pack(rng, q, a, t, "Test only.")


def height_order(rng, level):
    n = level + 2
    who = names(rng, n)  # tallest first
    clues = [f"{who[i]} is taller than {who[i + 1]}." if rng.random() < .5 else f"{who[i + 1]} is shorter than {who[i]}." for i in range(n - 1)]
    rng.shuffle(clues)
    k = rng.randint(2, n - 1)
    side = rng.choice(["tallest", "shortest"])
    shown = rng.sample(who, n)
    return _out(rng, f"{join(shown)} compare their heights, and no two are equally tall. {' '.join(clues)} Who is the {ordinal(k)} {side}?",
                who[k - 1] if side == "tallest" else who[-k], "name")


def pour(rng, level):
    cap = rng.sample([3, 4, 5, 7, 8, 9, 11], 2)
    now, text = [0, 0], []
    for _ in range(level + 2):
        ops = [("fill", i) for i in (0, 1) if now[i] < cap[i]] + [("empty", i) for i in (0, 1) if now[i]] + 3 * [("pour", i) for i in (0, 1) if now[i] and now[1 - i] < cap[1 - i]]
        op, i = rng.choice(ops)
        if op == "fill":
            now[i] = cap[i]
            text.append(f"fill jug {'AB'[i]} to the top")
        elif op == "empty":
            now[i] = 0
            text.append(f"empty jug {'AB'[i]}")
        else:
            m = min(now[i], cap[1 - i] - now[1 - i])
            now[i] -= m
            now[1 - i] += m
            text.append(f"pour from jug {'AB'[i]} into jug {'BA'[i]} until jug {'AB'[i]} is empty or jug {'BA'[i]} is full")
    j = rng.randint(0, 1)
    return _out(rng, f"Jug A holds {cap[0]} litres and jug B holds {cap[1]} litres. Both are empty at first. These steps are done in order: {'; '.join(text)}. "
                f"How many litres are in jug {'AB'[j]} at the end?", now[j], "integer")


def plate_stack(rng, level):
    cols = rng.sample("red blue green white black yellow pink brown orange grey".split(), level + 4)
    st, text = [], []
    for c in cols:
        st.append(c)
        text.append(f"a {c} plate is put on top")
        while len(st) > 1 and rng.random() < .35:
            k = rng.randint(1, min(2, len(st) - 1))
            del st[-k:]
            text.append(f"the top {'plate is' if k == 1 else '2 plates are'} taken away")
    if rng.random() < .5:
        return _out(rng, f"Plates are stacked on an empty table. In order: {'; '.join(text)}. What is the colour of the plate on top at the end?", st[-1], "word")
    return _out(rng, f"Plates are stacked on an empty table. In order: {'; '.join(text)}. How many plates are in the stack at the end?", len(st), "integer")


def grid_paths(rng, level):
    r, c = rng.randint(2, level + 1), rng.randint(2, level + 2)
    bad = rng.choice([(i, j) for i in range(r + 1) for j in range(c + 1) if (i, j) not in ((0, 0), (r, c))]) if level > 2 else None
    w = {}
    for i in range(r + 1):
        for j in range(c + 1):
            w[i, j] = 0 if (i, j) == bad else 1 if i == j == 0 else w.get((i - 1, j), 0) + w.get((i, j - 1), 0)
    block = f" The crossing that is {bad[1]} blocks east and {bad[0]} blocks north of the start is closed and cannot be used." if bad else ""
    return _out(rng, f"Streets form a square grid. {rng.choice(names(rng, 1))} wants to reach a crossing {c} blocks east and {r} blocks north of the start and walks only east or north.{block} How many different routes are there?", w[r, c], "integer")


def word_edit(rng, level):
    w = rng.choice("GARDEN PLANET MARKET CANDLE SILVER BRIDGE ORANGE WINTER POCKET THUNDER KITCHEN HARVEST BLANKET JOURNEY".split())
    s, text = w, []
    ops = rng.sample(["reverse", "vowels", "first", "swap", "double"], min(level, 4))
    for o in ops:
        if o == "reverse":
            s = s[::-1]
            text.append("write the letters in reverse order")
        elif o == "vowels":
            s = "".join(x for x in s if x not in "AEIOU")
            text.append("remove every vowel (A, E, I, O, U)")
        elif o == "first":
            s = s[1:] + s[0]
            text.append("move the first letter to the end")
        elif o == "swap":
            s = s[-1] + s[1:-1] + s[0]
            text.append("swap the first and the last letter")
        else:
            s = s + s[-1]
            text.append("write the last letter once more at the end")
    return _out(rng, f"Start with the word {w}. Do these steps in order, each on the result of the step before: {'; '.join(text)}. What is the result?", s, "sequence")


def missing_digit(rng, level):
    d = 9 if rng.random() < .5 else 11
    while True:
        n = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(level + 1)]
        i = rng.randrange(1, len(n))
        ok = [x for x in range(10) if int("".join(map(str, n[:i] + [x] + n[i + 1:]))) % d == 0]
        if len(ok) == 1:
            break
    s = "".join(map(str, n[:i])) + "*" + "".join(map(str, n[i + 1:]))
    return _out(rng, f"In the number {s} one digit is replaced by *. The number is divisible by {d}. Which digit does * stand for?", ok[0], "integer")


FRESH = {"height_order": height_order, "pour": pour, "plate_stack": plate_stack, "grid_paths": grid_paths, "word_edit": word_edit, "missing_digit": missing_digit}
