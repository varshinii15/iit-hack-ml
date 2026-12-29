"""Stage 3 puzzles: number codes, dates and times with every sum written out, letter work, and a few new types.
TEST_ONLY types are never used for training."""
import datetime as dt
from puzzles.common import NAMES, join, names, ordinal, pack

WORDS = ("APPLE BREAD BRIDGE CAMEL CANDLE CASTLE COFFEE COMET DOCTOR DRUM FLOWER FOREST GARDEN GOLD GRAPE GREEN GUITAR HAMMER HOCKEY HONEY HORSE "
         "HOTEL ISLAND JACKET JUNGLE KITE LADDER LAMP LAPTOP LEMON LION LOGIC LOTUS MANGO MARKET METAL MONKEY MUSIC NUMBER OCEAN ORANGE PALACE PAPER "
         "PENCIL PIANO PLANET PLATE POCKET QUEEN QUICK RABBIT RIVER ROBOT ROCKET SALAD SCHOOL SILVER SMART SPICE STONE STORM SUGAR SUMMER TABLE TEMPLE "
         "TIGER TRAIN TURTLE VIOLET WATER WHEAT WINDOW WINTER YELLOW ZEBRA BUTTER CIRCLE DANCER EAGLE FARMER GINGER HELMET INSECT JOKER KETTLE LIZARD "
         "MIRROR NEEDLE OLIVE PEPPER RADIO SPIDER TOMATO UNCLE VALLEY WALLET BLANKET CHICKEN DOLPHIN KITCHEN MORNING PICTURE TEACHER THUNDER").split()
V = lambda c: ord(c) - 64
MON = "January February March April May June July August September October November December".split()
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
spell = lambda w: ", ".join(f"{i} {c}" for i, c in enumerate(w, 1))
sg = lambda n: f"+ {n}" if n >= 0 else f"- {-n}"


def run(xs):
    """18, 1, 2 -> '18, 18+1=19, 19+2=21'"""
    out, t = [str(xs[0])], xs[0]
    for x in xs[1:]:
        out.append(f"{t}+{x}={t + x}")
        t += x
    return ", ".join(out)


# ---------- number codes ----------
def _fit(base, codes, lens):
    """The rule a solver would find for these sums: (times, kind, k) or a reason why not."""
    ms = [int(c / s + .5) for c, s in zip(codes, base)]
    if len(set(ms)) > 1 or ms[0] < 1:
        return None, ms
    d = [c - ms[0] * s for c, s in zip(codes, base)]
    if len(set(d)) == 1:
        return (ms[0], "const", d[0]), ms
    if d == lens:
        return (ms[0], "len", 1), ms
    if d == [-x for x in lens]:
        return (ms[0], "len", -1), ms
    return None, ms


def number_code(rng, level):
    while True:
        n = 2 if level < 3 else 3
        ws = rng.sample(WORDS, n + 1)
        rev, m = rng.random() < .6, rng.choice([1] if level == 1 else [1, 1, 2, 3])
        kind = rng.choice(["const", "const", "len"]) if level > 1 else "const"
        k = rng.choice([1, -1]) if kind == "len" else rng.choice([0, 0] + [x for x in range(-6, 7) if x])
        P = [sum(map(V, w)) for w in ws]
        L = [len(w) for w in ws]
        S = [27 * l - p for l, p in zip(L, P)] if rev else P
        C = [m * s + (k if kind == "const" else k * l) for s, l in zip(S, L)]
        if len(set(L[:n])) == 1 and level > 1 or min(C) < 1:
            continue
        f0, m0 = _fit(P[:n], C[:n], L[:n])
        f1, m1 = _fit([27 * l - p for l, p in zip(L, P)][:n], C[:n], L[:n])
        if (f1 if rev else f0) != (m, kind, k) or (f0 if rev else f1):
            continue
        same = set()  # every simple rule that fits the examples must give the same answer
        for B in (P, [27 * l - p for l, p in zip(L, P)]):
            for x in (1, 2, 3, 4):
                df = [c - x * b for c, b in zip(C, B)][:n]
                if len(set(df)) == 1:
                    same.add(x * B[n] + df[0])
                for u in (1, -1):
                    if df == [u * l for l in L[:n]]:
                        same.add(x * B[n] + u * L[n])
        if same != {C[n]}:
            continue
        break
    lines = ["Letter values A=1, ..., Z=26. The reverse value (Z=1, ..., A=26) is 27 - value, so reverse sum = 27 x letters - sum."]
    for w, p, l in zip(ws[:n], P, L):
        lines.append(f"{w}: {' '.join(f'{c}{V(c)}' for c in w)}. Sum: {run([V(c) for c in w])}. {l} letters, reverse sum 27x{l}={27 * l}, {27 * l}-{p}={27 * l - p}.")

    def attempt(name, B, fit, ms):
        t = f"Try the {name}: " + ", ".join(f"{c} / {b} is about {x}" for c, b, x in zip(C[:n], B, ms)) + ". "
        if len(set(ms)) > 1 or ms[0] < 1:
            return t + "Not the same multiple, so no."
        x = ms[0]
        t += "Differences: " + ", ".join(f"{c}-{f'{x}x{b}={c}-{x * b}' if x > 1 else b}={c - x * b}" for c, b in zip(C[:n], B)) + ". "
        if not fit:
            return t + f"Not constant, and not the letter counts {join(L[:n])}, so no."
        return t + (f"Always {fit[2]}." if fit[1] == "const" else f"This is {'' if fit[2] > 0 else 'minus '}the number of letters each time.")
    lines.append(attempt("plain sums", P, f0, m0))
    if rev:
        lines.append(attempt("reverse sums", [27 * l - p for l, p in zip(L, P)], f1, m1))
    lines.append(f"Rule: {f'{m} x ' if m > 1 else ''}{'reverse ' if rev else ''}sum" + ("" if (kind, k) == ("const", 0) else f" {sg(k)}" if kind == "const" else f" {'+' if k > 0 else '-'} number of letters") + ".")
    w, p, l, s = ws[n], P[n], L[n], S[n]
    lines.append(f"{w}: {' '.join(f'{c}{V(c)}' for c in w)}. Sum: {run([V(c) for c in w])}." + (f" Reverse sum: 27x{l}={27 * l}, {27 * l}-{p}={s}." if rev else ""))
    a = k if kind == "const" else k * l
    if m > 1 or a:
        lines.append("Code: " + (f"{m}x{s}={m * s}" if m > 1 else str(s)) + (f"; {m * s} {sg(a)} = {C[n]}." if a else "."))
    ex = join([f"{x} = {c}" for x, c in zip(ws[:n], C)])
    intro = rng.choice(["A number code assigns one number to every word, worked out from the letters of the word.", "In a certain code, each word is replaced by a single number calculated from its letters."])
    ask = rng.choice([f"What number is {w} coded as?", f"Find the code for {w}."])
    return pack(rng, f"{intro} The calculation uses the alphabet positions of the letters. {ex}. {ask}", C[n], "integer", lines, "Answer with just the integer.")


# ---------- dates ----------
leap = lambda y: y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
show = lambda d: f"{d.day} {MON[d.month - 1]} {d.year}"
mlen = lambda y, m: 29 if m == 2 and leap(y) else [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


def _span(a, b):
    """Days from a to b (less than 12 months), month by month with a running total."""
    n = (b - a).days
    if (a.year, a.month) == (b.year, b.month):
        return [f"{show(a)} to {show(b)}: {b.day} - {a.day} = {n} days."], n
    f = mlen(a.year, a.month)
    t = f - a.day
    out = [f"{show(a)} to {show(b)}: rest of {MON[a.month - 1]} {f}-{a.day}={t}"]
    y, m = a.year, a.month
    while True:
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
        d = b.day if (y, m) == (b.year, b.month) else mlen(y, m)
        out.append(f"{MON[m - 1][:3]} {t}+{d}={t + d}")
        t += d
        if (y, m) == (b.year, b.month):
            break
    assert t == n
    return ["; ".join(out) + f". Total {n} days."], n


def _count(day, k, back):
    i = DAYS.index(day)
    if not k:
        return f"0 days to count: it stays {day}."
    s = -1 if back else 1
    return f"Count {k} {'back' if back else 'forward'} from {day}: " + ", ".join(f"{j} {DAYS[(i + s * j) % 7]}" for j in range(1, k + 1)) + "."


def weekday(rng, level):
    if level == 4 and rng.random() < .4:
        return odd_days(rng)
    while True:
        a = dt.date(rng.randint(1950, 2060), rng.randint(1, 12), rng.randint(1, 28))
        b = a + dt.timedelta(rng.randint(20, 360) if level < 3 else rng.randint(400, 5000))
        if b.day <= 28:
            break
    back = level > 2 and rng.random() < .4
    known, ask = (b, a) if back else (a, b)
    lines = []
    if level < 3:
        lines, n = _span(a, b)
        r = n % 7
        lines.append(f"{n} = 7 x {n // 7} + {r}.")
    else:
        c = a.replace(year=b.year)
        y = b.year - a.year
        ls = [x for x in range(a.year, b.year + 1) if leap(x) and a < dt.date(x, 2, 29) <= c]
        lines = [f"From {show(a)} to {show(c)}: {y} year{'s' if y > 1 else ''}, 1 odd day each. 29 February falls in between in: {', '.join(map(str, ls)) or 'none'} ({len(ls)}). {y} + {len(ls)} = {y + len(ls)}, and {y + len(ls)} = 7 x {(y + len(ls)) // 7} + {(y + len(ls)) % 7}."]
        o = (y + len(ls)) % 7
        assert (c - a).days % 7 == o
        if c == b:
            r = o
        else:
            e = c > b
            s, n = _span(b, c) if e else _span(c, b)
            lines += [f"But {show(b)} is earlier than {show(c)}, so take days away." if e else f"Then go on to {show(b)}."] + s + [f"{n} = 7 x {n // 7} + {n % 7}."]
            v = o - n % 7 if e else o + n % 7
            r = v % 7
            lines.append(f"Odd days: {o} {'-' if e else '+'} {n % 7} = {v}" + (f", {'plus' if v < 0 else 'minus'} 7 = {r}" if r != v else "") + ".")
    kd, ans = DAYS[known.weekday()], DAYS[ask.weekday()]
    if back:
        lines.append(f"{show(ask)} is the earlier date, so count back.")
    lines.append(_count(kd, r, back))
    q = rng.choice([f"Given that {show(known)} is a {kd}, find the day of the week of {show(ask)}.", f"{show(known)} falls on a {kd}. On which day of the week does {show(ask)} fall?",
                    f"{rng.choice(NAMES)} reads in a calendar that {show(known)} is a {kd}. What day of the week is {show(ask)}?"])
    return pack(rng, q + " Use the Gregorian calendar.", ans, "day", lines)


def odd_days(rng):
    d = dt.date(rng.randint(1801, 2099), rng.randint(1, 12), rng.randint(1, 28))
    y = d.year - 1
    q4, h, r = y // 400 * 400, y % 400 // 100, y % 100
    ho, l = [0, 5, 3, 1][h], r // 4
    t = r + l
    s, n = _span(dt.date(d.year, 1, 1), d) if d.month > 1 else ([f"January: {d.day} days."], d.day - 1)
    n += 1
    tot = ho + t % 7 + n % 7
    lines = ["Count odd days from the year 1 (0 = Sunday, 1 = Monday, ..., 6 = Saturday).", f"Completed years: {y} = {q4} + {h * 100} + {r}.", f"{q4} years: 0 odd days. {h * 100} years: {ho} (100 -> 5, 200 -> 3, 300 -> 1).",
             f"{r} years have {l} leap years: {r} + {l} = {t} = 7 x {t // 7} + {t % 7}."] + s
    lines.append((f"Counting 1 January too: {n - 1} + 1 = {n}. " if d.month > 1 else "") + f"{n} = 7 x {n // 7} + {n % 7}.")
    lines.append(f"Total: {ho} + {t % 7} + {n % 7} = {tot} = 7 x {tot // 7} + {tot % 7}, so {DAYS[(tot - 1) % 7]}.")
    assert DAYS[(tot - 1) % 7] == DAYS[d.weekday()]
    return pack(rng, f"Using the odd-days method, find the day of the week on {show(d)}. Use the (proleptic) Gregorian calendar.", DAYS[d.weekday()], "day", lines)


def month_day(rng, level):
    L, f, w, k = rng.choice([28, 29, 30, 31]), rng.randrange(7), rng.randrange(7), rng.randint(1, 4)
    g = (w - f) % 7
    first = 1 + g
    ans = first + 7 * (k - 1)
    return pack(rng, f"In a {L}-day month, the 1st falls on a {DAYS[f]}. On what date does the {ordinal(k)} {DAYS[w]} of the month fall?", ans, "integer",
                ["Dates: " + ", ".join(f"{1 + j} {DAYS[(f + j) % 7]}" for j in range(g + 1)) + f". So the first {DAYS[w]} is the {ordinal(first)}.", f"The {ordinal(k)} {DAYS[w]} is {k - 1} week{'s' if k != 2 else ''} later: {first} + 7 x {k - 1} = {ans}."])


# ---------- times ----------
hm = lambda m: f"{m // 60 % 24:02d}:{m % 60:02d}"
dur = lambda d: " ".join(([f"{d // 60} hour{'s' if d // 60 > 1 else ''}"] if d >= 60 else []) + ([f"{d % 60} minutes"] if d % 60 else []))


def _add(t, d):
    m, h = t % 60 + d % 60, t // 60 + d // 60
    c = m // 60
    H = h + c
    return (f"{hm(t)} + {dur(d)}: minutes {t % 60}+{d % 60}={m}" + (f", which is 1 hour and {m - 60}" if c else "") + f"; hours {t // 60}+{d // 60}" + ("+1" if c else "") + f"={H}" + (f", {H}-24={H - 24}" if H > 23 else "") + f". So {hm(t + d)}."), (t + d) % 1440


def _sub(t, d):
    m, h = t % 60 - d % 60, t // 60 - d // 60
    b = m < 0
    H = h - b
    return (f"{hm(t)} - {dur(d)}: minutes {t % 60}-{d % 60}={m}" + (f", borrow 1 hour: {m}+60={m + 60}" if b else "") + f"; hours {t // 60}-{d // 60}" + ("-1" if b else "") + f"={H}" + (f", {H}+24={H + 24}" if H < 0 else "") + f". So {hm(t - d)}."), (t - d) % 1440


def clock_time(rng, level):
    who = rng.choice(NAMES)
    t, d = rng.randrange(0, 1440, 5), rng.randrange(35, 800, 5)
    k = rng.randrange(5)
    if k < 2:
        ap = rng.random() < .5
        s = f"{(t // 60 - 1) % 12 + 1}:{t % 60:02d} {'am' if t < 720 else 'pm'}" if ap else hm(t)
        pre = [f"{s} is {hm(t)} in 24-hour time."] if ap else []
        x, a = (_add if k == 0 else _sub)(t, d)
        q = (rng.choice([f"A train leaves at {s} and the journey takes {dur(d)}. At what time does it arrive?", f"{who}'s bus starts at {s} and travels for {dur(d)}. At what time does it reach the last stop?"]) if k == 0
             else rng.choice([f"A flight lands at {s} after a journey of {dur(d)}. At what time did it take off?", f"{who} reaches home at {s} after travelling for {dur(d)}. At what time did the trip start?"]))
        return pack(rng, q, hm(a), "time", pre + [x])
    if k == 2:
        ds = [rng.randrange(60, 330, 5), rng.randrange(10, 60, 5), rng.randrange(60, 330, 5)]
        lines, u = [], t
        for n, x in zip(("First leg", "Halt", "Second leg"), ds):
            s, u = _add(u, x)
            lines.append(f"{n}: {s}")
        return pack(rng, f"{who} sets off at {hm(t)}. The first leg of the trip takes {dur(ds[0])}, then there is a halt of {dur(ds[1])}, and the second leg takes {dur(ds[2])}. At what time does {who} reach the destination?", hm(u), "time", lines)
    g = rng.choice([1, 2, 3, 4, 5, 6, 10, 12])
    fast = rng.random() < .5
    r = 60 + g if fast else 60 - g
    s0 = rng.randrange(5 * 60, 12 * 60, 30)
    e = rng.choice([x for x in range(60, 660, 10) if x * g % 60 == 0] or [360])
    shown = e * r // 60
    say = f"A wall clock is set to the correct time at {hm(s0)}. It {'gains' if fast else 'loses'} {g} minute{'s' if g > 1 else ''} every hour (of correct time)."
    if k == 3:
        x, a = _add(s0, shown)
        return pack(rng, f"{say} What time does the clock show when the correct time is {hm(s0 + e)} the same day?", hm(a), "time",
                    [f"Correct time passed: {hm(s0)} to {hm(s0 + e)} is {dur(e)} = {e} minutes.", f"It {'gains' if fast else 'loses'} {g} for every 60: {e} x {g} = {e * g}, / 60 = {e * g // 60} minutes.", f"The clock moves {e} {'+' if fast else '-'} {e * g // 60} = {shown} minutes = {dur(shown)}.", x])
    x, a = _add(s0, e)
    return pack(rng, f"{say} Later the same day the clock shows {hm(s0 + shown)}. What is the correct time then?", hm(a), "time",
                [f"The clock moved from {hm(s0)} to {hm(s0 + shown)}: {dur(shown)} = {shown} minutes.", f"In 60 correct minutes the clock moves {r} minutes, so correct time passed = {shown} x 60 / {r}.", f"{shown} / {r} = {fr(shown, r)}, so it is {e} minutes = {dur(e)}.", x])


def fr(a, b):
    from math import gcd
    g = gcd(a, b)
    p, q = a // g, b // g
    return str(p) if q == 1 else f"{p}/{q}, and {p}/{q} x 60 = {p * 60 // q}"


# ---------- letter work (no reversing, vowel removal, moving or swapping: those are in the test set) ----------
def interleave(rng, level):
    n = rng.randint(4, 6)
    a, b = rng.sample([w for w in WORDS if len(w) == n], 2)
    r = "".join(x + y for x, y in zip(a, b))
    return pack(rng, f"Mix the words {a} and {b} by taking one letter from each in turn, starting with the first letter of {a}. What is the result?", r, "sequence",
                [f"{a}: {spell(a)}.", f"{b}: {spell(b)}.", "Pairs: " + ", ".join(f"{i} {x}{y}" for i, (x, y) in enumerate(zip(a, b), 1)) + ".", f"Together: {r}."])


def every_other(rng, level):
    w = "".join(rng.sample(WORDS, 2)) if level > 2 else rng.choice([x for x in WORDS if len(x) > 5])
    odd = rng.random() < .5
    r = w[0 if odd else 1::2]
    return pack(rng, f"Number the letters of {w} from the left, starting with 1. Keep only the letters at {'odd' if odd else 'even'} places. What is left?", r, "sequence",
                [f"Letters: {spell(w)}.", f"{'Odd' if odd else 'Even'} places: " + ", ".join(f"{i} {c}" for i, c in enumerate(w, 1) if i % 2 == odd) + ".", f"Result: {r}."])


def cut_places(rng, level):
    w = rng.choice([x for x in WORDS if len(x) > 4])
    ps = sorted(rng.sample(range(1, len(w) + 1), 1 + (level > 1)))
    r = "".join(c for i, c in enumerate(w, 1) if i not in ps)
    return pack(rng, f"Cross out the {join([ordinal(p) for p in ps])} letter{'s' if len(ps) > 1 else ''} of the word {w}, counting from the left in the original word. What remains?", r, "sequence",
                [", ".join(f"{i} {c} {'out' if i in ps else 'stays'}" for i, c in enumerate(w, 1)) + ".", f"Remaining: {r}."])


def drop_repeats(rng, level):
    w = rng.choice(WORDS) + rng.choice(WORDS)
    seen, ln = "", []
    for c in w:
        ln.append(f"{c} {'again, skip' if c in seen else 'new'}")
        seen += c if c not in seen else ""
    return pack(rng, f"Write the letters {w} from left to right, but leave out every letter that has already been written. What do you get?", seen, "sequence", [", ".join(ln) + ".", f"Kept: {seen}."])


def common_letters(rng, level):
    a, b = rng.sample(WORDS, 2)
    A = "".join(dict.fromkeys(a))
    k = sum(c in b for c in A)
    return pack(rng, f"How many different letters appear in both {a} and {b}?", k, "integer", [f"Different letters of {a}: {', '.join(A)}.", f"{b} is {', '.join(b)}.", ", ".join(f"{c} {'yes' if c in b else 'no'}" for c in A) + f". Yes: {k}."])


def pick_letters(rng, level):
    ws = rng.sample(WORDS, 3 + min(level, 3))
    k = rng.randint(1, 4)
    r = "".join(w[k - 1] for w in ws)
    return pack(rng, f"Take the {ordinal(k)} letter of each of these words in order and join them: {join(ws)}. What do you get?", r, "sequence", [f"{w}: {spell(w[:k])}, so {w[k - 1]}." for w in ws] + [f"Together: {r}."])


def place_code(rng, level):
    w = rng.choice([x for x in WORDS if len(x) > 4])
    ps = [rng.randint(1, len(w)) for _ in range(3 + min(level, 3))]
    r = "".join(w[p - 1] for p in ps)
    return pack(rng, f"In a secret message each number stands for a place in the key word {w} (1 is the first letter). What does {'-'.join(map(str, ps))} say?", r, "sequence", [f"Key: {spell(w)}.", ", ".join(f"{p} -> {w[p - 1]}" for p in ps) + ".", f"Message: {r}."])


def swap_letter(rng, level):
    w = rng.choice(WORDS)
    fr_ = rng.sample(sorted(set(w)), 2)
    to = rng.sample([c for c in "ABCDEFGHIKLMNOPRSTU" if c not in w], 2)
    M = dict(zip(fr_, to))
    r = "".join(M.get(c, c) for c in w)
    return pack(rng, f"In the word {w}, write {to[0]} wherever there is {fr_[0]} and {to[1]} wherever there is {fr_[1]}. What is the new string?", r, "sequence", [", ".join(f"{c} -> {M.get(c, c)}" for c in w) + ".", f"Result: {r}."])


# ---------- other new types ----------
def binary(rng, level):
    n = rng.randint(5, 2 ** (3 + level) - 1)
    b = f"{n:b}"
    if rng.random() < .5:
        x = [2 ** (len(b) - 1 - i) for i, c in enumerate(b) if c == "1"]
        return pack(rng, f"Convert the binary number {b} to a decimal number.", n, "integer", ["Place values: " + ", ".join(f"{2 ** (len(b) - 1 - i)}:{c}" for i, c in enumerate(b)) + ".", f"Add the places with 1: {run(x)}."])
    l, m = [], n
    while m:
        l.append(f"{m} = 2 x {m // 2} + {m % 2}")
        m //= 2
    return pack(rng, f"Write the decimal number {n} in binary.", b, "sequence", ["; ".join(l) + ".", f"The remainders read from the last to the first: {b}."])


def roman(rng, level):
    n = rng.randint(4, 60 * level)
    T = [(100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    r, m, ps = "", n, []
    for v, s in T:
        while m >= v:
            ps.append((v, s))
            r += s
            m -= v
    if rng.random() < .5:
        return pack(rng, f"What number is the Roman numeral {r}?", n, "integer", ["Parts: " + ", ".join(f"{s} {v}" for v, s in ps) + ".", f"Add: {run([v for v, _ in ps])}."])
    lines, m = [], n
    for v, s in ps:
        lines.append(f"{m}-{v}={m - v} ({s})")
        m -= v
    return pack(rng, f"Write {n} as a Roman numeral.", r, "sequence", [", ".join(lines) + ".", f"Together: {r}."])


def switches(rng, level):
    ls = "ABCD"[:min(4, 2 + level // 2 + 1)]
    val = {c: rng.random() < .5 for c in ls}
    t = lambda b: "on" if b else "off"
    x, cur, q, lines = list(ls), None, [], []
    for i in range(1, len(ls)):
        l, r = (ls[0], ls[1]) if i == 1 else (f"lamp {i - 1}", ls[i])
        a, b = (val[l], val[r]) if i == 1 else (cur, val[r])
        op = rng.choice(["both", "one", "exact"])
        cur = (a and b) if op == "both" else (a or b) if op == "one" else a != b
        n1, n2 = (f"switch {l}" if i == 1 else l), f"switch {r}"
        q.append(f"Lamp {i} is on only when " + {"both": f"both {n1} and {n2} are on", "one": f"at least one of {n1} and {n2} is on", "exact": f"exactly one of {n1} and {n2} is on"}[op] + ".")
        lines.append(f"Lamp {i}: {n1} is {t(a)}, {n2} is {t(b)}; {dict(both='both are', one='at least one is', exact='exactly one is')[op]} needed, so lamp {i} is {t(cur)}.")
    return pack(rng, f"{join([f'Switch {c} is {t(val[c])}' for c in ls])}. {' '.join(q)} Is lamp {len(ls) - 1} on or off?", t(cur), "word", lines, "Answer with just the word on or off.")


def handshakes(rng, level):
    n = rng.randint(4, 8 + 4 * level)
    p = n * (n - 1)
    if rng.random() < .5:
        return pack(rng, f"{n} people meet and each shakes hands once with everybody else. How many handshakes are there?", p // 2, "integer", [f"Each of {n} people shakes {n} - 1 = {n - 1} hands: {n} x {n - 1} = {p}.", f"Every handshake was counted twice: {p} / 2 = {p // 2}."])
    return pack(rng, f"In a league of {n} teams every team plays every other team twice, once at home and once away. How many matches are played?", p, "integer", [f"Each of {n} teams has {n} - 1 = {n - 1} home matches.", f"{n} x {n - 1} = {p}."])


def tank(rng, level):
    c, i, o = rng.randrange(60, 400, 20), rng.randint(5, 20), rng.randint(1, 4)
    t = rng.randint(3, 4 + 2 * level)
    s = rng.randrange(0, 40, 5)
    lines, v, cap = [], s, False
    for h in range(1, t + 1):
        n = v + i - o
        lines.append(f"Hour {h}: {v} + {i} - {o} = {n}" + (f", more than {c}, so {c}" if n > c else "") + ".")
        v = min(n, c)
    return pack(rng, f"A tank holds at most {c} litres and has {s} litres in it. Each hour {i} litres flow in and {o} litres leak out. How many litres are in it after {t} hours?", v, "integer", lines)


def votes(rng, level):
    ws = names(rng, 3)
    while True:
        a, b, k = rng.randint(10, 60), rng.randint(2, 15), rng.randint(2, 15)
        break
    v = [a, a + b, a + b - k]
    tot = sum(v)
    return pack(rng, f"In a class vote {ws[1]} got {b} more votes than {ws[0]}, and {ws[2]} got {k} fewer votes than {ws[1]}. {ws[0]} got {a} votes. How many votes were given in all?", tot, "integer",
                [f"{ws[1]}: {a} + {b} = {v[1]}.", f"{ws[2]}: {v[1]} - {k} = {v[2]}.", f"Total: {run(v)}."])


SUMS = {f.__name__: f for f in (number_code, weekday, month_day, clock_time)}
LETTERS = {f.__name__: f for f in (interleave, every_other, cut_places, drop_repeats, common_letters, pick_letters, place_code, swap_letter)}
OTHER = {f.__name__: f for f in (binary, roman, switches, handshakes, tank, votes)}


# ---------- only for testing ----------
def t_coins(rng, level):
    cs = sorted(rng.sample([3, 4, 5, 6, 7, 8, 9, 10], 3)) + [1]
    n = rng.randint(11, 12 + 8 * level)
    best = [0] + [99] * n
    for i in range(1, n + 1):
        best[i] = 1 + min(best[i - c] for c in cs if c <= i)
    return pack(rng, f"A country has coins of value {join(sorted(cs))}, as many of each as you like. What is the smallest number of coins that make exactly {n}?", best[n], "integer", "Test only.")


def t_brackets(rng, level):
    s, d, m = "", 0, 0
    while len(s) < 6 + 2 * level or d:
        o = d == 0 or (len(s) + d < 6 + 2 * level and rng.random() < .6)
        s += "(" if o else ")"
        d += 1 if o else -1
        m = max(m, d)
    return pack(rng, f"In the bracket string {s} every bracket is properly closed. What is the greatest number of brackets that are open at the same time?", m, "integer", "Test only.")


def t_angle(rng, level):
    h, m = rng.randint(1, 12), rng.randrange(0, 60, 10)
    a = abs(30 * (h % 12) + m / 2 - 6 * m)
    return pack(rng, f"What is the smaller angle, in degrees, between the hour hand and the minute hand of a clock at {h}:{m:02d}?", int(min(a, 360 - a)), "integer", "Test only.")


def t_ages(rng, level):
    a, b = names(rng, 2)
    y, k, n = rng.randint(3, 15), rng.randint(2, 4), rng.randint(2, 12)
    x = k * y
    return pack(rng, f"{a} is {k} times as old as {b}. In {n} years the sum of their ages will be {x + y + 2 * n}. How old is {a} now?", x, "integer", "Test only.")


def t_letter_grid(rng, level):
    n = 3 if level < 4 else 4
    g = [[rng.choice("ABCDEFGHKLMNPRST") for _ in range(n)] for _ in range(n)]
    c = rng.random() < .5
    k = rng.randint(1, n)
    r = "".join(g[i][k - 1] for i in range(n)) if c else "".join(g[i][i] for i in range(n))
    return pack(rng, f"Letters are written in a square with these rows: {'; '.join(' '.join(x) for x in g)}. Which letters do you read " + (f"in column {k} from top to bottom?" if c else "on the diagonal from the top left to the bottom right?"), r, "sequence", "Test only.")


def t_lift(rng, level):
    f = s = rng.randint(3, 9)
    q = []
    tot = 0
    for _ in range(level + 1):
        n = rng.choice([x for x in range(1, 13) if x != f])
        q.append(n)
        tot += abs(n - f)
        f = n
    return pack(rng, f"A lift starts on floor {s} and stops at floors {join(q)} in this order. How many floors does it travel in all?", tot, "integer", "Test only.")


TEST_ONLY = {f.__name__: f for f in (t_coins, t_brackets, t_angle, t_ages, t_letter_grid, t_lift)}
