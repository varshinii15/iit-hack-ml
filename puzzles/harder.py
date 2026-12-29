"""Harder versions of the provided families other than seating and scheduling (those are in placement.py)."""
import datetime as dt
import itertools
import math
from fractions import Fraction as F
from functools import lru_cache

from .common import names, join, pack, fmt, hhmm, ordinal
from .placement import DAYS

# ---------- blood relations ----------
VOC = "father mother son daughter brother sister grandfather grandmother grandson granddaughter uncle aunt nephew niece husband wife cousin father-in-law mother-in-law son-in-law daughter-in-law brother-in-law sister-in-law".split()
STEP = ["father", "mother", "son", "daughter", "brother", "sister", "husband", "wife"]
MALE = {"father", "son", "brother", "grandfather", "grandson", "uncle", "nephew", "husband", "father-in-law", "son-in-law", "brother-in-law"}


class _Family:
    """A five-generation family, large enough to show every way two relations can combine."""

    def __init__(self):
        self.sex, self.par, self.sp, self.kids = [], [], [], []

        def add(s, par=None):
            self.sex.append(s); self.par.append(par); self.sp.append(None); self.kids.append([])
            return len(self.sex) - 1

        def grow(p, depth):
            q = add(1 - self.sex[p])
            self.sp[p], self.sp[q] = q, p
            if depth == 3:  # the spouse has a family as well
                gp = add(1), add(0)
                self.sp[gp[0]], self.sp[gp[1]] = gp[1], gp[0]
                self.par[q] = gp
                sib = [add(s, gp) for s in (0, 1)]
                self.kids[gp[0]] = self.kids[gp[1]] = [q] + sib
                for s in sib:
                    grow(s, 0)
            if depth >= 0:
                ks = [add(s, (p, q)) for s in (0, 1, 0, 1)]
                self.kids[p] = self.kids[q] = ks
                if depth:
                    for k in ks[1:]:
                        grow(k, depth - 1)
        grow(add(1), 4)

    def sib(self, a, b):
        return a != b and self.par[a] is not None and self.par[a] == self.par[b]

    def rel(self, a, b):
        """Word w with 'a is b's w', or None."""
        P = lambda x: self.par[x] or ()
        m = self.sex[a]
        w = lambda x, y: x if m else y
        if a in P(b): return w("father", "mother")
        if b in P(a): return w("son", "daughter")
        if self.sib(a, b): return w("brother", "sister")
        if self.sp[a] == b: return w("husband", "wife")
        if any(a in P(p) for p in P(b)): return w("grandfather", "grandmother")
        if any(b in P(p) for p in P(a)): return w("grandson", "granddaughter")
        if any(self.sib(a, p) or (self.sp[a] is not None and self.sib(self.sp[a], p)) for p in P(b)): return w("uncle", "aunt")
        if any(self.sib(b, p) or (self.sp[b] is not None and self.sib(self.sp[b], p)) for p in P(a)): return w("nephew", "niece")
        if any(self.sib(p, q) for p in P(a) for q in P(b)): return "cousin"
        if self.sp[b] is not None and a in P(self.sp[b]): return w("father-in-law", "mother-in-law")
        if self.sp[a] is not None and b in P(self.sp[a]): return w("son-in-law", "daughter-in-law")
        if (self.sp[b] is not None and self.sib(a, self.sp[b])) or (self.sp[a] is not None and self.sib(self.sp[a], b)): return w("brother-in-law", "sister-in-law")
        return None


@lru_cache(None)
def combine():
    """(x, y) -> z when 'A is B's x, B is C's y' always makes A C's z. Ambiguous combinations are left out."""
    f = _Family()
    n = len(f.sex)
    R = [[f.rel(a, b) if a != b else None for b in range(n)] for a in range(n)]
    out = {}
    for b in range(n):
        A = [(a, R[a][b]) for a in range(n) if R[a][b] in STEP]
        C = [(c, R[b][c]) for c in range(n) if R[b][c]]
        for a, x in A:
            for c, y in C:
                if a != c:
                    out.setdefault((x, y), set()).add(R[a][c])
    return {k: next(iter(v)) for k, v in out.items() if len(v) == 1 and None not in v}


ASSUME = "Assume every marriage is between a man and a woman, nobody has married more than once, there are no step- or half-relations, and there are no family links other than those implied by the statements."


MEN = "Aarav Akash Anil Chirag Daksh Dev Gautam Hari Imran Joel Kabir Leo Mahesh Mohan Omar Rishi Rohit Sahil Vikas Vivek".split()
WOMEN = "Aditi Bela Deepa Elena Esha Farah Gita Hema Ira Lata Maya Mira Naina Neha Pallavi Rekha Sana Shreya Tara Uma Vani Yamini Zara".split()


@lru_cache(None)
def _links():
    f = _Family()
    n = len(f.sex)
    near = {b: [(a, f.rel(a, b)) for a in range(n) if a != b and f.rel(a, b) in STEP] for b in range(n)}
    return f, near


def blood(rng, level):
    """Walk between different members of one real family, so that the statements can never contradict each other."""
    T = combine()
    f, near = _links()
    L = min(7, 2 + level)
    while True:
        path = [rng.randrange(len(f.sex))]
        chain, rels = [], []
        while len(chain) < L:
            opts = []
            for a, w in near[path[-1]]:
                if a in path:
                    continue
                r = w if not rels else T.get((w, rels[-1]))
                if r and r == f.rel(a, path[0]):
                    opts.append((a, w, r))
            if not opts:
                break
            kinds = sorted({w for _, w, _ in opts})
            w0 = rng.choice(kinds)
            a, w, r = rng.choice([o for o in opts if o[1] == w0])
            path.append(a); chain.append(w); rels.append(r)
        if len(chain) == L and len(set(chain)) > 1:
            break
    m, w = rng.sample(MEN, len(path)), rng.sample(WOMEN, len(path))
    who = [m.pop() if f.sex[p] else w.pop() for p in path]
    st = [f"{who[i+1]} is the {c} of {who[i]}." for i, c in enumerate(chain)]
    lines = [f"Work along the chain towards {who[0]}.", f"{who[1]} is {who[0]}'s {rels[0]}."]
    for i in range(1, L):
        lines.append(f"{who[i+1]} is the {chain[i]} of {who[i]}, who is {who[0]}'s {rels[i-1]}, so {who[i+1]} is {who[0]}'s {rels[i]}.")
    rng.shuffle(st)
    a, b = who[L], who[0]
    q = f"Read these statements about a family. {' '.join(st)} {ASSUME} How is {a} related to {b}? Complete the sentence \"{a} is {b}'s ____.\" Choose one word from: {', '.join(VOC)}."
    return pack(rng, q, rels[-1], "word", lines)


# ---------- direction ----------
C8 = ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"]
VEC = {0: (0, 1), 2: (1, 0), 4: (0, -1), 6: (-1, 0)}


def compass(x, y):
    return (("North" if y > 0 else "South" if y < 0 else "") + ("-" if x and y else "") + ("East" if x > 0 else "West" if x < 0 else ""))


def direction(rng, level):
    if rng.random() < .2:
        h = h0 = rng.randrange(8)
        lines, ev = [], []
        for _ in range(3 + level):
            d, cw = rng.choice([45, 90, 135, 180, 225, 270]), rng.random() < .5
            h2 = (h + (d if cw else -d) // 45) % 8
            ev.append(f"{d} degrees {'clockwise' if cw else 'anticlockwise'}")
            lines.append(f"{C8[h]}, {d} {'clockwise' if cw else 'anticlockwise'}: {C8[h2]}.")
            h = h2
        a = names(rng, 1)[0]
        return pack(rng, f"{a} is facing {C8[h0]} and turns {', then '.join(ev)}. Which direction is {a} facing now?", C8[h], "direction", lines)
    m = 4 + level
    while True:
        a = names(rng, 1)[0]
        h, x, y = rng.choice([0, 2, 4, 6]), 0, 0
        txt, lines = [], ["Start at (0, 0) with North as +y and East as +x."]
        for i in range(m):
            t = rng.choice([("left", -2), ("right", 2), ("left", -2), ("right", 2), ("around", 4)]) if i else None
            d = rng.randint(1, 20)
            if t:
                h = (h + t[1]) % 8
            x, y = x + VEC[h][0] * d, y + VEC[h][1] * d
            if not t:
                txt.append(f"{a} walks {d} km towards the {C8[h]}")
                lines.append(f"{d} km {C8[h]}: ({x}, {y}).")
            else:
                txt.append(f"turns {t[0]} and walks {d} km")
                lines.append(f"Turn {t[0]}, facing {C8[h]}, {d} km: ({x}, {y}).")
        if (x, y) == (0, 0):
            continue
        dist = math.isqrt(x * x + y * y)
        if rng.random() < .5:
            if dist * dist != x * x + y * y:
                continue
            q, ans, ty = "How far, in km, is " + a + " from the starting point in a straight line?", dist, "integer"
            lines.append(f"Distance = sqrt({abs(x)}^2 + {abs(y)}^2) = sqrt({x*x+y*y}) = {dist}.")
        elif rng.random() < .5:
            q, ans, ty = f"In which direction is {a} from the starting point?", compass(x, y), "direction"
            lines.append(f"The offset ({x}, {y}) points {ans}.")
        else:
            q, ans, ty = f"In which direction is the starting point from where {a} is now?", compass(-x, -y), "direction"
            lines.append(f"The way back is ({-x}, {-y}), which points {ans}.")
        return pack(rng, "Starting from a bus stop, " + ". Then the walker ".join(txt).replace("the walker", a) + ". " + q, ans, ty, lines)


# ---------- coding ----------
WORDS = "BRIDGE CANDLE DOCTOR FLOWER GARDEN HAMMER ISLAND JUNGLE KITTEN LADDER MARKET NEEDLE ORANGE PENCIL ROCKET SILVER TEMPLE WINDOW PLANT TRAIN CLOUD STONE RIVER LIGHT MOUSE BREAD CHAIR GRAPE HORSE TIGER".split()
A = lambda c: ord(c) - 64
L_ = lambda v: chr((v - 1) % 26 + 65)
RULES = {  # name -> (per-letter shift or map given index and letter, description, reversed first?)
    "alt": lambda k: (lambda i, v: v + (k if i % 2 == 0 else -k), f"letters in odd places move {k} forward, letters in even places {k} back"),
    "grow": lambda k: (lambda i, v: v + i + k, f"the 1st letter moves {k} forward and every next letter one more"),
    "vowel": lambda k: (lambda i, v: v + (k if L_(v) in "AEIOU" else -1), f"vowels move {k} forward, consonants 1 back"),
    "mirror": lambda k: (lambda i, v: 27 - v + k, f"each letter is replaced by its mirror letter (A-Z, B-Y, ...)" + (f" and then moved {k} forward" if k else "")),
    "shift": lambda k: (lambda i, v: v + k, f"every letter moves {k} forward"),
}


def coding(rng, level):
    name = rng.choice(["alt", "grow", "vowel", "mirror"] + (["shift"] if level > 1 else []))
    k = rng.randint(1, 4)
    f, desc = RULES[name](k)
    rev = name == "shift" or (level > 3 and rng.random() < .5)
    pre = (lambda w: w[::-1]) if rev else (lambda w: w)
    enc = lambda w: "".join(L_(f(i, A(c))) for i, c in enumerate(pre(w)))
    ws = rng.sample(WORDS, 3)
    e1, e2, target = ws
    def show(w):
        p = pre(w)
        return (f"{w} reversed is {p}. " if rev else "") + ", ".join(f"{c}{A(c)}->{L_(f(i, A(c)))}{A(L_(f(i, A(c))))}" for i, c in enumerate(p))
    lines = [f"Compare {e1} with {enc(e1)} by alphabet positions.", show(e1) + ".", f"Rule: {'write the word backwards, then ' if rev else ''}{desc}.", f"Check {e2}: {show(e2)} -> {enc(e2)}, matches."]
    q = f"In a certain code {e1} is written as {enc(e1)} and {e2} is written as {enc(e2)}. "
    if rng.random() < .3 and name != "vowel":
        lines.append(f"Decode {enc(target)} by undoing the rule: " + ", ".join(f"{L_(f(i, A(c)))}->{c}" for i, c in enumerate(pre(target))) + (f", giving {pre(target)}; reversed: {target}." if rev else f", giving {target}."))
        return pack(rng, q + f"Which word is written as {enc(target)} in this code?", target, "word", lines)
    lines.append(f"{target}: {show(target)} -> {enc(target)}.")
    return pack(rng, q + f"How is {target} written in this code?", enc(target), "sequence", lines)


# ---------- series ----------
def series(rng, level):
    k = rng.randrange(6)
    n = 6 + (k in (2,))*2
    if k == 0:  # second differences constant or growing
        a, d, s = rng.randint(1, 20), rng.randint(1, 9), rng.randint(2, 7)
        x = [a]
        for i in range(n): x.append(x[-1] + d + s * i)
        D = [q - p for p, q in zip(x, x[1:])]
        lines = ["Differences: " + ", ".join(map(str, D[:-1])) + ".", f"These rise by {s} each time, so the next difference is {D[-2]} + {s} = {D[-1]}.", f"{x[-2]} + {D[-1]} = {x[-1]}."]
    elif k == 1:  # x*a + b
        m, b = rng.randint(2, 3), rng.choice([-3, -2, -1, 1, 2, 3, 4])
        n = 5 if m == 3 else 6
        x = [rng.randint(3, 8)]
        for _ in range(n): x.append(x[-1] * m + b)
        s = f"{'+' if b > 0 else '-'} {abs(b)}"
        lines = ["The terms grow by a factor of about %d, so test 'x %d plus a constant'." % (m, m)] + [f"{x[i]} x {m} {s} = {x[i+1]}." for i in range(3)] + [f"Next: {x[-2]} x {m} {s} = {x[-1]}."]
    elif k == 2:  # two series mixed
        a, b, p, q = rng.randint(2, 20), rng.randint(20, 60), rng.randint(2, 9), rng.randint(2, 9)
        m = rng.random() < .4
        O = [a * 2 ** i if m else a + p * i for i in range(6)]
        E = [b - q * i for i in range(6)]
        x = [v for t in zip(O, E) for v in t][:n + 1]
        lines = ["The terms jump up and down, so split the odd and even places.", "Odd places: " + ", ".join(map(str, x[:-1][0::2])) + (" (doubling)." if m else f" (+{p} each)."), "Even places: " + ", ".join(map(str, x[1::2])) + f" (-{q} each).", f"The missing term is in an odd place: {x[-3]} {'x 2' if m else f'+ {p}'} = {x[-1]}."]
    elif k == 3:  # sum of previous two plus c
        x, c = [rng.randint(1, 6), rng.randint(2, 9)], rng.randint(1, 4)
        for _ in range(n - 1): x.append(x[-1] + x[-2] + c)
        lines = [f"Test 'sum of the two terms before, plus a constant'."] + [f"{x[i]} + {x[i+1]} + {c} = {x[i+2]}." for i in range(3)] + [f"Next: {x[-3]} + {x[-2]} + {c} = {x[-1]}."]
    elif k == 4:  # alternate operations
        m, b = rng.randint(2, 3), rng.randint(1, 9)
        x = [rng.randint(2, 7)]
        for i in range(n): x.append(x[-1] * m if i % 2 == 0 else x[-1] + b)
        lines = [f"Two operations take turns: x {m}, then + {b}."] + [f"{x[i]} {f'x {m}' if i % 2 == 0 else f'+ {b}'} = {x[i+1]}." for i in range(n)]
        lines[-1] = "Next: " + lines[-1]
    else:  # n^2 or n^3 with offset
        s, c, e = rng.randint(1, 6), rng.choice([-3, -2, -1, 1, 2, 3, 5]), rng.choice([2, 3])
        x = [(s + i) ** e + c for i in range(n + 1)]
        g = f"{'+' if c > 0 else '-'} {abs(c)}"
        lines = [f"The terms sit close to {'squares' if e == 2 else 'cubes'}."] + [f"{s+i}^{e} {g} = {x[i]}." for i in range(3)] + [f"Next: {s+n}^{e} {g} = {(s+n)**e} {g} = {x[-1]}."]
    return pack(rng, rng.choice(["Find the next number in the series: ", "Which number continues this pattern: ", "What comes next: "]) + ", ".join(map(str, x[:-1])) + ", ?", x[-1], "integer", lines)


# ---------- calendar and clocks ----------
def calendar(rng, level):
    k = rng.randrange(5)
    if k == 0:
        d0 = dt.date(rng.randint(1970, 2060), rng.randint(1, 12), rng.randint(1, 28))
        n = rng.randint(50, 300 * level)
        d1 = d0 + dt.timedelta(n if rng.random() < .6 else -n)
        fw = d1 > d0
        w0, w1 = DAYS[d0.weekday()], DAYS[d1.weekday()]
        return pack(rng, f"If today is a {w0}, which day of the week {'will it be in' if fw else 'was it'} {n} days{'' if fw else ' ago'}?", w1, "day", [f"{n} = 7 x {n//7} + {n%7}, so only {n%7} day(s) matter.", f"{n%7} day(s) {'after' if fw else 'before'} {w0} is {w1}."])
    if k == 1:
        y, m, d = rng.randint(1985, 2060), rng.randint(1, 12), rng.randint(1, 28)
        a = dt.date(y, m, d)
        b = dt.date(y + rng.randint(0, 1), rng.randint(1, 12), rng.randint(1, 28))
        if b <= a: return calendar(rng, level)
        mon = lambda q: q.strftime("%B")
        pts, cur, parts = [], a, []
        while (cur.year, cur.month) != (b.year, b.month):
            nx = dt.date(cur.year + cur.month // 12, cur.month % 12 + 1, 1)
            parts.append(((nx - cur).days - (1 if cur == a else 0), cur.strftime("%b")))
            cur = nx
        n = (b - a).days
        parts.append((b.day, b.strftime("%b"))) if parts else parts.append((n, b.strftime("%b")))
        lines = [f"Days from {d} {mon(a)} {y} to {b.day} {mon(b)} {b.year}: " + " + ".join(f"{p} ({q})" for p, q in parts) + f" = {n}."] 
        assert sum(p for p, _ in parts) == n
        lines += [f"{n} = 7 x {n//7} + {n%7}.", f"{n%7} day(s) after {DAYS[a.weekday()]} is {DAYS[b.weekday()]}."]
        return pack(rng, f"{d} {mon(a)} {y} is a {DAYS[a.weekday()]}. Which day of the week is {b.day} {mon(b)} {b.year}? Use the Gregorian calendar.", DAYS[b.weekday()], "day", lines)
    if k == 2:  # relative day phrases
        W = {"the day before yesterday": -2, "yesterday": -1, "tomorrow": 1, "the day after tomorrow": 2}
        p, q = rng.choice(list(W)), rng.randint(3, 30 * level)
        t = rng.randrange(7)
        past = W[p] < 0
        lines = [f"{p[0].upper()+p[1:]} is {DAYS[(t+W[p])%7]}, so today is {DAYS[t]}.", f"{q} = 7 x {q//7} + {q%7}; {q%7} day(s) after {DAYS[t]} is {DAYS[(t+q)%7]}."]
        return pack(rng, f"If {p} {'was' if past else 'will be'} a {DAYS[(t+W[p])%7]}, which day will it be {q} days from today?", DAYS[(t + q) % 7], "day", lines)
    if k == 3:  # two faulty clocks
        g, l = rng.randint(1, 6), rng.randint(1, 6)
        h = rng.randint(3, 6 + 3 * level)
        s = rng.randrange(6 * 60, 12 * 60, 30)
        return pack(rng, f"Two clocks are both set correctly at {hhmm(s)}. One gains {g} minute{'s' if g>1 else ''} per hour and the other loses {l} minute{'s' if l>1 else ''} per hour. By how many minutes do they differ after {h} hours?", (g + l) * h, "integer", [f"Each hour they drift apart by {g} + {l} = {g+l} minutes.", f"After {h} hours: {h} x {g+l} = {(g+l)*h} minutes."])
    t = rng.randrange(4 * 60, 22 * 60, 5)
    s, ev, lines = t, [], []
    for i in range(1 + level):
        d = rng.randrange(10, 200, 5)
        w = "travels" if i % 2 == 0 else "waits"
        ev.append(f"{w} for " + (f"{d//60} h {d%60} min" if d >= 60 else f"{d} min"))
        lines.append(f"{hhmm(t)} + {d//60} h {d%60} min = {hhmm(t+d)}" + (" (next day)" if (t % 1440) + d >= 1440 else "") + ".")
        t += d
    return pack(rng, f"{names(rng,1)[0]} sets out at {hhmm(s)}, {join(ev, 'and then')}. What time is it then?", hhmm(t), "time", lines)


# ---------- arithmetic ----------
def arith(rng, level):
    k = rng.randrange(6)
    a, b, c = names(rng, 3)
    if k == 0:
        P, ds = rng.randint(4, 60) * 100, [rng.choice([5, 10, 15, 20, 25, 30]) for _ in range(min(3, 1 + level // 2 + 1))]
        x, lines = F(P), []
        for d in ds:
            y = x * (100 - d) / 100
            lines.append(f"{fmt(x)} less {d}%: {fmt(x)} x {100-d}/100 = {fmt(y)}.")
            x = y
            if x.denominator not in (1, 2, 4, 5, 10, 20, 25, 50, 100): return arith(rng, level)
        return pack(rng, f"A cooler marked at ₹{P} is sold with successive discounts of {join([f'{d}%' for d in ds])}. What is the selling price in rupees?", fmt(x), "decimal", lines)
    if k == 1:
        P, r, n = rng.randint(1, 20) * 1000, rng.choice([5, 10, 20]), 2 + (level > 2)
        x, lines = F(P), []
        for i in range(n):
            y = x * (100 + r) / 100
            lines.append(f"Year {i+1}: {fmt(x)} + {r}% = {fmt(y)}.")
            x = y
        ci, si = x - P, F(P * r * n, 100)
        lines += [f"Compound interest = {fmt(x)} - {P} = {fmt(ci)}.", f"Simple interest = {P} x {r} x {n} / 100 = {fmt(si)}.", f"Difference = {fmt(ci - si)}."]
        return pack(rng, f"₹{P} is lent for {n} years at {r}% per annum. How much more, in rupees, does compound interest (compounded annually) bring than simple interest?", fmt(ci - si), "decimal", lines)
    if k == 2:
        n1, n2 = rng.randint(10, 40), rng.randint(10, 40)
        m1, m2 = rng.randint(40, 80), rng.randint(40, 80)
        t = n1 * m1 + n2 * m2
        v = F(t, n1 + n2)
        return pack(rng, f"Section A has {n1} students with an average of {m1} marks and section B has {n2} students with an average of {m2} marks. What is the average of all the students?", fmt(v), "decimal", [f"Totals: {n1} x {m1} = {n1*m1} and {n2} x {m2} = {n2*m2}.", f"Average = {t}/{n1+n2} = {fmt(v)}."])
    if k == 3:
        x, d, m = rng.randint(5, 20), rng.randint(20, 32), rng.choice([2, 3])
        # parent is x + d now; t years until the parent is m times as old
        t = F(d, m - 1) - x
        if t <= 0 or t.denominator > 1: return arith(rng, level)
        return pack(rng, f"{a} is {x} years old and {a}'s father is {x+d}. In how many years will the father be {'twice' if m == 2 else 'three times'} as old as {a}?", t, "integer", [f"The age gap stays {d}.", f"When the father is {m} times as old, the gap is {m-1} times {a}'s age, so {a} is {d}/{m-1} = {d//(m-1)}.", f"That is {d//(m-1)} - {x} = {t} years from now."])
    if k == 4:
        r = [rng.randint(1, 7) for _ in range(3)]
        if len(set(r)) < 3: return arith(rng, level)
        u = rng.randint(5, 60) * 5
        i, j = rng.sample(range(3), 2)
        if r[i] < r[j]: i, j = j, i
        T = sum(r) * u
        w = [a, b, c]
        return pack(rng, f"₹{T} is shared among {a}, {b} and {c} in the ratio {r[0]}:{r[1]}:{r[2]}. How many rupees more does {w[i]} get than {w[j]}?", (r[i] - r[j]) * u, "integer", [f"Parts: {r[0]} + {r[1]} + {r[2]} = {sum(r)}; one part = {T}/{sum(r)} = {u}.", f"Difference = {r[i]-r[j]} parts = {r[i]-r[j]} x {u} = {(r[i]-r[j])*u}."])
    cp, up, d = rng.randint(4, 50) * 20, rng.choice([20, 25, 30, 40, 50, 60]), rng.choice([10, 15, 20])
    mp = F(cp * (100 + up), 100)
    sp = mp * (100 - d) / 100
    g = (sp - cp) * 100 / cp
    gp = "profit" if g > 0 else "loss"
    if g == 0: return arith(rng, level)
    return pack(rng, f"A trader buys a fan for ₹{cp}, marks it {up}% above cost and then gives a {d}% discount on the marked price. What is the {gp} percentage?", fmt(abs(g)), "decimal", [f"Marked price = {cp} x {100+up}/100 = {fmt(mp)}.", f"Selling price = {fmt(mp)} x {100-d}/100 = {fmt(sp)}.", f"{gp.capitalize()} = {fmt(abs(sp-cp))}; {fmt(abs(sp-cp))}/{cp} x 100 = {fmt(abs(g))}%."])
