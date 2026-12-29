"""Solves the eight puzzle types of puzzles/more.py from the question text alone."""
import re

I = lambda s: [int(x) for x in re.findall(r"-?\d+", s)]
AB = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def letter_pick(q):
    m = re.search(r"the (\d+)\w\w letter from the (left|right) of the word (\w+)\. Which letter comes (\d+) places? (after|before)", q)
    w = m[3] if m[2] == "left" else m[3][::-1]
    return AB[AB.index(w[int(m[1]) - 1]) + int(m[4]) * (1 if m[5] == "after" else -1)]


def letter_sort(q):
    w = re.search(r"word (\w+)", q)[1]
    s = sorted(w)
    m = re.search(r"then (\d+)\w\w from the left", q)
    return s[int(m[1]) - 1] if m else sum(s[i] == w[i] for i in range(len(w)))


def letter_steps(q):
    m = re.search(r"word (\w+), every vowel is replaced by the letter (\d) places? after it and every consonant by the letter (\d) places? before", q)
    return "".join(AB[(AB.index(c) + (int(m[2]) if c in "AEIOU" else -int(m[3]))) % 26] for c in m[1])


def robot_grid(q):
    p = [int(x) for x in re.search(r"point \((\d+), (\d+)\)", q).groups()]
    for k, d in re.findall(r"(\d+) (right|left|up|down)", q):
        p[d in ("up", "down")] += int(k) * (1 if d in ("right", "up") else -1)
    return p["xy".index(re.search(r"its ([xy]) value", q)[1])]


def fence_posts(q):
    L, g = I(q)[:2]
    if "both ends" in q:
        return len(range(0, L + 1, g))
    return len(range(0, L, g))


def if_then(q):
    E = re.findall(r"If (\w+) comes, then (\w+) comes", q)
    k, no = re.search(r"\. (\w+) (comes|does not come)\. Does", q).groups()
    t = re.search(r"Does (\w+) come\?", q)[1]
    V = sorted({x for e in E for x in e})
    res = set()
    for b in range(2 ** len(V)):
        v = {x: b >> i & 1 for i, x in enumerate(V)}
        if v[k] == (no == "comes") and all(v[y] >= v[x] for x, y in E):
            res.add(v[t])
    return "unknown" if len(res) == 2 else "yes" if res == {1} else "no"


def magic_square(q):
    m = [r.split() for r in re.search(r"rows are: (.*?)\. Which", q)[1].split("; ")]
    S = next(sum(map(int, r)) for r in m if "?" not in r)
    x = next(S - sum(int(v) for v in r if v != "?") for r in m if "?" in r)
    m = [[x if v == "?" else int(v) for v in r] for r in m]
    assert all(sum(r) == S for r in m) and all(sum(c) == S for c in zip(*m)) and m[0][0] + m[1][1] + m[2][2] == S == m[0][2] + m[1][1] + m[2][0]
    return x


def pages(q):
    return sum(len(str(i)) for i in range(1, int(re.search(r"from 1 to (\d+)", q)[1]) + 1))


FN = {f.__name__: f for f in (letter_pick, letter_sort, letter_steps, robot_grid, fence_posts, if_then, magic_square, pages)}
