"""Rewrite the organisers' seating, scheduling and letter-code solutions so that no step is skipped (used by notebook 6).

Their seating solutions jump ("so Kavya is in seat 4 (given clue 2)"), and their letter codes write 'S-3=P' without the numbers.
Here the clues are read from the question, our possibility table solves the puzzle, and every sum is written out. A new
solution is used only if it ends in the organisers' own answer; questions and answers never change."""
import re

from puzzles.placement import DAYS, _anchored
from puzzles.table import Clue, Contradiction, Table

WORD = {w: i for i, w in enumerate("zero one two three four five six seven eight nine".split())}
WORD.update({w: i for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth".split(), 1)})
WORD["immediately"] = 1
num = lambda s: int(s) if s.isdigit() else WORD[s]
N = "([A-Z][a-z]+)"
split = lambda s: re.split(r", | and ", s)


class Unread(Exception):
    pass


def _clue(no, text, items, test, off=None, gap=None):
    c = Clue(text, items, test, off, gap)
    c.no = no
    return c


def seating(q):
    head, body = q.split("\n", 1)
    ring = "circular" in head or "round table" in head
    m = re.search(r"\w+ (?:students|colleagues|friends), (.*?), (?:sit|are sitting)", head)
    if not m or (ring and "facing the cent" not in head):
        raise Unread("head")
    who = split(m[1])
    n = len(who)
    adj = (lambda p, q: (p - q) % n in (1, n - 1)) if ring else (lambda p, q: abs(p - q) == 1)

    def side(no, c, a, k, lr, b):  # a sits k to the left/right of b
        if ring:  # facing the centre, left is the next seat clockwise
            d = k if lr == "left" else -k
            return [_clue(no, c, [b, a], lambda p, q: (q - p) % n == d % n, off=d)]
        d = -k if lr == "left" else k
        return [_clue(no, c, [b, a], lambda p, q: q - p == d, off=d)]

    def parse(no, c):
        F = lambda p: re.fullmatch(p, c)
        if m := F(rf"{N} (?:sits|is seated) somewhere to the (left|right) of {N}\."):
            return [_clue(no, c, [m[1], m[3]], (lambda p, q: p < q) if m[2] == "left" else (lambda p, q: p > q))]
        if m := F(rf"{N} (?:sits|is seated) somewhere to {N}'s (left|right)\."):
            return [_clue(no, c, [m[1], m[2]], (lambda p, q: p < q) if m[3] == "left" else (lambda p, q: p > q))]
        if m := F(rf"{N} (?:sits|is seated) (\w+) to the (left|right) of {N}\."):
            return side(no, c, m[1], num(m[2]), m[3], m[4])
        if m := F(rf"{N} (?:sits|is seated) (\w+) to {N}'s (left|right)\."):
            return side(no, c, m[1], num(m[2]), m[4], m[3])
        if m := F(rf"{N} and {N} are the two immediate neighbours of {N}\."):
            return [_clue(no, c, [m[3], x], adj, gap=None if ring else 1) for x in (m[1], m[2])]
        if m := F(rf"{N} sits between {N} and {N}, next to both of them\."):
            return [_clue(no, c, [m[1], x], adj, gap=None if ring else 1) for x in (m[2], m[3])]
        if m := F(rf"{N} is an immediate neighbour of {N}\.") or F(rf"{N} and {N} sit next to each other\."):
            return [_clue(no, c, [m[1], m[2]], adj, gap=None if ring else 1)]
        if m := F(rf"{N} and {N} are not neighbours\.") or F(rf"{N} does not sit next to {N}\."):
            return [_clue(no, c, [m[1], m[2]], lambda p, q: not adj(p, q))]
        if (m := F(rf"(?:There (?:is|are) exactly|Exactly) (\w+) (?:people|person) (?:sits? )?between {N} and {N}\.")) and not ring:
            k = num(m[1]) + 1
            return [_clue(no, c, [m[2], m[3]], lambda p, q: abs(p - q) == k, gap=k)]
        if m := F(rf"{N} sits at one of the two ends of the row\.") or F(rf"{N} occupies an end seat\."):
            return [_clue(no, c, [m[1]], lambda p: p in (1, n))]
        if m := F(rf"{N} does not sit at either end of the row\.") or F(rf"{N} is not seated at an end\."):
            return [_clue(no, c, [m[1]], lambda p: p not in (1, n))]
        if m := F(rf"{N} (?:occupies the (\w+) seat|sits (\w+)) from the (left|right) end\."):
            k = num(m[2] or m[3])
            x = k if m[4] == "left" else n + 1 - k
            return [_clue(no, c, [m[1]], lambda p: p == x)]
        if m := F(rf"{N} (?:occupies the seat at the|sits at the extreme) (left|right) end of the row\."):
            x = 1 if m[2] == "left" else n
            return [_clue(no, c, [m[1]], lambda p: p == x)]
        if m := F(rf"{N} sits directly opposite {N}\.") or F(rf"{N} and {N} sit facing each other across the table\."):
            return [_clue(no, c, [m[1], m[2]], lambda p, q: (p - q) % n == n // 2, off=n // 2)]
        raise Unread(c)

    clues = [x for no, c in re.findall(r"^(\d+)\. (.*)$", body, re.M) for x in parse(int(no), c.strip())]
    lab = (lambda p: f"in seat {p + 1}") if ring else (lambda p: f"in seat {p}")
    t = Table([who], range(n) if ring else range(1, n + 1), lab, clues, num=(lambda p: p + 1) if ring else (lambda p: p), mod=n if ring else None)
    if ring:
        _anchored(t, who[0])
    if not t.solve(4):
        raise Unread("not solved")
    at = {a: next(iter(t.dom[a])) + ring for a in who}
    seat = {v: k for k, v in at.items()}
    head = (f"Number the seats 1 to {n} clockwise and put {who[0]} in seat 1. Everyone faces the centre, so left means the next seat clockwise (+) and right means counter-clockwise (-)."
            if ring else f"Number the seats 1 to {n} from the left end. Left means a lower number (-), right a higher number (+).")
    lines = [head] + t.equations() + t.lines + [("Seats: " if ring else "Left to right: ") + ", ".join(f"{i} {seat[i]}" for i in range(1, n + 1)) + "."]
    Q = body.strip().split("\n")[-1]

    def move(a, k, lr):
        o = k if (lr == "left") == ring else -k
        v = at[a] + o
        w = (v - 1) % n + 1 if ring else v
        return w, f"{a} is in seat {at[a]}; {at[a]} {'+' if o > 0 else '-'} {k} = {v}" + (f", {'minus' if v > w else 'plus'} {n} = {w}" if v != w else "")
    if m := re.search(rf"Who sits (\w+) to the (left|right) of {N}\?", Q):
        w, tx = move(m[3], num(m[1]), m[2])
        ans = seat[w]
        lines.append(f"{tx}. Seat {w} is {ans}.")
    elif m := re.search(r"Who sits (\w+) from the (left|right) end\?", Q):
        k = num(m[1])
        w = k if m[2] == "left" else n + 1 - k
        ans = seat[w]
        lines.append((f"{m[1].capitalize()} from the right end: {n} + 1 - {k} = {w}. " if m[2] == "right" else "") + f"Seat {w} is {ans}.")
    elif m := re.search(r"Who sits at the extreme (left|right) end", Q):
        ans = seat[1 if m[1] == "left" else n]
        lines.append(f"The extreme {m[1]} end is seat {1 if m[1] == 'left' else n}: {ans}.")
    elif m := re.search(rf"(?:directly opposite|Who faces) {N}", Q):
        w, tx = move(m[1], n // 2, "left")
        ans = seat[w]
        lines.append(f"{tx}. Seat {w} is {ans}.")
    elif m := re.search(rf"Counting from {N} towards {N}'s (left|right), how many people sit between {N} and {N}\?", Q):
        a, b = m[1], m[5]
        d = (at[b] - at[a]) % n if m[3] == "left" else (at[a] - at[b]) % n
        ans = str(d - 1)
        lines.append(f"{a} is in seat {at[a]} and {b} in seat {at[b]}. Going {'up' if m[3] == 'left' else 'down'} from {at[a]} it takes {d} steps to reach {at[b]}, so {d} - 1 = {d - 1} sit between.")
    elif (m := re.search(rf"How many people sit between {N} and {N}\?", Q)) and not ring:
        d = abs(at[m[1]] - at[m[2]])
        ans = str(d - 1)
        lines.append(f"{m[1]} is in seat {at[m[1]]} and {m[2]} in seat {at[m[2]]}. {max(at[m[1]], at[m[2]])} - {min(at[m[1]], at[m[2]])} = {d}, and {d} - 1 = {d - 1}.")
    else:
        raise Unread(Q)
    return lines, ans


CITY = set("Mumbai Delhi Chennai Kolkata Pune Jaipur Hyderabad Bengaluru Lucknow Kochi Bhopal Indore Nagpur Surat Patna Mysuru Ahmedabad Chandigarh Goa Agra Varanasi".split())


def scheduling(q):
    ls = q.split("\n")
    m = re.search(r"from (\w+) to (\w+)", ls[0])
    D = DAYS[DAYS.index(m[1]):DAYS.index(m[2]) + 1]
    n = len(D)
    groups = [g for g in map(split, re.findall(r"((?:[A-Z][a-z]+(?:, | and )){2,}[A-Z][a-z]+)", ls[0])) if len(g) == n and not set(g) & set(DAYS)]
    kind = {x: k for k, g in enumerate(groups) for x in g}
    if len(groups) < 2 or len(kind) != n * len(groups):
        raise Unread("groups")

    def parse(no, c):
        W = re.findall(r"[A-Z][a-z]+", c)
        it, dy = [w for w in W if w in kind], [D.index(w) for w in W if w in D]
        neg = bool(re.search(r"\bnot\b", c))
        if len(it) == 1 and len(dy) == 1:
            return _clue(no, c, it, lambda p, d=dy[0]: (p == d) != neg)
        if len(it) != 2 or dy:
            raise Unread(c)
        if "immediately after" in c:
            return _clue(no, c, it, lambda p, q: q == p - 1, off=-1)
        if "immediately before" in c:
            return _clue(no, c, it, lambda p, q: q == p + 1, off=1)
        if m := re.search(r"exactly (\w+) days? between", c):
            k = num(m[1]) + 1
            return _clue(no, c, it, lambda p, q: abs(p - q) == k, gap=k)
        if "consecutive days" in c and not neg:
            return _clue(no, c, it, lambda p, q: abs(p - q) == 1, gap=1)
        if re.search("later day than|some time after|later than", c) and not neg:
            return _clue(no, c, it, lambda p, q: p > q)
        if re.search("earlier day than|some time before|earlier than", c) and not neg:
            return _clue(no, c, it, lambda p, q: p < q)
        if re.search("before|after|earlier|later|consecutive|between|same day", c):
            raise Unread(c)
        return _clue(no, c, it, lambda p, q: (p == q) != neg)
    clues = [parse(int(m[1]), m[2]) for m in (re.match(r"(\d+)\. (.*)", x) for x in ls) if m]
    Q = re.split(r" Answer with", ls[-1])[0]
    W = re.findall(r"[A-Z][a-z]+", Q)
    it, dy = [w for w in W if w in kind], [w for w in W if w in D]
    if not it and not dy:
        raise Unread(Q)
    day = bool(re.search(r"^(On which|Which|What) day", Q))
    g = groups[0]
    if not Q.startswith("Who") and not day:
        if len(groups) == 2:
            g = groups[1]
        else:
            city = [x for x in groups[1:] if len(set(x) & CITY) >= 2]
            if len(city) != 1:
                raise Unread("kinds")
            g = city[0] if re.search("city|[Ww]here|centre", Q) else next(x for x in groups[1:] if x is not city[0])
    t = Table(groups, range(n), lambda p: f"on {D[p]}", clues, num=lambda p: p + 1)
    if it:
        t.goal = lambda d: len(d[it[0]]) == 1 and (day or any(d[x] == d[it[0]] for x in g))
    else:
        t.goal = lambda d: any(d[x] == {D.index(dy[0])} for x in g)
    if not t.solve(4):
        raise Unread("not solved")
    lines = ["Days as numbers: " + ", ".join(f"{d} {i}" for i, d in enumerate(D, 1)) + ". Two items of the same kind never share a day."] + t.equations() + t.lines
    d = next(iter(t.dom[it[0]])) if it else D.index(dy[0])
    if day:
        return lines + [f"{it[0]} is on {D[d]}."], D[d]
    ans = next(x for x in g if t.dom[x] == {d})
    lines.append(f"{it[0]} is on {D[d]}, and so is {ans}. The answer is {ans}." if it else f"On {D[d]} it is {ans}.")
    return lines, ans


A = lambda c: ord(c) - 64


def coding(s):
    """'S-3=P' -> 'S19-3=16P', 'C->Z (-3)' -> 'C3->Z26 (-3)', and reversed words are spelled out."""
    def shift(m):
        v = A(m[1]) + int(m[2] + m[3])
        if (v - A(m[4])) % 26:
            return m[0]
        return f"{m[1]}{A(m[1])}{m[2]}{m[3]}={v}" + (f"{'+' if v < 1 else '-'}26={A(m[4])}" if v != A(m[4]) else "") + m[4]
    s = re.sub(r"\b([A-Z])([+-])(\d+)=([A-Z])\b", shift, s)
    s = re.sub(r"(?<![A-Z])([A-Z])->([A-Z])(?![A-Z])", lambda m: f"{m[1]}{A(m[1])}->{m[2]}{A(m[2])}", s)
    spell = lambda w: " ".join(w)
    s = re.sub(r"reversing ([A-Z]{3,}) gives ([A-Z]{3,})\.", lambda m: f"{spell(m[1])} reversed is {spell(m[2])}, so {m[1]} gives {m[2]}.", s)
    s = re.sub(r"(Reverse )([A-Z]{3,}): ([A-Z]{3,})\.", lambda m: f"{m[1]}{m[2]}: {spell(m[2])} -> {spell(m[3])} = {m[3]}.", s)
    s = re.sub(r"\b([A-Z]{3,}) reversed is ([A-Z]{3,})\b", lambda m: f"{spell(m[1])} reversed is {spell(m[2])} = {m[2]}", s)
    return s


def rewrite(r):
    """A clearer solution for one of the organisers' puzzles, or None if this one cannot be rewritten."""
    if r["family"] == "coding":
        return coding(r["solution"])
    try:
        Table.EXPLAIN = True
        lines, ans = {"seating": seating, "scheduling": scheduling}[r["family"]](r["question"])
    except (Unread, Contradiction, KeyError, IndexError):
        return None
    finally:
        Table.EXPLAIN = False
    return "\n".join(lines) + f"\nANSWER: {ans}" if ans == r["answer"] else None
