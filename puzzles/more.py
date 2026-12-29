"""Eight more puzzle types for notebook 6, chosen to train skills the error analysis showed as weak:
working on single letters, following steps in order, and keeping a small state."""
from .common import join, names, ordinal, pack

WORDS = ("MANGO TIGER CASTLE PENCIL DOCTOR FLOWER JUNGLE MONKEY POTATO RABBIT SCHOOL TEMPLE VIOLIN WINDOW YELLOW ZEBRA ANCHOR BASKET CAMERA "
         "DESERT ENGINE FOREST GUITAR HAMMER ISLAND JACKET KETTLE LADDER MAGNET NEEDLE OFFICE PARROT QUARTZ RIBBON SADDLE TICKET TURTLE VALLEY WALNUT").split()
V = lambda c: ord(c) - 64
spell = lambda w: ", ".join(f"{i} {c}" for i, c in enumerate(w, 1))


def letter_pick(rng, level):
    """Find letters by position and move along the alphabet."""
    w = rng.choice(WORDS)
    n, k, e, s = len(w), 0, rng.choice(["left", "right"]), rng.randint(1, 2 + level)
    k = rng.randint(1, n)
    i = k if e == "left" else n + 1 - k
    c = w[i - 1]
    up = V(c) + s <= 26 and (rng.random() < .5 or V(c) - s < 1)
    v = V(c) + s if up else V(c) - s
    r = chr(64 + v)
    lines = [f"Letters of {w}: {spell(w)}."] + ([f"{ordinal(k)} from the right: {n} + 1 - {k} = {i}."] if e == "right" else []) + [
        f"Letter {i} is {c}, which is number {V(c)} in the alphabet.", f"{V(c)} {'+' if up else '-'} {s} = {v}, and letter {v} is {r}."]
    return pack(rng, f"Take the {ordinal(k)} letter from the {e} of the word {w}. Which letter comes {s} place{'s' if s > 1 else ''} {'after' if up else 'before'} it in the English alphabet?", r, "sequence", lines, "Answer with just the letter.")


def letter_sort(rng, level):
    """Put the letters of a word in alphabetical order."""
    w = rng.choice([x for x in WORDS if len(x) >= 5])
    s = "".join(sorted(w))
    lines = [f"{w} with letter numbers: " + ", ".join(f"{c}{V(c)}" for c in w) + ".", "In rising order: " + ", ".join(f"{c}{V(c)}" for c in s) + "."]
    if rng.random() < .5:
        same = sum(a == b for a, b in zip(w, s))
        lines.append("Place by place: " + ", ".join(f"{a}-{b}{' same' if a == b else ''}" for a, b in zip(w, s)) + f". Unchanged: {same}.")
        return pack(rng, f"The letters of the word {w} are arranged in alphabetical order. How many letters stay in the same position?", same, "integer", lines)
    k = rng.randint(1, len(w))
    lines.append(f"Places: {spell(s)}. Place {k} is {s[k - 1]}.")
    return pack(rng, f"The letters of the word {w} are arranged in alphabetical order. Which letter is then {ordinal(k)} from the left?", s[k - 1], "sequence", lines, "Answer with just the letter.")


def letter_steps(rng, level):
    """Change single letters of a word by rules."""
    w = rng.choice(WORDS)
    vow = "AEIOU"
    a, b = rng.randint(1, 3), rng.randint(1, 3)
    out, ps = "", []
    for c in w:
        d = a if c in vow else -b
        v = (V(c) + d - 1) % 26 + 1
        wrap = "" if 1 <= V(c) + d <= 26 else f" {'-' if V(c) + d > 26 else '+'} 26 = {v}"
        ps.append(f"{c} ({'vowel' if c in vow else 'consonant'}): {V(c)} {'+' if d > 0 else '-'} {abs(d)} = {V(c) + d}{wrap} -> {chr(64 + v)}")
        out += chr(64 + v)
    return pack(rng, f"In the word {w}, every vowel is replaced by the letter {a} place{'s' if a > 1 else ''} after it and every consonant by the letter {b} place{'s' if b > 1 else ''} before it in the alphabet (after Z comes A, before A comes Z). What is the result?",
                out, "sequence", ps + [f"Together: {out}."])


def robot_grid(rng, level):
    x, y = rng.randint(0, 5), rng.randint(0, 5)
    q, lines = [], [f"Start at ({x}, {y})."]
    s0 = (x, y)
    for _ in range(3 + level):
        k = rng.randint(1, 6)
        d = rng.choice(["right", "left", "up", "down"])
        ox, oy = x, y
        x += k * (d == "right") - k * (d == "left")
        y += k * (d == "up") - k * (d == "down")
        q.append(f"{k} {d}")
        lines.append(f"{k} {d}: " + (f"x = {ox} {'+' if d == 'right' else '-'} {k} = {x}" if d in ("right", "left") else f"y = {oy} {'+' if d == 'up' else '-'} {k} = {y}") + f", now ({x}, {y}).")
    ax = rng.choice("xy")
    return pack(rng, f"A robot stands on a grid at the point ({s0[0]}, {s0[1]}). It moves {join(q, 'and then')}. Right adds to the first number x, and up adds to the second number y. What is its {ax} value at the end?", x if ax == "x" else y, "integer", lines + [f"{ax} = {x if ax == 'x' else y}."])


def fence_posts(rng, level):
    gap, parts = rng.randint(2, 9), rng.randint(3, 8 + 4 * level)
    L = gap * parts
    if rng.random() < .5:
        return pack(rng, f"Trees are planted along one side of a straight road {L} m long, {gap} m apart, with a tree at both ends. How many trees are there?", parts + 1, "integer", [f"Gaps: {L} / {gap} = {parts}.", f"There is one tree more than gaps: {parts} + 1 = {parts + 1}."])
    return pack(rng, f"Lamps stand around a circular park with a boundary of {L} m, {gap} m apart. How many lamps are there?", parts, "integer", [f"Gaps: {L} / {gap} = {parts}.", f"On a closed loop there are as many lamps as gaps: {parts}."])


def if_then(rng, level):
    """Chains of 'if ... then ...', forwards and backwards."""
    who = names(rng, 3 + level)
    neg = rng.random() < .5
    link = list(zip(who, who[1:]))
    rules = [f"If {a} comes, then {b} comes." for a, b in link]
    rng.shuffle(rules)
    i = rng.randrange(len(who))
    a, t = who[i], rng.choice([w for w in who if w != who[i]])
    j = who.index(t)
    if neg:
        known = f"{a} does not come."
        sure, lines = j < i, [f"Used backwards: {y} does not come, so {x} does not come." for x, y in reversed(link[:i])]
    else:
        known = f"{a} comes."
        sure, lines = j > i, [f"{x} comes, so {y} comes." for x, y in link[i:]]
    order = f"Chain: {' -> '.join(who)}. {known}"
    ans = ("no" if neg else "yes") if sure else "unknown"
    end = f"So {t} {'does not come' if neg else 'comes'}." if sure else f"{t} is {'after' if neg else 'before'} {a} in the chain, and nothing follows about {t}."
    return pack(rng, f"{' '.join(rules)} {known} Does {t} come?", ans, "word", [order] + lines + [end], "Answer with just one word: yes, no or unknown.")


def magic_square(rng, level):
    m = [[2, 7, 6], [9, 5, 1], [4, 3, 8]]
    if rng.random() < .5:
        m = [list(r) for r in zip(*m)]
    if rng.random() < .5:
        m = m[::-1]
    a, b = rng.randint(1, 1 + level), rng.randint(0, 5 * level)
    m = [[a * v + b for v in r] for r in m]
    S, r, c = sum(m[0]), rng.randrange(3), rng.randrange(3)
    full = rng.choice([i for i in range(3) if i != r])
    o = [m[r][j] for j in range(3) if j != c]
    rows = "; ".join(" ".join("?" if (i, j) == (r, c) else str(m[i][j]) for j in range(3)) for i in range(3))
    f = m[full]
    return pack(rng, f"In a magic square every row, every column and both diagonals have the same sum. The rows are: {rows}. Which number belongs in place of the question mark?", m[r][c], "integer",
                [f"Row {full + 1} is complete: {f[0]} + {f[1]} + {f[2]} = {S}.", f"Row {r + 1}: {o[0]} + {o[1]} = {sum(o)}, and {S} - {sum(o)} = {m[r][c]}."])


def pages(rng, level):
    """How many digits are needed to number pages."""
    n = rng.randint(12, 99) if level < 3 else rng.randint(100, 400)
    parts = [(9, 1, "1 to 9")] + ([(n - 9, 2, f"10 to {n}")] if n < 100 else [(90, 2, "10 to 99"), (n - 99, 3, f"100 to {n}")])
    tot = sum(a * b for a, b, _ in parts)
    return pack(rng, f"The pages of a book are numbered from 1 to {n}. How many digits are printed in all for the page numbers?", tot, "integer",
                [f"Pages {t}: {a} pages x {b} digit{'s' if b > 1 else ''} = {a * b}." for a, b, t in parts] + [" + ".join(str(a * b) for a, b, _ in parts) + f" = {tot}."])


MORE = {f.__name__: f for f in (letter_pick, letter_sort, letter_steps, robot_grid, fence_posts, if_then, magic_square, pages)}
