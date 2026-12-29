"""Placement puzzles built on the possibility table. seating/scheduling are harder versions of provided families;
floors, race, boxes and matching are new types."""
from .common import names, join, pack, ordinal
from .table import Clue, Table, build

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _retry(fn, rng, level):
    while True:
        r = fn(rng, level)
        if r:
            return r


def _numbered(clues):
    return "\n".join(f"{k}. {c.text}" for k, c in enumerate(clues, 1))


def _line_pool(rng, who, at, n, w):
    """Generic clues for a line of n places. w holds the wording for this story."""
    P = []
    for a in who:
        pa = at[a]
        if rng.random() < .12:
            P.append(Clue(w["at"](a, pa), [a], lambda p, x=pa: p == x))
        no = rng.choice([p for p in range(1, n + 1) if p != pa])
        P.append(Clue(w["not"](a, no), [a], lambda p, x=no: p != x))
        if pa in (1, n):
            P.append(Clue(w["end"](a), [a], lambda p: p in (1, n)))
        else:
            P.append(Clue(w["noend"](a), [a], lambda p: 1 < p < n))
        for b in who:
            if a == b:
                continue
            d = at[b] - pa
            if d == 1:
                P.append(Clue(w["next"](a, b), [a, b], lambda p, q: q - p == 1, off=1))
            elif d > 0:
                P.append(Clue(w["before"](a, b), [a, b], lambda p, q: p < q))
                P.append(Clue(w["gap"](a, b, d - 1), [a, b], lambda p, q, d=d: abs(p - q) == d, gap=d))
                if rng.random() < .5:
                    P.append(Clue(w["dist"](a, b, d), [a, b], lambda p, q, d=d: q - p == d, off=d))
                P.append(Clue(w["notadj"](a, b), [a, b], lambda p, q: abs(p - q) != 1))
    return P


def _ppl(k):
    return "nobody" if k == 0 else "exactly one person" if k == 1 else f"exactly {k} people"


def _line_story(rng, level, n, intro, w, label, ask_at, ask_who, wrapup):
    who = names(rng, n)
    order = who[:]
    rng.shuffle(order)
    at = {a: i + 1 for i, a in enumerate(order)}
    got = build(rng, [who], range(1, n + 1), label, _line_pool(rng, who, at, n, w), max_trials=min(3, level), num=lambda p: p)
    if not got:
        return None
    clues, t = got
    lines = t.equations() + list(t.lines) + [wrapup(order)]
    mode = rng.randrange(3)
    p = rng.randint(1, n)
    if mode == 0:
        q, ans, ty = ask_who(p), order[p - 1], "name"
        lines.append(f"{order[p - 1]} is {label(p)}.")
    elif mode == 1:
        a, b = rng.sample(who, 2)
        k = abs(at[a] - at[b]) - 1
        q, ans, ty = f"How many {w['units']} are strictly between {a} and {b}?", k, "integer"
        lines.append(f"{a} is {label(at[a])} and {b} is {label(at[b])}, so {abs(at[a]-at[b])} - 1 = {k} lie between them.")
    else:
        a = rng.choice(who)
        q, ans, ty = ask_at(a), at[a], "integer"
        lines.append(f"{a} is {label(at[a])}.")
    return pack(rng, f"{intro(who)}\n{_numbered(clues)}\n{q}", ans, ty, lines)


def seating_row(rng, level):
    n = min(9, 4 + level)
    face = rng.choice(["north", "south"])
    w = dict(units="people",
             at=lambda a, p: f"{a} sits {ordinal(p)} from the left end.",
             **{"not": lambda a, p: f"{a} is not {ordinal(p)} from the left end."},
             end=lambda a: f"{a} occupies one of the two end seats.", noend=lambda a: f"{a} does not sit at either end.",
             next=lambda a, b: rng.choice([f"{a} is seated immediately to the left of {b}.", f"{b} sits just to the right of {a}."]),
             before=lambda a, b: f"{a} sits somewhere to the left of {b}.",
             gap=lambda a, b, k: f"There {'is' if k == 1 else 'are'} {_ppl(k)} between {a} and {b}.",
             dist=lambda a, b, d: f"{b} sits {ordinal(d)} to the right of {a}.",
             notadj=lambda a, b: f"{a} and {b} are not next to each other.")
    lab = lambda p: f"in seat {p}"
    return _retry(lambda r, l: _line_story(
        r, l, n, lambda who: f"{n} people, {join(who)}, sit in a single row of {n} seats, all facing {face}. Left and right are from the point of view of the people seated. 'k-th to the right of X' means k seats away on X's right.",
        w, lab, lambda a: f"In which position from the left end does {a} sit?",
        lambda p: f"Who sits {ordinal(p)} from the left end?", lambda o: "Left to right: " + ", ".join(o) + "."), rng, level)


def seating_circle(rng, level):
    n = min(8, 4 + level)
    out = rng.random() < .3

    def go(rng, level):
        who = names(rng, n)
        order = who[:]
        rng.shuffle(order)  # seat numbers go clockwise
        k0 = order.index(who[0])
        order = order[k0:] + order[:k0]
        at = {a: i for i, a in enumerate(order)}
        # facing the centre: your left-hand neighbour is the next seat clockwise; facing outwards it is the reverse
        sgn = -1 if out else 1
        turn = lambda d: (sgn * d) % n if (sgn * d) % n <= n // 2 else (sgn * d) % n - n  # clockwise seats
        pool = []
        for a in who:
            for b in who:
                if a == b:
                    continue
                d = (sgn * (at[b] - at[a])) % n  # b is d-th to the left of a
                if d <= n // 2:
                    tx = f"{b} sits immediately to the left of {a}." if d == 1 else f"{b} sits {ordinal(d)} to the left of {a}."
                    pool.append(Clue(tx, [a, b], lambda p, q, d=d: (sgn * (q - p)) % n == d, off=turn(d)))
                elif n - d <= n // 2:
                    e = n - d
                    tx = f"{b} sits immediately to the right of {a}." if e == 1 else f"{b} sits {ordinal(e)} to the right of {a}."
                    pool.append(Clue(tx, [a, b], lambda p, q, d=d: (sgn * (q - p)) % n == d, off=turn(d)))
                if a < b and min(d, n - d) != 1:
                    pool.append(Clue(f"{a} and {b} are not neighbours.", [a, b], lambda p, q: (p - q) % n not in (1, n - 1)))
                    if n % 2 == 0 and d == n // 2:
                        pool.append(Clue(f"{a} sits directly opposite {b}.", [a, b], lambda p, q: (p - q) % n == n // 2))
                if a < b and min(d, n - d) == 1:
                    pool.append(Clue(f"{a} and {b} are immediate neighbours.", [a, b], lambda p, q: (p - q) % n in (1, n - 1)))
        lab = lambda p: f"in seat {p + 1}"
        rng.shuffle(pool)
        # the reference seat is a labelling choice, not a clue, so it is applied to every trial table
        mk = lambda cs: _anchored(Table([who], range(n), lab, cs, num=lambda p: p + 1, mod=n), who[0])
        clues = []
        for c in pool:
            clues.append(c)
            if len(clues) >= n - 2 and mk(clues).solve(min(3, level)):
                break
        else:
            return None
        for c in clues[:]:
            rest = [x for x in clues if x is not c]
            if mk(rest).solve(min(3, level)):
                clues = rest
        t = mk(clues)
        if not t.solve(min(3, level)) or len("\n".join(t.lines)) > 1900:
            return None
        a = rng.choice(who)
        d = rng.randint(1, n // 2)
        side = rng.choice(["left", "right"])
        step = d if side == "left" else -d
        tgt = (at[a] + sgn * step) % n
        cw = "counter-clockwise" if out else "clockwise"
        lines = [f"Number the seats 1 to {n} clockwise and put {who[0]} in seat 1. Everyone faces {'outwards' if out else 'the centre'}, so moving to a person's left means moving {cw}."]
        lines += t.equations() + t.lines + ["Seats 1 to %d: %s." % (n, ", ".join(order))]
        d_txt = "immediately" if d == 1 else ordinal(d)
        lines.append(f"{a} is in seat {at[a]+1}; moving {d} to the {side} gives seat {tgt+1}, which is {order[tgt]}.")
        intro = f"{n} friends, {join(who)}, sit evenly spaced around a circular table, all facing {'away from the centre' if out else 'the centre'}."
        return pack(rng, f"{intro}\n{_numbered(clues)}\nWho sits {d_txt} to the {side} of {a}?", order[tgt], "name", lines)
    return _retry(go, rng, level)


def _anchored(t, who):
    t.dom[who] = {0}
    for o in t.group[who]:
        if o != who:
            t.dom[o] = t.dom[o] - {0}
    return t


def seating(rng, level):
    return (seating_row if rng.random() < .5 else seating_circle)(rng, level)


SETS = {"subject": ["Physics", "History", "Biology", "Music", "Geography", "Sanskrit", "Economics"],
        "city": ["Surat", "Patna", "Nagpur", "Mysuru", "Guwahati", "Shimla", "Madurai"],
        "colour": ["red", "blue", "green", "yellow", "white", "black", "orange"],
        "fruit": ["mango", "apple", "banana", "guava", "papaya", "cherry", "plum"],
        "pet": ["cat", "dog", "parrot", "rabbit", "turtle", "hamster", "goldfish"],
        "sport": ["cricket", "hockey", "tennis", "chess", "kabaddi", "football", "badminton"]}


def _short(lines, groups, n, lab, clues, say, goal):
    """Notebook 6: write only the steps that are needed for the question."""
    if not Table.EXPLAIN:
        return lines
    t = Table(groups, range(n), lab, clues, None, lambda p: p + 1)  # bare names keep it short
    t.goal = goal
    return [lines[0] + " Two items of the same kind never share a day."] + t.equations() + t.lines if t.solve() else lines


def scheduling(rng, level):
    def go(rng, level):
        n = min(6, 3 + (level + 1) // 2)
        who = names(rng, n)
        k = 1 if level < 3 else 2
        cats = rng.sample(["subject", "city"], k)
        groups, say = [who], {a: f"{a}'s talk" for a in who}
        for c in cats:
            g = rng.sample(SETS[c], n)
            groups.append(g)
            for x in g:
                say[x] = f"the {x} talk" if c == "subject" else f"the talk in {x}"
        at = {}
        for g in groups:
            o = g[:]
            rng.shuffle(o)
            at.update({x: i for i, x in enumerate(o)})
        items = [x for g in groups for x in g]
        S = lambda x: say[x][0].upper() + say[x][1:]
        pool = []
        for a in items:
            if rng.random() < .15:
                pool.append(Clue(f"{S(a)} is on {DAYS[at[a]]}.", [a], lambda p, x=at[a]: p == x))
            no = rng.choice([p for p in range(n) if p != at[a]])
            pool.append(Clue(f"{S(a)} is not on {DAYS[no]}.", [a], lambda p, x=no: p != x))
            for b in items:
                if a == b:
                    continue
                d = at[b] - at[a]
                same = any(a in g and b in g for g in groups)
                if d == 0 and a in who:
                    tx = f"{a} speaks on {b}." if b in SETS["subject"] else f"{a}'s talk is in {b}."
                    pool += [Clue(tx, [a, b], lambda p, q: p == q)] * (1 if rng.random() < .6 else 0)
                elif d == 1:
                    pool.append(Clue(f"{S(a)} is on the day immediately before {say[b]}.", [a, b], lambda p, q: q - p == 1, off=1))
                elif d > 1:
                    pool.append(Clue(f"{S(a)} is on an earlier day than {say[b]}.", [a, b], lambda p, q: p < q))
                    pool.append(Clue(f"There {'is' if d == 2 else 'are'} exactly {d-1} day{'s' if d > 2 else ''} between {say[a]} and {say[b]}.", [a, b], lambda p, q, d=d: abs(p - q) == d, gap=d))
                if d and not same and a in who and rng.random() < .3:
                    pool.append(Clue((f"{a} does not speak on {b}." if b in SETS["subject"] else f"{a}'s talk is not in {b}."), [a, b], lambda p, q: p != q))
        lab = lambda p: f"on {DAYS[p]}"
        full, Table.EXPLAIN = Table.EXPLAIN, False  # the search needs no text
        got = build(rng, groups, range(n), lab, pool, say, max_trials=2, max_chars=2300)
        Table.EXPLAIN = full
        if not got:
            return None
        clues, t = got
        x = rng.choice(items)
        lines = ["Days as numbers: " + ", ".join(f"{DAYS[p]} {p + 1}" for p in range(n)) + "."] * Table.EXPLAIN + list(t.lines)
        if rng.random() < .4:
            q, ans, ty = f"On which day is {say[x]}?", DAYS[at[x]], "day"
            lines = _short(lines, groups, n, lab, clues, say, lambda d: len(d[x]) == 1)
            lines.append(f"{S(x)} is on {ans}.")
        else:
            c = rng.randrange(1, len(groups))
            y = rng.choice(groups[c])
            z = next(a for a in who if at[a] == at[y])
            q, ans, ty = f"Who gives {say[y]}?", z, "name"
            lines = _short(lines, groups, n, lab, clues, say, lambda d: len(d[y]) == 1 and any(d[a] == d[y] for a in who))
            lines.append(f"{S(y)} and {z}'s talk are both on {DAYS[at[y]]}, so {z} gives it.")
        extra = " ".join((f"The talks are on different subjects: {join(g)}." if g[0] in SETS["subject"] else f"They are held in different cities: {join(g)}.") for g in groups[1:])
        intro = f"{join(who)} each give exactly one talk, one per day, from {DAYS[0]} to {DAYS[n-1]}. {extra} 'Exactly k days between' counts the days strictly in between."
        return pack(rng, f"{intro}\n{_numbered(clues)}\n{q}", ans, ty, lines)
    return _retry(go, rng, level)


def floors(rng, level):
    n = min(8, 4 + level)
    w = dict(units="floors", at=lambda a, p: f"{a} lives on floor {p}.", **{"not": lambda a, p: f"{a} does not live on floor {p}."},
             end=lambda a: f"{a} lives on either the lowest or the topmost floor.", noend=lambda a: f"{a} lives on neither the lowest nor the topmost floor.",
             next=lambda a, b: rng.choice([f"{b} lives immediately above {a}.", f"{a} lives on the floor just below {b}."]),
             before=lambda a, b: rng.choice([f"{a} lives somewhere below {b}.", f"{b} lives on a higher floor than {a}."]),
             gap=lambda a, b, k: f"There {'is' if k == 1 else 'are'} exactly {k} floor{'s' if k != 1 else ''} between those of {a} and {b}.",
             dist=lambda a, b, d: f"{b} lives {d} floors above {a}.", notadj=lambda a, b: f"{a} and {b} do not live on adjacent floors.")
    return _retry(lambda r, l: _line_story(
        r, l, n, lambda who: f"{join(who)} live in a building with {n} floors, one person per floor. The lowest floor is numbered 1 and the topmost {n}.",
        w, lambda p: f"on floor {p}", lambda a: f"On which floor does {a} live?", lambda p: f"Who lives on floor {p}?",
        lambda o: "From floor 1 upwards: " + ", ".join(o) + "."), rng, level)


def race(rng, level):
    n = min(8, 4 + level)
    w = dict(units="runners", at=lambda a, p: f"{a} finished {ordinal(p)}.", **{"not": lambda a, p: f"{a} did not finish {ordinal(p)}."},
             end=lambda a: f"{a} finished either first or last.", noend=lambda a: f"{a} was neither first nor last.",
             next=lambda a, b: f"{b} finished immediately after {a}.", before=lambda a, b: rng.choice([f"{a} finished ahead of {b}.", f"{b} was slower than {a}."]),
             gap=lambda a, b, k: f"Exactly {k} runner{'s' if k != 1 else ''} finished between {a} and {b}.",
             dist=lambda a, b, d: f"{b} finished {d} places behind {a}.", notadj=lambda a, b: f"{a} and {b} did not finish in consecutive places.")
    return _retry(lambda r, l: _line_story(
        r, l, n, lambda who: f"{n} runners, {join(who)}, took part in a race. There were no ties.",
        w, lambda p: f"in place {p}", lambda a: f"In which place did {a} finish?", lambda p: f"Who finished {ordinal(p)}?",
        lambda o: "Finishing order: " + ", ".join(o) + "."), rng, level)


def matching(rng, level):
    """Logic grid without any order: who owns what."""
    def go(rng, level):
        n = 3 + (level > 1) + (level > 3)
        who = names(rng, n)
        cats = rng.sample(["colour", "fruit", "pet", "sport"], 2 if level < 3 else 3)
        groups = [rng.sample(SETS[c], n) for c in cats]
        phr = {"colour": lambda x: f"the {x} bag", "fruit": lambda x: f"the {x}", "pet": lambda x: f"the {x}", "sport": lambda x: x}
        verb = {"colour": "carries", "fruit": "picked", "pet": "owns", "sport": "plays"}
        cat = {x: c for c, g in zip(cats, groups) for x in g}
        own = {}
        for g in groups:
            o = g[:]
            rng.shuffle(o)
            own.update({x: i for i, x in enumerate(o)})
        items = list(own)
        does = lambda x: f"{verb[cat[x]]} {phr[cat[x]](x)}"
        pool = []
        for a in items:
            for p in range(n):
                if p != own[a]:
                    pool.append(Clue(f"{who[p]} is not the one who {does(a)}.", [a], lambda x, p=p: x != p))
                elif rng.random() < .25:
                    pool.append(Clue(f"{who[p]} {does(a)}.", [a], lambda x, p=p: x == p))
            for b in items:
                if cat[a] != cat[b] and a < b:
                    if own[a] == own[b]:
                        pool.append(Clue(f"The person who {does(a)} also {does(b)}.", [a, b], lambda x, y: x == y))
                    else:
                        pool.append(Clue(f"The person who {does(a)} is not the person who {does(b)}.", [a, b], lambda x, y: x != y))
        say = {x: f"the one who {does(x)}" for x in items}
        got = build(rng, groups, range(n), lambda p: who[p], pool, say, max_trials=2)
        if not got:
            return None
        clues, t = got
        direct = {c.items[0] for c in clues if "not the one" not in c.text and len(c.items) == 1}
        x = rng.choice([i for i in items if i not in direct] or items)
        what = {"colour": "carries one bag", "fruit": "picked one fruit", "pet": "owns one pet", "sport": "plays one sport"}
        intro = f"There are {n} friends: {join(who)}. Each of them {join([what[c] for c in cats])}, and no two share the same one. " + " ".join(f"The {c}s are {join(g)}." for c, g in zip(cats, groups))
        return pack(rng, f"{intro}\n{_numbered(clues)}\nWho {does(x)}?", who[own[x]], "name", t.lines + [f"So {who[own[x]]} {does(x)}."])
    return _retry(go, rng, level)
