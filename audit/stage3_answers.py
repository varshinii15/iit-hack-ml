"""Solve the stage 3 puzzles again from the question text alone and compare with the stored answers.

    python audit/stage3_answers.py data/train_stage3.jsonl      (or without a file: makes the puzzles again first)

The solvers below share no code with stage3_types.py."""
import datetime as dt
import json
import math
import re
import sys
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
MONTHS = {m: i for i, m in enumerate("January February March April May June July August September October November December".split(), 1)}
DAY = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
ints = lambda s: [int(x) for x in re.findall(r"\d+", s)]
caps = lambda s: re.findall(r"\b[A-Z]{3,}\b", s)
nth = lambda s: [int(x) for x in re.findall(r"(\d+)(?:st|nd|rd|th)", s)]
dates = lambda s: [dt.date(int(y), MONTHS[m], int(d)) for d, m, y in re.findall(r"(\d+) ([A-Z][a-z]+) (\d{4})", s)]


def number_code(q):
    val = lambda w: sum(map(ord, w)) - 64 * len(w)
    rev = lambda w: sum(91 - ord(c) for c in w)
    given = [(w, int(n)) for w, n in re.findall(r"([A-Z]{3,}) = (\d+)", q)]
    ask = re.search(r"(?:number is|code for) ([A-Z]+)", q)[1]
    out = set()
    for f in (val, rev):
        for m in (1, 2, 3):
            for add in [lambda w, k=k: k for k in range(-9, 10)] + [len, lambda w: -len(w)]:
                if all(m * f(w) + add(w) == n for w, n in given):
                    out.add(m * f(ask) + add(ask))
    return out


def weekday(q):
    d = dates(q)
    if len(d) == 1:
        return {d[0].strftime("%A")}
    known = re.search("|".join(DAY), q)[0]
    first = d[0]
    ask = [x for x in d if x != first][0]
    return {DAY[(DAY.index(known) + (ask - first).days) % 7]}


def month_day(q):
    n, (_, k) = ints(q)[0], nth(q)
    a, b = re.findall("|".join(DAY), q)
    day = [d for d in range(1, n + 1) if DAY[(DAY.index(a) + d - 1) % 7] == b]
    return {day[k - 1]}


def clock(s):
    h, m, ap = re.search(r"(\d+):(\d\d)(?: (am|pm))?", s).groups()
    return (int(h) % 12 + 12 * (ap == "pm") if ap else int(h)) * 60 + int(m)


def clock_time(q):
    t = [clock(x) for x in re.findall(r"\d+:\d\d(?: [ap]m)?", q)]
    spans = []
    for h, m in re.findall(r"(?:(\d+) hours?)?\s?(?:(\d+) minutes)?", q):
        if h or m:
            spans.append(int(h or 0) * 60 + int(m or 0))
    if "wall clock" in q:
        g = int(re.search(r"(?:gains|loses) (\d+)", q)[1]) * (1 if "gains" in q else -1)
        e = t[1] - t[0]
        a = t[0] + (e * (60 + g) / 60 if "correct time is" in q else e * 60 / (60 + g))
        assert a == int(a)
    else:
        a = t[0] + sum(spans) * (-1 if re.search("lands|reaches home", q) else 1)
    a = int(a) % 1440
    return {f"{a // 60:02d}:{a % 60:02d}"}


def interleave(q):
    a, b = caps(q)[:2]
    return {"".join(sum(zip(a, b), ()))}


def every_other(q):
    w = caps(q)[0]
    return {"".join(c for i, c in enumerate(w) if (i % 2 == 0) == ("odd places" in q))}


def cut_places(q):
    w = list(caps(q)[0])
    for p in sorted(nth(q), reverse=True):
        w.pop(p - 1)
    return {"".join(w)}


def drop_repeats(q):
    w = caps(q)[0]
    return {"".join(c for i, c in enumerate(w) if w.index(c) == i)}


common_letters = lambda q: {len(set(caps(q)[0]) & set(caps(q)[1]))}
pick_letters = lambda q: {"".join(w[nth(q)[0] - 1] for w in caps(q))}
place_code = lambda q: {"".join(caps(q)[0][int(i) - 1] for i in re.search(r"does ([\d-]+) say", q)[1].split("-"))}


def swap_letter(q):
    w = caps(q)[0]
    return {w.translate({ord(old): new for new, old in re.findall(r"([A-Z]) wherever there is ([A-Z])", q)})}


binary = lambda q: {int(re.search(r"number ([01]+) to", q)[1], 2)} if "Convert" in q else {bin(ints(q)[0])[2:]}


def roman(q):
    val = dict(I=1, V=5, X=10, L=50, C=100, D=500)
    num = lambda s: sum(-val[c] if i + 1 < len(s) and val[c] < val[s[i + 1]] else val[c] for i, c in enumerate(s))
    if "What number" in q:
        return {num(re.search(r"numeral ([IVXLCD]+)", q)[1])}
    n = ints(q)[0]
    tens = ["", "X", "XX", "XXX", "XL", "L", "LX", "LXX", "LXXX", "XC"]
    ones = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
    return {"C" * (n // 100) + tens[n // 10 % 10] + ones[n % 10]}


def switches(q):
    v = {"switch " + c: s == "on" for c, s in re.findall(r"[Ss]witch ([A-D]) is (on|off)", q.split(". ")[0])}
    for i, how, a, b in re.findall(r"Lamp (\d) is on only when (both|at least one of|exactly one of) (switch [A-D]|lamp \d) and (switch [A-D])", q):
        n = v[a] + v[b]
        v["lamp " + i] = n == 2 if how == "both" else n >= 1 if how[0] == "a" else n == 1
    return {"on" if v["lamp " + re.search(r"Is lamp (\d)", q)[1]] else "off"}


handshakes = lambda q: {math.comb(ints(q)[0], 2) * (2 if "league" in q else 1)}


def tank(q):
    cap, v, i, o, t = ints(q)
    for _ in range(t):
        v = min(cap, v + i - o)
    return {v}


def votes(q):
    more, fewer, a = ints(q)
    return {a + (a + more) + (a + more - fewer)}


FN = {k: v for k, v in list(globals().items()) if k in ("number_code weekday month_day clock_time interleave every_other cut_places drop_repeats common_letters "
      "pick_letters place_code swap_letter binary roman switches handshakes tank votes").split()}


def check(r):
    from official_scorer import extract_answer, normalize_answer as N
    t, a = r["answer_type"], None
    a = N(r["answer"], t)
    try:
        got = {N(str(x), t) for x in FN[r["family"]](r["question"])}
    except Exception as e:
        return f"unread {type(e).__name__} {r['family']}: {r['question'][:200]}"
    if got != {a}:
        return f"WRONG {r['family']} {got} stored {a}: {r['question'][:300]}"
    if r.get("voice") != "own" and N(extract_answer(r["solution"]), t) != a:
        return "WRONG last line of the solution, " + r["family"]
    # Every plain sum a + b = c and a - b = c that is written in the solution.
    for x, o, y, z in re.findall(r"(?<![\d.x/+=-])(?<![x/+=-] )(\d+) ?([+-]) ?(\d+) ?= ?(-?\d+)(?![\d./])", r["solution"]):
        if (int(x) + int(y) if o == "+" else int(x) - int(y)) != int(z):
            return f"WRONG sum {x}{o}{y}={z} in {r['family']}"
    for x, y, z in re.findall(r"(?<![\d.x/+-])(\d+) ?x ?(\d+) ?= ?(\d+)(?![\d./])", r["solution"]):
        if int(x) * int(y) != int(z):
            return f"WRONG product {x}x{y}={z} in {r['family']}"
    return "ok"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
        rows = [r for r in rows if r["source"] == "stage3"]
    else:
        from stage3_data import own
        from stage3_types import LETTERS, OTHER
        jobs = [("number_code", 2600, [1, 2, 3, 3], "s3"), ("weekday", 2600, [2, 3, 3, 4], "s3"), ("month_day", 300, [1], "s3"), ("clock_time", 1200, [1], "s3")]
        jobs += [(f, 300, [1, 2, 3, 4], "s3") for f in LETTERS] + [(f, 220, [1, 2, 3, 4], "s3") for f in OTHER]
        rows = [r for j in jobs for r in own(j)]
    res = Counter(check(r) for r in rows)
    print(len(rows), "puzzles", dict(Counter(r["family"] for r in rows)))
    for k, n in res.most_common(12):
        print(n, k)
    assert set(res) == {"ok"}, "wrong or unread puzzles found"
