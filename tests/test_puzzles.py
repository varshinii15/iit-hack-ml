"""Checks that do not trust the generators.

1. For many types a separate solver reads ONLY the question text and must reach the same answer.
2. Every arithmetic statement 'a op b = c' in every written solution is recomputed.
3. The official answer format accepts every answer."""
import datetime as dt
import itertools
import os
import random
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from official_scorer import extract_answer, normalize_answer  # noqa: E402
from puzzles.harder import STEP, _Family  # noqa: E402
from puzzles.placement import DAYS  # noqa: E402
from puzzles.registry import HARD, NEW  # noqa: E402

I = lambda s: [int(x) for x in re.findall(r"\d+", s)]


def line_solver(q):
    m = re.search(r"people, (.*?), sit in|runners, (.*?), took|^(.*?) live in", q)
    who = re.split(r", | and ", next(g for g in m.groups() if g))
    n = len(who)
    clues = [re.sub(r"^\d+\. ", "", l) for l in q.splitlines() if re.match(r"\d+\. ", l)]
    ask = q.splitlines()[-1]
    P = [
        (r"(\w+) (?:sits|lives on floor|finished) (\d+)(?:\w+ from the left end)?(?:st|nd|rd|th)?\.$", lambda p, a, k: p[a] == int(k)),
        (r"(\w+) (?:is not|does not live on floor|did not finish) (\d+).*\.$", lambda p, a, k: p[a] != int(k)),
        (r"(\w+) (?:occupies one of the two end|lives on either|finished either).*", lambda p, a: p[a] in (1, n)),
        (r"(\w+) (?:does not sit at either|lives on neither|was neither).*", lambda p, a: 1 < p[a] < n),
        (r"(\w+) (?:is seated immediately to the left of|lives on the floor just below) (\w+)\.", lambda p, a, b: p[b] - p[a] == 1),
        (r"(\w+) (?:sits just to the right of|lives immediately above|finished immediately after) (\w+)\.", lambda p, a, b: p[a] - p[b] == 1),
        (r"(\w+) (?:sits somewhere to the left of|lives somewhere below|finished ahead of) (\w+)\.", lambda p, a, b: p[a] < p[b]),
        (r"(\w+) (?:lives on a higher floor than|was slower than) (\w+)\.", lambda p, a, b: p[a] > p[b]),
        (r"(\w+) and (\w+) (?:are not next|do not live on adjacent|did not finish in consecutive).*", lambda p, a, b: abs(p[a] - p[b]) != 1),
        (r"(\w+) (?:sits (\d+)\w\w to the right of|lives (\d+) floors? above|finished (\d+) places behind) (\w+)\.", None),
        (r"(?:There (?:is|are) )?[Ee]xactly (one person|\d+) ?(?:people|person|floors?|runners?)?(?: finished)? between (?:those of )?(\w+) and (\w+)\.", None)]
    tests = []
    for c in clues:
        c = c.replace("There is exactly", "exactly").replace("There are exactly", "exactly")
        for k, (pat, fn) in enumerate(P):
            m = re.fullmatch(pat, c)
            if m:
                g = m.groups()
                if k == 9:
                    tests.append(lambda p, a=g[0], b=g[4], d=int(g[1] or g[2] or g[3]): p[a] - p[b] == d)
                elif k == 10:
                    tests.append(lambda p, a=g[1], b=g[2], d=1 if "one" in g[0] else int(g[0]): abs(p[a] - p[b]) == d + 1)
                else:
                    tests.append(lambda p, fn=fn, g=g: fn(p, *g))
                break
        else:
            raise ValueError("clue not understood: " + c)
    out = set()
    for perm in itertools.permutations(range(1, n + 1)):
        p = dict(zip(who, perm))
        if all(t(p) for t in tests):
            inv = {v: k for k, v in p.items()}
            if "between" in ask:
                a, b = re.search(r"between (\w+) and (\w+)", ask).groups()
                out.add(str(abs(p[a] - p[b]) - 1))
            elif ask.startswith("Who"):
                out.add(inv[I(ask)[0]])
            else:
                out.add(str(p[next(w for w in who if re.search(rf"\b{w}\b", ask))]))
    return out


def circle_solver(q):
    who = re.split(r", | and ", re.search(r"friends, (.*?), sit evenly", q).group(1))
    n, s = len(who), (-1 if "away from the centre" in q else 1)
    clues = [re.sub(r"^\d+\. ", "", l) for l in q.splitlines() if re.match(r"\d+\. ", l)]
    ask = q.splitlines()[-1]

    def left(p, a, b):  # how many places b is to the left of a; seats run clockwise
        return (s * (p[b] - p[a])) % n

    def rel(c):
        m = re.fullmatch(r"(\w+) sits (immediately|\d+\w\w) to the (left|right) of (\w+)\.", c)
        if m:
            k = 1 if m[2] == "immediately" else I(m[2])[0]
            return lambda p: left(p, m[4], m[1]) == (k if m[3] == "left" else n - k)
        m = re.fullmatch(r"(\w+) sits directly opposite (\w+)\.", c)
        if m:
            return lambda p: left(p, m[1], m[2]) * 2 == n
        m = re.fullmatch(r"(\w+) and (\w+) are (not|immediate) neighbours\.", c)
        return lambda p: (left(p, m[1], m[2]) in (1, n - 1)) == (m[3] == "immediate")
    T = [rel(c) for c in clues]
    m = re.search(r"Who sits (immediately|\d+\w\w) to the (left|right) of (\w+)\?", ask)
    k = 1 if m[1] == "immediately" else I(m[1])[0]
    out = set()
    for perm in itertools.permutations(range(1, n)):
        p = dict(zip(who, (0,) + perm))
        if all(t(p) for t in T):
            out |= {w for w in who if left(p, m[3], w) == (k if m[2] == "left" else n - k) % n}
    return out


def dice_solver(q):
    if "standard die" in q:
        t = I(q.split("show")[1].split("on top")[0])
        return {str(7 * len(t) - sum(t))}
    a, b = I(q.split("visible faces are")[1].split(".")[0]), I(q.split("they are")[1].split(".")[0])
    x = int(re.search(r"opposite (\d)", q)[1])
    out = set()
    for p in itertools.permutations(range(1, 7)):
        o = {p[i]: p[i ^ 1] for i in range(6)}
        if all(o[u] != v for s in (a, b) for u in s for v in s):
            out.add(str(o[x]))
    return out


def shuffle_solver(q):
    h = {w: i for w, i in re.findall(r"(\w+) has the (\w+)", q.split("Then these")[0])}
    for a, b in re.findall(r"\) (\w+) and (\w+) swap", q):
        h[a], h[b] = h[b], h[a]
    m = re.search(r"Who has the (\w+)", q)
    return {next(w for w in h if h[w] == m[1])} if m else {h[re.search(r"What does (\w+) have", q)[1]]}


def route_solver(q):
    E = [(a, b, int(w)) for a, b, w in re.findall(r"([A-Z])-([A-Z]) (\d+)", q)]
    V = {x for e in E for x in e[:2]}
    D = {(a, b): 0 if a == b else 10 ** 6 for a in V for b in V}
    for a, b, w in E:
        D[a, b] = D[b, a] = min(w, D[a, b])
    for k in V:
        for a in V:
            for b in V:
                D[a, b] = min(D[a, b], D[a, k] + D[k, b])
    a, b = re.search(r"from ([A-Z]) to ([A-Z])\?", q).groups()
    return {str(D[a, b])}


def plan_solver(q):
    T = {t: (int(d), re.findall(r"\b[A-Z]\b", w)) for t, d, w in re.findall(r"Task ([A-Z]): (\d+) days?, waits for (.*?)\.", q)}
    end = lambda t: T[t][0] + max([end(x) for x in T[t][1]] or [0])
    return {str(max(map(end, T)))}


def syllogism_solver(q):
    st = re.findall(r"^\d+\. (All|No|Some) (\w+) are (\w+)\.", q, re.M)
    k, a, no, b = re.search(r"Conclusion: (All|No|Some) (\w+) are (not )?(\w+)\.", q).groups()
    G = sorted({x for s in st for x in s[1:]} | {a, b})
    types = [dict(zip(G, t)) for t in itertools.product([0, 1], repeat=len(G))]
    ok = lambda S, k, a, b, no=None: (all(t[b] for t in S if t[a]) if k == "All" else not any(t[a] and t[b] for t in S) if k == "No" else any(t[a] and (not t[b] if no else t[b]) for t in S))
    # populations: the conclusion follows when no population keeps the statements and breaks it
    allowed = [t for t in types if all(k2 == "Some" or ok([t], k2, x, y) for k2, x, y in st)]
    if k != "Some":
        return {"No" if any(not ok([t], k, a, b) for t in allowed) else "Yes"}
    S = [t for t in allowed if not ok([t], "Some", a, b, no)]  # the largest population that breaks the conclusion
    holds = all(any(t[g] for t in S) for g in G) and all(ok(S, *s) for s in st)
    return {"No" if holds else "Yes"}


def truth_solver(q):
    st = re.findall(r'^(\w+) says: "(.*)\."$', q, re.M)
    who = [w for w, _ in st]
    out = set()
    for t in itertools.product([True, False], repeat=len(who)):
        v = dict(zip(who, t))

        def val(w, s):
            m = re.match(r"(\w+) is a liar", s)
            if m: return not v[m[1]]
            m = re.match(r"(\w+) always tells", s)
            if m: return v[m[1]]
            m = re.match(r"(\w+) and I are", s)
            if m: return v[m[1]] == v[w]
            return sum(not x for x in t) == I(s)[0]
        if all(val(w, s) == v[w] for w, s in st):
            m = re.search(r"What is (\w+)\?", q)
            out.add(("truth-teller" if v[m[1]] else "liar") if m else str(sum(t)))
    return out


def blood_solver(q):
    """Search every way to place the named people in a big family tree; the asked relation must always be the same."""
    st = re.findall(r"(\w+) is the (\w+) of (\w+)\.", q)
    a, b = re.search(r"How is (\w+) related to (\w+)\?", q).groups()
    f = _Family()
    n = len(f.sex)
    near = {}
    for y in range(n):
        for x in range(n):
            w = f.rel(x, y) if x != y else None
            if w in STEP:
                near.setdefault((y, w), []).append(x)
    nxt = {y: (x, w) for x, w, y in st}
    chain = [b]
    while chain[-1] in nxt:
        chain.append(nxt[chain[-1]][0])
    assert chain[-1] == a
    out = set()
    for s in random.Random(0).sample(range(n), min(n, 60)):
        fr = [(s,)]
        for c in chain[:-1]:
            fr = [p + (x,) for p in fr for x in near.get((p[-1], nxt[c][1]), []) if x not in p][:4000]
        out |= {f.rel(p[-1], s) for p in fr}
    return out


def calendar_solver(q):
    mon = "January February March April May June July August September October November December".split()
    m = re.search(r"If today is a (\w+), .* (\d+) days( ago)?\?", q)
    if m:
        return {DAYS[(DAYS.index(m[1]) + (-1 if m[3] else 1) * int(m[2])) % 7]}
    if "Gregorian" in q:
        ds = [dt.date(int(y), mon.index(mm) + 1, int(d)) for d, mm, y in re.findall(r"(\d+) ([A-Z]\w+) (\d{4})", q)]
        assert DAYS[ds[0].weekday()] in q.split(".")[0]
        return {DAYS[ds[1].weekday()]}
    m = re.search(r"If (.*?) (?:was|will be) a (\w+), .* (\d+) days from today", q)
    if m:
        k = {"the day before yesterday": -2, "yesterday": -1, "tomorrow": 1, "the day after tomorrow": 2}[m[1]]
        return {DAYS[(DAYS.index(m[2]) - k + int(m[3])) % 7]}
    if "Two clocks" in q:
        x = I(q.split("One gains")[1])
        return {str((x[0] + x[1]) * x[2])}
    t = dt.datetime(2000, 1, 1, *I(re.search(r"\d\d:\d\d", q)[0]))
    for h, mi in re.findall(r"for (?:(\d+) h )?(\d+) min", q):
        t += dt.timedelta(hours=int(h or 0), minutes=int(mi))
    return {t.strftime("%H:%M")}


def direction_solver(q):
    C = ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"]
    if "degrees" in q:
        h = C.index(re.search(r"is facing ([\w-]+)", q)[1])
        for d, w in re.findall(r"(\d+) degrees (clockwise|anticlockwise)", q):
            h += int(d) // 45 * (1 if w == "clockwise" else -1)
        return {C[h % 8]}
    m = re.search(r"walks (\d+) km towards the (\w+)", q)
    v = {"North": 1j, "South": -1j, "East": 1, "West": -1}[m[2]]
    z = v * int(m[1])
    for t, d in re.findall(r"turns (left|right|around) and walks (\d+)", q):
        v *= {"left": 1j, "right": -1j, "around": -1}[t]
        z += v * int(d)
    if "How far" in q:
        return {str(round(abs(z)))}
    if "is the starting point from" in q:
        z = -z
    ns, ew = "North" if z.imag > 0 else "South" if z.imag < 0 else "", "East" if z.real > 0 else "West" if z.real < 0 else ""
    return {"-".join(x for x in (ns, ew) if x)}


def machine_solver(q):
    a = I(q.split("Input:")[1].split("\n")[0])
    big = "largest to smallest" in q
    seq = []
    for i in range(len(a)):
        v = (max if big else min)(a[i:])
        if a[i] != v:
            a = a[:i] + [v] + [x for x in a[i:] if x != v]
            seq.append(a)
    if "How many steps" in q:
        return {str(len(seq))}
    p, k = I(q.split("Which number")[1])[:2]
    s = seq[k - 1]
    return {str(s[p - 1] if "from the left end after" in q else s[-p])}


SOLVERS = {"floors": line_solver, "race": line_solver, "seating": lambda q: circle_solver(q) if "circular" in q else line_solver(q),
           "dice": dice_solver, "shuffle_track": shuffle_solver, "shortest_route": route_solver, "project_plan": plan_solver,
           "syllogism": syllogism_solver, "truth_tellers": truth_solver, "blood": blood_solver, "calendar": calendar_solver,
           "direction": direction_solver, "machine_steps": machine_solver}

NUM = r"-?\d+(?:\.\d+)?"
EXPR = re.compile(rf"(?<![\w./^)-])((?:\(?{NUM}\)?(?: [-+x/] |\^))+\(?{NUM}\)?) = ({NUM})(?![\w/]| [-+x/])")


def check_sums(sol):
    bad = 0
    for e, v in EXPR.findall(sol):
        if e.count("(") != e.count(")"):
            continue
        py = re.sub(rf"({NUM})", r"F('\1')", e.replace("x", "*").replace("^", "**"))
        if abs(eval(py) - F(v)) > F(6, 1000):
            print("   wrong sum:", e, "=", v)
            bad += 1
    return bad


def main(n=40):
    fails = 0
    for fam, gen in {**NEW, **HARD}.items():
        k = 6 if fam in ("matching", "scheduling") else 15 if fam in ("floors", "race", "seating", "blood") else n * 5
        checked = 0
        for lv in range(1, 6):
            for i in range(k):
                r = gen(random.Random(f"test-{fam}-{lv}-{i}"), lv)
                a = normalize_answer(extract_answer(r["solution"]), r["answer_type"])
                assert a and a == normalize_answer(r["answer"], r["answer_type"]), (fam, r)
                assert len(r["solution"]) < 2500, fam
                fails += check_sums(r["solution"])
                if fam in SOLVERS:
                    got = {normalize_answer(x, r["answer_type"]) if x else None for x in SOLVERS[fam](r["question"])}
                    checked += 1
                    if got != {a}:
                        fails += 1
                        print("MISMATCH", fam, lv, got, a, "\n", r["question"], "\n", r["solution"])
        print(f"{fam:18s} ok" + (f"  ({checked} solved again from the text alone)" if checked else ""))
    print("FAILURES:", fails)
    return fails


if __name__ == "__main__":
    sys.exit(bool(main()))
