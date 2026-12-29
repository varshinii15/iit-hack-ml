"""Puzzle types that do not occur in the provided data. Each function solves its puzzle and explains the solution."""
import heapq
import itertools
import math
from fractions import Fraction as F

from .common import names, join, pack, fmt, ordinal, hhmm


# ---------- deduction ----------
def truth_tellers(rng, level):
    n = min(4, 2 + (level + 1) // 2)
    while True:
        who = names(rng, n)
        st = []
        for i in range(n):
            j = rng.choice([x for x in range(n) if x != i])
            k = rng.randrange(4)
            if k == 0:
                st.append((f"{who[j]} is a liar", lambda t, j=j: not t[j]))
            elif k == 1:
                st.append((f"{who[j]} always tells the truth", lambda t, j=j: t[j]))
            elif k == 2:
                st.append((f"{who[j]} and I are of the same type", lambda t, i=i, j=j: t[i] == t[j]))
            else:
                c = rng.randint(1, n - 1)
                st.append((f"exactly {c} of us {'is a liar' if c == 1 else 'are liars'}", lambda t, c=c: t.count(False) == c))
        ok = [t for t in itertools.product([True, False], repeat=n) if all(st[i][1](t) == t[i] for i in range(n))]
        if len(ok) == 1:
            break
    sol = ok[0]
    word = lambda b: "truth-teller" if b else "liar"
    lines = ["A truth-teller's statement must be true and a liar's statement must be false. Try every combination (T = truth-teller, L = liar)."]
    for t in itertools.product([True, False], repeat=n):
        tag = ", ".join(f"{w}={'T' if b else 'L'}" for w, b in zip(who, t))
        bad = next((i for i in range(n) if st[i][1](t) != t[i]), None)
        if bad is None:
            lines.append(f"{tag}: every statement fits.")
            if n > 3:  # keep long searches short; the puzzle has one solution
                break
        else:
            lines.append(f"{tag}: {who[bad]}'s statement would be {'true' if st[bad][1](t) else 'false'}, but {who[bad]} is a {word(t[bad])}. Impossible.")
    q = f"On an island every person is either a truth-teller, who always tells the truth, or a liar, who always lies. You meet {join(who)}.\n" + "\n".join(f'{w} says: "{s[0]}."'.replace(' says: "' + s[0][0], ' says: "' + s[0][0].upper()) for w, s in zip(who, st))
    if rng.random() < .5:
        lines.append(f"So there {'is' if sol.count(True) == 1 else 'are'} {sol.count(True)} truth-teller(s).")
        return pack(rng, q + "\nHow many of them are truth-tellers?", sol.count(True), "integer", lines)
    i = rng.randrange(n)
    lines.append(f"So {who[i]} is a {word(sol[i])}.")
    return pack(rng, q + f"\nWhat is {who[i]}? Answer 'truth-teller' or 'liar'.", word(sol[i]), "word", lines)


def culprit(rng, level):
    n = min(5, 3 + level // 2)
    while True:
        who = names(rng, n)
        want = rng.choice([1, n - 1])
        st = []
        for i in range(n):
            j = rng.choice([x for x in range(n) if x != i])
            st.append(rng.choice([("I did not do it", lambda c, i=i: c != i), (f"{who[j]} did it", lambda c, j=j: c == j),
                                  (f"{who[j]} did not do it", lambda c, j=j: c != j)]))
        ok = [c for c in range(n) if sum(s[1](c) for s in st) == want]
        if len(ok) == 1:
            break
    item = rng.choice(["ate the last sweet", "broke the window", "hid the remote", "left the gate open"])
    lines = [f"Test each person as the one who {item} and count the true statements; we need exactly {want}."]
    for c in range(n):
        v = [s[1](c) for s in st]
        lines.append(f"If {who[c]}: " + ", ".join(f"{w} {'true' if x else 'false'}" for w, x in zip(who, v)) + f" -> {sum(v)} true" + (". This fits." if sum(v) == want else "."))
    q = f"Exactly one of {join(who)} {item}. They say:\n" + "\n".join(f'{w}: "{s[0]}."' for w, s in zip(who, st))
    q += f"\nExactly {want} of these statements {'is' if want == 1 else 'are'} true. Who {item}?"
    return pack(rng, q, who[ok[0]], "name", lines)


THINGS = ["poets", "singers", "doctors", "painters", "farmers", "pilots", "dancers", "swimmers", "bakers", "teachers", "gamers", "cyclists"]


def syllogism(rng, level):
    n = min(5, 3 + level // 2)
    while True:
        T = rng.sample(THINGS, n)
        worlds = list(itertools.product([0, 1], repeat=n))
        # a chain of premises; 'All' links are frequent so that real chains form
        prem = []
        for i in range(n - 1):
            k = rng.choices(["all", "no", "some"], [6, 2, 2])[0]
            a, b = (i, i + 1) if rng.random() < .8 else (i + 1, i)
            prem.append((k, a, b))
        kc = rng.choice(["all", "no", "some", "somenot"])
        a, b = rng.sample([0, n - 1] if rng.random() < .6 else range(n), 2)
        if any((kc, a, b) == p or (kc in ("no", "some") and (kc, b, a) == p) for p in prem):
            continue
        yes, why = _entails(n, prem, (kc, a, b), T)
        if not why:  # the statements contradict each other
            continue
        if yes and rng.random() < .5 or not yes and rng.random() < .35:
            break
    say = lambda p: {"all": f"All {T[p[1]]} are {T[p[2]]}", "no": f"No {T[p[1]]} are {T[p[2]]}", "some": f"Some {T[p[1]]} are {T[p[2]]}", "somenot": f"Some {T[p[1]]} are not {T[p[2]]}"}[p[0]]
    order = prem[:]
    rng.shuffle(order)
    q = "Statements:\n" + "\n".join(f"{i}. {say(p)}." for i, p in enumerate(order, 1))
    q += f"\nConclusion: {say((kc, a, b))}.\nEach group has at least one member. Does the conclusion definitely follow from the statements? Answer Yes or No."
    return pack(rng, q, "Yes" if yes else "No", "word", why + [f"So the conclusion {'definitely follows' if yes else 'does not have to be true'}."])


def _entails(n, prem, concl, T):
    """Decide by types of person: a premise removes types, 'some' and non-empty groups demand one."""
    types = [t for t in itertools.product([0, 1], repeat=n) if not any((k == "all" and t[a] and not t[b]) or (k == "no" and t[a] and t[b]) for k, a, b in prem)]
    need = [lambda t, g=g: t[g] for g in range(n)] + [lambda t, a=a, b=b: t[a] and t[b] for k, a, b in prem if k == "some"]
    needsets = [[t for t in types if f(t)] for f in need]
    if any(not s for s in needsets):
        return False, []
    kc, a, b = concl
    desc = lambda t: "someone who is one of the " + join([T[i] for i in range(n) if t[i]]) + (" but not of the " + join([T[i] for i in range(n) if not t[i]], "or") if not all(t) else "")
    if kc in ("all", "no"):
        viol = [t for t in types if t[a] and (not t[b] if kc == "all" else t[b])]
        if viol:
            t = min(viol, key=sum)
            return False, [f"Look for a counterexample: {desc(t)}.", "This person breaks none of the statements, but breaks the conclusion."]
        return True, _proof(n, prem, T, a, b, kc)
    good = lambda t: t[a] and (t[b] if kc == "some" else not t[b])
    for f, s, g in zip(need, needsets, range(len(need))):
        if all(good(t) for t in s):
            base = f"one of the {T[g]}" if g < n else "someone in both groups of the 'Some' statement"
            src = [p for p in prem if p[0] == "some"]
            if g >= n:
                base = f"someone who is one of the {T[src[g-n][1]]} and the {T[src[g-n][2]]}"
            sure = [T[i] for i in range(n) if all(t[i] for t in s)]
            never = [T[i] for i in range(n) if not any(t[i] for t in s)]
            return True, [f"Take {base}; such a person exists.", f"Following the statements, this person must also be among the {join(sure)}" + (f", and cannot be among the {join(never, 'or')}." if never else "."),
                          f"This person is an example of what the conclusion claims."]
    # some requirement can always be met without satisfying the conclusion
    picks = [next(t for t in s if not good(t)) for s in needsets]
    t = next((t for t in picks if t[a]), picks[0])
    return False, ["Look for a case where the statements hold but the conclusion fails.", f"One of the {T[a]} may well be {desc(t)}.", "Nothing in the statements forces a person who would make the conclusion true."]


def _proof(n, prem, T, a, b, kc):
    def up(s):
        seen, path = {s}, [s]
        ch = True
        while ch:
            ch = False
            for k, x, y in prem:
                if k == "all" and x in seen and y not in seen:
                    seen.add(y); path.append(y); ch = True
        return path
    out = [f"Start with any of the {T[a]}. By the 'All' statements they belong to: {join([T[i] for i in up(a)])}."]
    if kc == "all":
        return out + [f"This includes the {T[b]}."]
    out.append(f"Any of the {T[b]} belong to: {join([T[i] for i in up(b)])}.")
    for k, x, y in prem:
        if k == "no" and ((x in up(a) and y in up(b)) or (y in up(a) and x in up(b))):
            out.append(f"But no {T[x]} are {T[y]}, so nobody can be in both.")
            break
    return out


def inequality(rng, level):
    n = min(7, 4 + level // 2)
    L = rng.sample("ABCDEFGHJKLMNPQRSTUVW", n)
    ops = [rng.choice([">", ">", "≥", "="]) for _ in range(n - 1)]
    if rng.random() < .35:  # a turn in the chain breaks some links
        c = rng.randrange(1, n - 1)
        ops = ops[:c] + ["<" if o == ">" else "≤" if o == "≥" else "=" for o in ops[c:]]
    chain = L[0] + "".join(f" {o} {x}" for o, x in zip(ops, L[1:]))
    i, j = sorted(rng.sample(range(n), 2)) if rng.random() < .3 else (0 if rng.random() < .5 else rng.randrange(n - 2), n - 1 - rng.randrange(1 if n < 5 else 2))
    if j - i < 2:
        i, j = 0, n - 1
    seg = ops[i:j]
    down, up = all(o in ">≥=" for o in seg), all(o in "<≤=" for o in seg)
    if down and up:
        rel = "="
    elif down:
        rel = ">" if ">" in seg else "≥"
    elif up:
        rel = "<" if "<" in seg else "≤"
    else:
        rel = None
    c = rng.choice([">", "<", "≥", "=", rel or ">", rel or "≥"])
    true = rel is not None and (c == rel or (rel in "><" and c == {">": "≥", "<": "≤"}[rel]) or (rel == "=" and c in "≥≤"))
    lines = [f"Between {L[i]} and {L[j]} the chain reads: {L[i]}" + "".join(f" {o} {x}" for o, x in zip(seg, L[i+1:j+1])) + "."]
    lines.append(f"The signs point in both directions, so {L[i]} and {L[j]} cannot be compared." if rel is None else f"All signs point the same way{', at least one is strict' if rel in '><' else ', and none is strict' if rel in '≥≤' else ' and are equalities'}, so {L[i]} {rel} {L[j]} is what is certain.")
    lines.append(f"'{L[i]} {c} {L[j]}' is {'therefore definitely true' if true else 'not guaranteed'}.")
    return pack(rng, f"Given: {chain}. Is the statement '{L[i]} {c} {L[j]}' definitely true? Answer Yes or No.", "Yes" if true else "No", "word", lines)


# ---------- tracking and procedures ----------
def shuffle_track(rng, level):
    n, m = min(5, 3 + level // 2), 2 + 2 * level
    who = names(rng, n)
    kind = rng.choice([("ball", ["red", "blue", "green", "yellow", "white"]), ("gift", ["pen", "mug", "clock", "scarf", "lamp"])])
    items = rng.sample(kind[1], n)
    h = dict(zip(who, items))
    lab = lambda x: f"the {x} ball" if kind[0] == "ball" else f"the {x}"
    q = "At the start " + join([f"{w} has {lab(h[w])}" for w in who]) + ". Then these swaps happen, in order: "
    lines, sw = ["Start: " + ", ".join(f"{w}={h[w]}" for w in who) + "."], []
    for k in range(1, m + 1):
        a, b = rng.sample(who, 2)
        sw.append(f"({k}) {a} and {b} swap")
        h[a], h[b] = h[b], h[a]
        lines.append(f"Swap {k} ({a}, {b}): " + ", ".join(f"{w}={h[w]}" for w in who) + ".")
    w = rng.choice(who)
    if rng.random() < .5:
        return pack(rng, q + "; ".join(sw) + f". Who has {lab(h[w])} at the end?", w, "name", lines)
    return pack(rng, q + "; ".join(sw) + f". What does {w} have at the end? Name only the {'colour' if kind[0]=='ball' else 'object'}.", h[w], "word", lines)


def machine_steps(rng, level):
    n = min(8, 4 + level)
    a = rng.sample(range(11, 99), n)
    big = rng.random() < .5
    tgt = sorted(a, reverse=big)
    if a == tgt:
        return machine_steps(rng, level)
    word = "largest" if big else "smallest"
    st, cur, i = [], a[:], 0
    while cur != tgt:
        if cur[i] != tgt[i]:
            cur.remove(tgt[i])
            cur.insert(i, tgt[i])
            st.append((cur[:], tgt[i], i))
        i += 1
    total = len(st)
    q = (f"A machine rearranges a row of numbers in steps. In each step it takes the {word} number that is not yet in its final place and moves it left so that the row becomes sorted from "
         f"{'largest to smallest' if big else 'smallest to largest'} from the left end onwards; the other numbers keep their order. If a number is already in its correct place, the machine goes on to the next one without using a step.\nInput: {' '.join(map(str, a))}\n")
    lines = [f"Final order: {' '.join(map(str, tgt))}."]
    if rng.random() < .3:
        lines += [f"Step {k}: move {v} to position {p+1}: {' '.join(map(str, s))}" for k, (s, v, p) in enumerate(st, 1)] + [f"The row is sorted after {total} step(s)."]
        return pack(rng, q + "How many steps are needed until the row is fully sorted?", total, "integer", lines)
    k = rng.randint(1, total)
    lines += [f"Step {j}: move {v} to position {p+1}: {' '.join(map(str, s))}" for j, (s, v, p) in enumerate(st[:k], 1)]
    p = rng.randint(2, n - 1)
    left = rng.random() < .5
    v = st[k - 1][0][p - 1 if left else n - p]
    lines.append(f"The {ordinal(p)} number from the {'left' if left else 'right'} is {v}.")
    return pack(rng, q + f"Which number is {ordinal(p)} from the {'left' if left else 'right'} end after step {k}?", v, "integer", lines)


def counter_walk(rng, level):
    m = 3 + 2 * level
    kind = rng.randrange(2)
    x = rng.randint(3, 12) if kind == 0 else rng.randint(12, 30)
    lines, ev = [f"Start: {x}."], []
    s0 = x
    for _ in range(m):
        if kind == 0:
            d = rng.choice([i for i in range(-min(7, x), 9) if i])
            ev.append(f"goes {'up' if d > 0 else 'down'} {abs(d)} floor{'s' if abs(d) > 1 else ''}")
            x += d
            lines.append(f"{'Up' if d > 0 else 'Down'} {abs(d)}: {x}.")
        else:
            off, on = rng.randint(0, min(9, x)), rng.randint(0, 9)
            ev.append(f"{off} get off and {on} get on")
            lines.append(f"{x} - {off} + {on} = {x - off + on}.")
            x += on - off
    q = (f"A lift is on floor {s0}. It {join(ev, 'and finally')}. On which floor is it now?" if kind == 0 else
         f"A bus leaves the depot with {s0} passengers. At the following stops, in order: {'; '.join(ev)}. How many passengers are on the bus now?")
    return pack(rng, q, x, "integer", lines)


def toggles(rng, level):
    n = min(12, 5 + level)
    s = [0] * (n + 1)
    m = min(5, 2 + level // 2 + 1)
    lines, ev = ["All start OFF. Write 1 for ON."], []
    ks = rng.sample(range(1, min(n, 6) + 1), min(m, min(n, 6)))
    for k in ks:
        ev.append("every switch" if k == 1 else f"every switch whose number is a multiple of {k}")
        t = [i for i in range(k, n + 1, k)]
        for i in t:
            s[i] ^= 1
        lines.append(f"Flip {', '.join(map(str, t))}: {' '.join(str(v) for v in s[1:])}")
    lines.append(f"Switches ON: {', '.join(str(i) for i in range(1, n+1) if s[i]) or 'none'}; that is {sum(s)}.")
    return pack(rng, f"There are {n} switches numbered 1 to {n}, all OFF. Children walk past one after another and flip (ON to OFF, OFF to ON) these switches: " + "; ".join(f"child {i} flips {e}" for i, e in enumerate(ev, 1)) + ". How many switches are ON at the end?", sum(s), "integer", lines)


def sequence_scan(rng, level):
    n = 10 + 3 * level
    V = "AEIOU"
    pool = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789#@%&"
    s = [rng.choice(pool) for _ in range(n)]
    cls = {"letter": lambda c: c.isalpha(), "digit": lambda c: c.isdigit(), "symbol": lambda c: not c.isalnum(), "vowel": lambda c: c in V}
    row = " ".join(s)
    if rng.random() < .5:
        a, b = rng.choice([("letter", "digit"), ("digit", "letter"), ("symbol", "letter"), ("letter", "symbol"), ("digit", "digit"), ("vowel", "letter")])
        hits = [i for i in range(n - 1) if cls[a](s[i]) and cls[b](s[i + 1])]
        cand = [i for i in range(n) if cls[a](s[i])]
        lines = [f"Go through each {a} and look at the next element."]
        lines += [f"{s[i]} (position {i+1}) is followed by {s[i+1] if i+1 < n else 'nothing'}: {'yes' if i in hits else 'no'}." for i in cand]
        lines.append(f"Count = {len(hits)}.")
        art = lambda x: f"{'an' if x == 'x' else 'a'} {x}"
        return pack(rng, f"Study this row: {row}\nHow many {a}s are immediately followed by {art(b)}?", len(hits), "integer", lines)
    p, d = rng.randint(4, n - 5), rng.randint(1, 3)
    fromleft, toleft = rng.random() < .5, rng.random() < .5
    i = p - 1 if fromleft else n - p
    j = i - d if toleft else i + d
    order = s if fromleft else s[::-1]
    lines = [f"Count from the {'left' if fromleft else 'right'}: " + ", ".join(f"{k}={c}" for k, c in enumerate(order[:p], 1)) + ".",
             f"The {ordinal(p)} from the {'left' if fromleft else 'right'} is {s[i]}, at position {i+1} from the left ({n} elements).",
             f"{d} to the {'left' if toleft else 'right'} is position {j+1}: " + " ".join(s[min(i, j):max(i, j)+1]) + f" -> {s[j]}."]
    return pack(rng, f"Study this row: {row}\nWhich element is {ordinal(d)} to the {'left' if toleft else 'right'} of the {ordinal(p)} element from the {'left' if fromleft else 'right'} end?", s[j], "sequence", lines)


def dictionary_order(rng, level):
    W = "camel candle canal cannon carbon carrot castle casual market marble margin marine mascot master plank planet plaster plastic player pledge stamp stable staple starch statue steady trace tractor trade traffic tragic trail".split()
    pre = rng.choice([w[:2] for w in W])
    fam = [w for w in W if w.startswith(pre)]
    n = min(len(fam), 3 + level)
    ws = rng.sample(fam, n)
    so = sorted(ws)
    k = rng.randint(1, n)
    lines = [f"All words start with '{pre}'. Spell out the next letters: " + ", ".join(f"{w} = {'-'.join(w[2:])}" for w in ws) + "."]
    lines += [f"{a} before {b}: first difference at letter {i+1}, {a[i] if i < len(a) else '(end)'} < {b[i]}." for a, b in zip(so, so[1:]) for i in [next(i for i in range(9) if i >= len(a) or a[i] != b[i])]]
    lines.append("Order: " + ", ".join(so) + f". Number {k} is {so[k-1]}.")
    return pack(rng, f"Arrange these words in dictionary order: {', '.join(ws)}. Which word comes {ordinal(k)}?", so[k - 1], "word", lines)


# ---------- counting ----------
def venn(rng, level):
    c = rng.sample(["tea", "coffee", "juice", "milk", "lassi"], 3)
    if level < 3:
        a, b, ab, no = rng.randint(5, 40), rng.randint(5, 40), rng.randint(3, 25), rng.randint(0, 15)
        A, B, T = a + ab, b + ab, a + b + ab + no
        lines = [f"At least one = {A} + {B} - {ab} = {a+b+ab}."]
        q = f"In a group of {T} people, {A} drink {c[0]}, {B} drink {c[1]} and {ab} drink both. "
        k = rng.randrange(3)
        if k == 0:
            return pack(rng, q + "How many drink neither?", no, "integer", lines + [f"Neither = {T} - {a+b+ab} = {no}."])
        if k == 1:
            return pack(rng, q + f"How many drink only {c[0]}?", a, "integer", [f"Only {c[0]} = {A} - {ab} = {a}."])
        return pack(rng, q + "How many drink exactly one of the two?", a + b, "integer", [f"Only {c[0]} = {A} - {ab} = {a}.", f"Only {c[1]} = {B} - {ab} = {b}.", f"Exactly one = {a} + {b} = {a+b}."])
    x, y, z, xy, yz, xz, g, no = [rng.randint(2, 20) for _ in range(8)]
    A, B, C = x + xy + xz + g, y + xy + yz + g, z + yz + xz + g
    T = x + y + z + xy + yz + xz + g + no
    q = f"{T} people were asked about three drinks. {A} like {c[0]}, {B} like {c[1]} and {C} like {c[2]}. {xy+g} like both {c[0]} and {c[1]}, {yz+g} like both {c[1]} and {c[2]}, {xz+g} like both {c[0]} and {c[2]}, and {g} like all three. "
    lines = [f"Exactly two: {c[0]} and {c[1]} only = {xy+g} - {g} = {xy}; {c[1]} and {c[2]} only = {yz+g} - {g} = {yz}; {c[0]} and {c[2]} only = {xz+g} - {g} = {xz}.",
             f"Only {c[0]} = {A} - {xy} - {xz} - {g} = {x}; only {c[1]} = {B} - {xy} - {yz} - {g} = {y}; only {c[2]} = {C} - {yz} - {xz} - {g} = {z}."]
    k = rng.randrange(3)
    if k == 0:
        s = T - no
        return pack(rng, q + "How many like none of them?", no, "integer", lines + [f"At least one = {x} + {y} + {z} + {xy} + {yz} + {xz} + {g} = {s}.", f"None = {T} - {s} = {no}."])
    if k == 1:
        return pack(rng, q + "How many like exactly one drink?", x + y + z, "integer", lines + [f"Exactly one = {x} + {y} + {z} = {x+y+z}."])
    return pack(rng, q + "How many like exactly two drinks?", xy + yz + xz, "integer", lines[:1] + [f"Exactly two = {xy} + {yz} + {xz} = {xy+yz+xz}."])


def queue(rng, level):
    l, r = rng.randint(4, 30), rng.randint(4, 30)
    a, b = names(rng, 2)
    k = rng.randrange(3 if level > 1 else 2)
    if k == 0:
        return pack(rng, f"In a queue, {a} is {ordinal(l)} from the front and {ordinal(r)} from the back. How many people are in the queue?", l + r - 1, "integer", [f"{l-1} people are ahead of {a} and {r-1} behind.", f"Total = {l-1} + {r-1} + 1 = {l+r-1}."])
    if k == 1:
        n = l + r + rng.randint(0, 20)
        return pack(rng, f"In a class of {n} students ranked by marks with no ties, {a} is {ordinal(l)} from the top. What is {a}'s rank from the bottom?", n - l + 1, "integer", [f"{n} - {l} = {n-l} students are below {a}.", f"Rank from the bottom = {n-l} + 1 = {n-l+1}."])
    nl = l + rng.randint(3, 12)  # a moves to b's place
    n = nl + r - 1
    return pack(rng, f"In a row of students, {a} is {ordinal(l)} from the left and {b} is {ordinal(r)} from the right. When they swap places, {a} becomes {ordinal(nl)} from the left. How many students are in the row?", n, "integer",
                [f"After the swap {a} stands where {b} stood, so that place is {ordinal(nl)} from the left and {ordinal(r)} from the right.", f"Total = {nl} + {r} - 1 = {n}."])


def tournament(rng, level):
    n = rng.randint(5, 8 + 6 * level)
    k = rng.randrange(4)
    if k == 0:
        return pack(rng, f"{n} teams play a knockout tournament: the loser of every match is out and there are no draws. How many matches are needed to find the winner?", n - 1, "integer", ["Every match knocks out exactly one team.", f"{n} - 1 = {n-1} teams must be knocked out, so {n-1} matches are needed."])
    if k == 1:
        r = rng.choice([1, 2])
        t = r * n * (n - 1) // 2
        return pack(rng, f"In a league of {n} teams, every team plays every other team {'once' if r == 1 else 'twice'}. How many matches are played?", t, "integer", [f"Pairs of teams = {n} x {n-1} / 2 = {n*(n-1)//2}.", f"Matches = {n*(n-1)//2} x {r} = {t}."])
    if k == 2:
        t = n * (n - 1) // 2
        return pack(rng, f"At a party everyone shook hands exactly once with everyone else. There were {t} handshakes. How many people were at the party?", n, "integer", [f"n(n-1)/2 = {t}, so n(n-1) = {2*t}.", f"{n} x {n-1} = {2*t}, so n = {n}."])
    c = rng.randint(2, 4)
    n = 2 * max(3, n // 2)
    t = n * (n - 1) // 2 - n // 2
    return pack(rng, f"{n // 2} married couples attend a dinner. Everyone shakes hands once with every other person except their own spouse. How many handshakes take place?", t, "integer", [f"There are {n} people. All pairs: {n} x {n-1} / 2 = {n*(n-1)//2}.", f"Remove the {n//2} couples: {n*(n-1)//2} - {n//2} = {t}."])


def arrangements(rng, level):
    k = rng.randrange(4)
    f = math.factorial
    if k == 0:
        w = rng.choice("APPLE LEVEL BANANA COFFEE LETTER BALLOON INDIA PEPPER SUMMER TIGER MANGO KERALA SCHOOL".split())
        cnt = {c: w.count(c) for c in dict.fromkeys(w)}
        rep = {c: m for c, m in cnt.items() if m > 1}
        d = math.prod(f(m) for m in cnt.values())
        lines = [f"{w} has {len(w)} letters: " + ", ".join(f"{c}x{m}" for c, m in cnt.items()) + ".", f"{len(w)}! = {f(len(w))}."]
        lines.append(f"Divide by " + " x ".join(f"{m}!" for m in rep.values()) + f" = {d}: {f(len(w))} / {d} = {f(len(w))//d}." if rep else "No letter repeats, so nothing to divide by.")
        return pack(rng, f"In how many different ways can the letters of the word {w} be arranged?", f(len(w)) // d, "integer", lines)
    if k == 1:
        n = rng.randint(4, min(8, 5 + level))
        a, b = names(rng, 2)
        tog, tot = 2 * f(n - 1), f(n)
        if rng.random() < .5:
            return pack(rng, f"In how many ways can {n} people, including {a} and {b}, stand in a line if {a} and {b} must stand next to each other?", tog, "integer", [f"Treat {a} and {b} as one block: {n-1} units, {n-1}! = {f(n-1)} orders.", f"The block has 2 inner orders: 2 x {f(n-1)} = {tog}."])
        return pack(rng, f"In how many ways can {n} people, including {a} and {b}, stand in a line if {a} and {b} must not stand next to each other?", tot - tog, "integer", [f"All orders: {n}! = {tot}.", f"Together: 2 x {n-1}! = {tog}.", f"Not together: {tot} - {tog} = {tot-tog}."])
    m, w = rng.randint(3, 5 + level), rng.randint(3, 5 + level)
    a, b = rng.randint(1, 3), rng.randint(1, 3)
    C = math.comb
    if k == 2:
        t = C(m, a) * C(w, b)
        return pack(rng, f"A committee of {a} men and {b} women is to be chosen from {m} men and {w} women. In how many ways can this be done?", t, "integer", [f"Men: C({m},{a}) = {C(m,a)}.", f"Women: C({w},{b}) = {C(w,b)}.", f"{C(m,a)} x {C(w,b)} = {t}."])
    s = a + b
    t = C(m + w, s) - C(m, s)
    return pack(rng, f"A team of {s} is to be chosen from {m} men and {w} women. In how many ways can this be done if at least one woman must be on the team?", t, "integer", [f"All teams: C({m+w},{s}) = {C(m+w,s)}.", f"Teams with no woman: C({m},{s}) = {C(m,s)}.", f"{C(m+w,s)} - {C(m,s)} = {t}."])


def probability(rng, level):
    k = rng.randrange(3)
    if k == 0:
        s = rng.randint(2, 12)
        c = [(i, s - i) for i in range(1, 7) if 1 <= s - i <= 6]
        p = F(len(c), 36)
        return pack(rng, f"Two fair dice are rolled. What is the probability that the sum is {s}?", fmt(p), "decimal", ["Favourable outcomes: " + ", ".join(map(str, c)) + f"; {len(c)} of 36.", f"{len(c)}/36 = {float(p):.4f}, rounded to {fmt(p)}."])
    r, b = rng.randint(2, 9), rng.randint(2, 9)
    n = r + b
    if rng.random() < .4:
        g = rng.randint(2, 9)
        p = F(r + b, n + g)
        return pack(rng, f"A box holds {r} red, {b} blue and {g} green pens. One pen is taken out at random. What is the probability that it is not green?", fmt(p), "decimal", [f"Not green: {r} + {b} = {n} of {n+g} pens.", f"{n}/{n+g} = {float(p):.4f}, rounded to {fmt(p)}."])
    if k == 1:
        p = F(r * (r - 1), n * (n - 1))
        return pack(rng, f"A bag has {r} red and {b} blue balls. Two balls are drawn one after the other without putting the first back. What is the probability that both are red?", fmt(p), "decimal", [f"First red: {r}/{n}. Second red: {r-1}/{n-1}.", f"Product = {r*(r-1)}/{n*(n-1)} = {float(p):.4f}, rounded to {fmt(p)}."])
    p = 1 - F(b * (b - 1), n * (n - 1))
    return pack(rng, f"A bag has {r} red and {b} blue balls. Two balls are drawn together at random. What is the probability that at least one is red?", fmt(p), "decimal", [f"P(no red) = {b}/{n} x {b-1}/{n-1} = {b*(b-1)}/{n*(n-1)}.", f"P(at least one red) = 1 - {b*(b-1)}/{n*(n-1)} = {n*(n-1)-b*(b-1)}/{n*(n-1)} = {float(p):.4f}, rounded to {fmt(p)}."])


def divisibility(rng, level):
    a, b = rng.choice([(x, y) for x in range(2, 13) for y in range(2, 13) if x % y and y % x])
    N = rng.choice([50, 60, 80, 100, 120, 150, 200, 250, 300]) * (1 if level < 4 else 2)
    l = math.lcm(a, b)
    x, y, z = N // a, N // b, N // l
    k = rng.randrange(3)
    lines = [f"Multiples of {a}: {N}/{a} -> {x}.", f"Multiples of {b}: {N}/{b} -> {y}.", f"LCM({a}, {b}) = {l}; multiples of both: {N}/{l} -> {z}."]
    if k == 0:
        return pack(rng, f"How many whole numbers from 1 to {N} are divisible by {a} or by {b} (or both)?", x + y - z, "integer", lines + [f"{x} + {y} - {z} = {x+y-z}."])
    if k == 1:
        return pack(rng, f"How many whole numbers from 1 to {N} are divisible by neither {a} nor {b}?", N - (x + y - z), "integer", lines + [f"Either: {x} + {y} - {z} = {x+y-z}.", f"Neither: {N} - {x+y-z} = {N-(x+y-z)}."])
    return pack(rng, f"How many whole numbers from 1 to {N} are divisible by {a} but not by {b}?", x - z, "integer", [lines[0], lines[2], f"{x} - {z} = {x-z}."])


# ---------- space ----------
def dice(rng, level):
    p = list(range(1, 7))
    rng.shuffle(p)
    opp = {}
    for a, b in ((0, 1), (2, 3), (4, 5)):
        opp[p[a]], opp[p[b]] = p[b], p[a]
    if level < 2 and rng.random() < .5:
        x = rng.randint(1, 6)
        t = rng.randint(2, 4)
        tops = [rng.randint(1, 6) for _ in range(t)]
        s = sum(7 - v for v in tops)
        return pack(rng, f"On a standard die opposite faces add up to 7. {t} such dice show {join(tops)} on top. What is the sum of the numbers on their bottom faces?", s, "integer", ["Bottom faces: " + ", ".join(f"7 - {v} = {7-v}" for v in tops) + ".", f"Sum = {s}."])
    x = rng.randint(1, 6)
    o = opp[x]
    rest = [v for v in range(1, 7) if v not in (x, o)]
    a = rng.choice(rest)
    b = rng.choice([v for v in rest if v not in (a, opp[a])])
    v1, v2 = [x, a, b], [x, opp[a], opp[b]]
    rng.shuffle(v1); rng.shuffle(v2)
    lines = [f"Number {x} is visible in both views.", f"In view 1 it touches {join(sorted(set(v1)-{x}))}; in view 2 it touches {join(sorted(set(v2)-{x}))}.",
             f"Those four numbers are neighbours of {x}, so none of them is opposite it.", f"The only number left is {o}, so {o} is opposite {x}."]
    return pack(rng, f"The faces of a die are numbered 1 to 6 (not necessarily in the usual way). In one view the three visible faces are {join(v1)}. In another view of the same die they are {join(v2)}. Which number is on the face opposite {x}?", o, "integer", lines)


def painted_cube(rng, level):
    d = [rng.randint(3, 5 + level)] * 3 if rng.random() < .5 else [rng.randint(3, 4 + level) for _ in range(3)]
    a, b, c = (x - 2 for x in d)
    k = rng.randrange(4)
    val = [a * b * c, 2 * (a * b + b * c + a * c), 4 * (a + b + c), 8][k]
    why = [f"Unpainted cubes form the inside block: {a} x {b} x {c} = {val}.",
           f"One painted face: the inner part of each face, 2 x ({a} x {b} + {b} x {c} + {a} x {c}) = {val}.",
           f"Two painted faces: along the edges without corners, 4 x ({a} + {b} + {c}) = {val}.", "Three painted faces: the 8 corners."][k]
    shape = f"cube with side {d[0]} cm" if len(set(d)) == 1 else f"block measuring {d[0]} cm by {d[1]} cm by {d[2]} cm"
    return pack(rng, f"A solid wooden {shape} is painted on all its faces and then cut into cubes of side 1 cm. How many of the small cubes have {['no painted face', 'exactly one painted face', 'exactly two painted faces', 'exactly three painted faces'][k]}?", val, "integer",
                [f"Leaving out both ends of every edge: {', '.join(f'{x} - 2 = {x-2}' for x in d)}.", why])


def shortest_route(rng, level):
    n = min(7, 4 + level // 2 + 1)
    V = rng.sample("ABCDEFGHJK", n)
    s, t = V[0], V[-1]
    E = {}
    for i in range(1, n):
        E[frozenset((V[i], V[rng.randrange(i)]))] = rng.randint(2, 15)
    while len(E) < n + level:
        if len(E) >= n * (n - 1) // 2:
            break
        E.setdefault(frozenset(rng.sample(V, 2)), rng.randint(2, 15))
    dist, prev, done = {s: 0}, {}, []
    lines = [f"Keep the best known distance from {s} and always settle the nearest unsettled place."]
    while t not in done:
        u = min((v for v in dist if v not in done), key=lambda v: (dist[v], v))
        done.append(u)
        up = []
        for v in sorted(V):
            w = E.get(frozenset((u, v))) if u != v else None
            if w and v not in done and dist[u] + w < dist.get(v, 999):
                dist[v], prev[v] = dist[u] + w, u
                up.append(f"{v} = {dist[u]} + {w} = {dist[v]}")
        if u != t:
            lines.append(f"Settle {u} ({dist[u]}): " + (", ".join(up) or "no improvement") + ".")
    path = [t]
    while path[-1] != s:
        path.append(prev[path[-1]])
    lines.append(f"{t} is settled at {dist[t]}, by the route {'-'.join(path[::-1])}.")
    ed = list(E.items())
    rng.shuffle(ed)
    return pack(rng, "Two-way roads join these places (lengths in km): " + ", ".join(f"{'-'.join(rng.sample(sorted(e), 2))} {w}" for e, w in ed) + f". What is the length in km of the shortest route from {s} to {t}?", dist[t], "integer", lines)


# ---------- numbers and equations ----------
def scale_balance(rng, level):
    S = rng.sample(["mango", "melon", "lemon", "orange", "coconut", "pear"], 3 + (level > 3))
    k = [rng.randint(2, 5) for _ in S[1:]]
    q = "On a balance scale " + join([f"1 {a} weighs the same as {m} {b}s" for a, b, m in zip(S, S[1:], k)]) + ". "
    a = rng.randint(1, 4)
    lines, cur = [], a
    for x, y, m in zip(S, S[1:], k):
        lines.append(f"{cur} {x}{'s' if cur > 1 else ''} = {cur} x {m} = {cur*m} {y}s.")
        cur *= m
    extra = rng.randint(1, 6)
    mid = S[-2]
    tot = cur + extra * k[-1]
    if level > 1:
        lines += [f"{extra} {mid}{'s' if extra > 1 else ''} = {extra} x {k[-1]} = {extra*k[-1]} {S[-1]}s.", f"Total = {cur} + {extra*k[-1]} = {tot}."]
        return pack(rng, q + f"How many {S[-1]}s balance {a} {S[0]}{'s' if a > 1 else ''} together with {extra} {mid}{'s' if extra > 1 else ''}?", tot, "integer", lines)
    return pack(rng, q + f"How many {S[-1]}s balance {a} {S[0]}{'s' if a > 1 else ''}?", cur, "integer", lines)


def two_unknowns(rng, level):
    x, y = rng.randint(3, 15 + 5 * level), rng.randint(3, 15 + 5 * level)
    k = rng.randrange(3)
    if k == 0:
        L = 2 * x + 4 * y
        return pack(rng, f"A farm has only hens and cows. There are {x+y} heads and {L} legs. How many cows are there?", y, "integer", [f"If all were hens: 2 x {x+y} = {2*(x+y)} legs.", f"Extra legs: {L} - {2*(x+y)} = {L-2*(x+y)}; each cow adds 2.", f"Cows = {L-2*(x+y)} / 2 = {y}."])
    if k == 1:
        a, b = rng.choice([(2, 5), (5, 10), (10, 20), (20, 50)])
        V = a * x + b * y
        return pack(rng, f"A box holds {x+y} coins and notes, each worth ₹{a} or ₹{b}. Their total value is ₹{V}. How many are worth ₹{b}?", y, "integer", [f"If all were ₹{a}: {a} x {x+y} = {a*(x+y)}.", f"Shortfall: {V} - {a*(x+y)} = {V-a*(x+y)}; each ₹{b} piece adds {b-a}.", f"{V-a*(x+y)} / {b-a} = {y}."])
    r, w = rng.choice([(4, 1), (3, 1), (5, 2)])
    M = r * x - w * y
    n = x + y
    return pack(rng, f"A test gives {r} marks for each right answer and takes away {w} for each wrong one. {names(rng,1)[0]} answered all {n} questions and scored {M}. How many answers were right?", x, "integer", [f"All right would give {r} x {n} = {r*n}.", f"Each wrong answer costs {r} + {w} = {r+w} marks compared with that.", f"Wrong = ({r*n} - {M}) / {r+w} = {y}; right = {n} - {y} = {x}."])


def digits(rng, level):
    while True:
        a, b = rng.randint(1, 9), rng.randint(0, 9)
        if a != b and b:
            break
    n, r = 10 * a + b, 10 * b + a
    s = a + b
    d = abs(n - r)
    more = r > n
    return pack(rng, f"The digits of a two-digit number add up to {s}. When its digits are reversed, the number {'increases' if more else 'decreases'} by {d}. What is the original number?", n, "integer",
                [f"Let the digits be t and u: t + u = {s}.", f"Reversing changes the number by 9 times the digit difference, so the difference = {d}/9 = {abs(a-b)}, with the {'units' if more else 'tens'} digit larger.", f"Larger digit = ({s} + {abs(a-b)})/2 = {max(a,b)}, smaller = {s} - {max(a,b)} = {min(a,b)}.", f"The number is {n}. Check: {r} - {n} = {r-n}."])


def new_operator(rng, level):
    p, q, c = rng.randint(1, 4), rng.randint(1, 4), rng.randint(0, 5)
    k = rng.randrange(3)
    f = [lambda a, b: p * a + q * b + c, lambda a, b: a * b + p * a - q, lambda a, b: a * a + q * b - c][k]
    d = [f"{p} x a + {q} x b + {c}", f"a x b + {p} x a - {q}", f"a x a + {q} x b - {c}"][k]
    sub = [lambda a, b: f"{p} x {a} + {q} x {b} + {c}", lambda a, b: f"{a} x {b} + {p} x {a} - {q}", lambda a, b: f"{a} x {a} + {q} x {b} - {c}"][k]
    s = rng.choice("@#$&%")
    a, b, e = (rng.randint(2, 7) for _ in range(3))
    q0 = f"The operation {s} is defined by a {s} b = {d}. "
    if level < 2:
        return pack(rng, q0 + f"Find {a} {s} {b}.", f(a, b), "integer", [f"a = {a}, b = {b}: {sub(a, b)} = {f(a, b)}."])
    v = f(a, b)
    if rng.random() < .5:
        return pack(rng, q0 + f"Find ({a} {s} {b}) {s} {e}.", f(v, e), "integer", [f"Inside first: {a} {s} {b} = {sub(a, b)} = {v}.", f"Then {v} {s} {e} = {sub(v, e)} = {f(v, e)}."])
    return pack(rng, q0 + f"Find {e} {s} ({a} {s} {b}).", f(e, v), "integer", [f"Inside first: {a} {s} {b} = {sub(a, b)} = {v}.", f"Then {e} {s} {v} = {sub(e, v)} = {f(e, v)}."])


def number_grid(rng, level):
    p, q, c = rng.choice([(1, 1, 0), (2, 1, 0), (1, 2, 0), (1, 1, 1), (3, 1, 0), (1, 3, 0)])
    mul = rng.random() < .35
    g = lambda a, b: a * b + c if mul else p * a + q * b
    rows = [(rng.randint(2, 12), rng.randint(2, 12)) for _ in range(3)]
    if len({a for a, _ in rows}) < 3 or len({b for _, b in rows}) < 3:
        return number_grid(rng, level)
    R = [(a, b, g(a, b)) for a, b in rows]
    rule = (f"first x second{' + 1' if c else ''}" if mul else " + ".join(((f"{m} x " if m > 1 else "") + w) for m, w in ((p, "first"), (q, "second"))))
    show = lambda a, b: f"{a} x {b}{' + 1' if c else ''}" if mul else f"{p*a} + {q*b}"
    a, b, v = R[2]
    # the three columns must admit no other rule of this family
    fam = [lambda a, b, P=P, Q=Q: P * a + Q * b for P in range(1, 5) for Q in range(1, 5)] + [lambda a, b, C=C: a * b + C for C in (0, 1, 2)]
    if any(all(h(x, y) == z for x, y, z in R[:2]) and h(a, b) != v for h in fam):
        return number_grid(rng, level)
    return pack(rng, "In each row the third number is made from the first two by the same rule.\n" + "\n".join(f"Row {i}: {x}, {y}, {z if i < 3 else '?'}" for i, (x, y, z) in enumerate(R, 1)) + "\nWhich number replaces the question mark?", v, "integer",
                [f"Try rules on row 1 and test them on row 2. Rule: third = {rule}.", f"Row 1: {show(*R[0][:2])} = {R[0][2]}. Row 2: {show(*R[1][:2])} = {R[1][2]}. Both fit.", f"Row 3: {show(a, b)} = {v}."])


def work_rate(rng, level):
    a, b = rng.sample([6, 8, 9, 10, 12, 15, 18, 20, 24, 30], 2)
    x, y = names(rng, 2)
    if rng.random() < .5 or level < 2:
        t = F(a * b, a + b)
        return pack(rng, f"{x} can finish a job alone in {a} days and {y} in {b} days. In how many days do they finish it working together?", fmt(t), "decimal", [f"One day's work together: 1/{a} + 1/{b} = {a+b}/{a*b}.", f"Days = {a*b}/{a+b} = {fmt(t)}."])
    d = rng.randint(1, min(a, b) // 3)
    left = 1 - d * (F(1, a) + F(1, b))
    t = left * b
    return pack(rng, f"{x} can finish a job alone in {a} days and {y} in {b} days. They work together for {d} day{'s' if d > 1 else ''}, then {x} leaves. How many more days does {y} need to finish the job?", fmt(t), "decimal",
                [f"Work done together: {d} x (1/{a} + 1/{b}) = {d*(F(1,a)+F(1,b))}.", f"Left: 1 - {d*(F(1,a)+F(1,b))} = {left}.", f"{y} does 1/{b} a day: {left} x {b} = {fmt(t)}."])


def motion(rng, level):
    k = rng.randrange(3)
    u = rng.choice([36, 54, 72, 90, 108])
    ms = u * 5 // 18
    if k == 0:
        L, P = rng.randint(8, 30) * 10, rng.randint(5, 40) * 10
        t = F(L + P, ms)
        return pack(rng, f"A train {L} m long runs at {u} km/h. How many seconds does it take to cross a bridge {P} m long?", fmt(t), "decimal", [f"{u} km/h = {u} x 5/18 = {ms} m/s.", f"Distance = {L} + {P} = {L+P} m.", f"Time = {L+P}/{ms} = {fmt(t)} s."])
    if k == 1:
        a, b = rng.sample([30, 40, 45, 50, 60, 70, 75, 80], 2)
        h = rng.randint(2, 6)
        D = (a + b) * h
        return pack(rng, f"Two towns are {D} km apart. A car leaves each town at the same moment towards the other, at {a} km/h and {b} km/h. After how many hours do they meet?", h, "integer", [f"They close {a} + {b} = {a+b} km every hour.", f"Time = {D}/{a+b} = {h} hours."])
    a, b = rng.sample([20, 30, 40, 50, 60, 80], 2)
    v = F(2 * a * b, a + b)
    return pack(rng, f"A cyclist group's support van drives to a town at {a} km/h and returns by the same road at {b} km/h. What is its average speed in km/h for the whole trip?", fmt(v), "decimal", ["Average speed = total distance / total time = 2ab/(a + b) for equal distances.", f"= 2 x {a} x {b} / {a+b} = {2*a*b}/{a+b} = {fmt(v)}."])


# ---------- time and planning ----------
def common_slot(rng, level):
    n = min(5, 2 + level)
    who = names(rng, n)
    while True:
        iv = []
        for _ in who:
            s = rng.randrange(8 * 60, 13 * 60, 15)
            iv.append((s, s + rng.randrange(90, 420, 15)))
        s, e = max(i[0] for i in iv), min(i[1] for i in iv)
        if e - s >= 30:
            break
    q = " ".join(f"{w} is free from {hhmm(a)} to {hhmm(b)}." for w, (a, b) in zip(who, iv))
    lines = [f"All are free only from the latest start to the earliest end.", f"Latest start among {', '.join(hhmm(i[0]) for i in iv)}: {hhmm(s)}.", f"Earliest end among {', '.join(hhmm(i[1]) for i in iv)}: {hhmm(e)}."]
    if rng.random() < .5:
        return pack(rng, q + " For how many minutes are all of them free at the same time?", e - s, "integer", lines + [f"From {hhmm(s)} to {hhmm(e)} is {(e-s)//60} h {(e-s)%60} min = {e-s} minutes."])
    d = rng.choice([x for x in (30, 45, 60, 90) if x <= e - s])
    return pack(rng, q + f" They want to meet for {d} minutes with everybody present. What is the latest time at which the meeting can start?", hhmm(e - d), "time", lines + [f"Latest start of a {d}-minute meeting: {hhmm(e)} - {d} min = {hhmm(e-d)}."])


def project_plan(rng, level):
    n = min(7, 3 + level)
    T = list("PQRSTUV"[:n])
    dur = {t: rng.randint(1, 9) for t in T}
    dep = {t: sorted(rng.sample(T[:i], min(i, rng.randint(0 if i < 2 else 1, 2)))) for i, t in enumerate(T)}
    fin, lines = {}, ["A task starts when all tasks it waits for are done."]
    for t in T:
        s = max([fin[x] for x in dep[t]] or [0])
        fin[t] = s + dur[t]
        lines.append(f"{t}: starts at {s}" + (f" (after {join([f'{x}={fin[x]}' for x in dep[t]])})" if dep[t] else "") + f", ends at {s} + {dur[t]} = {fin[t]}.")
    m = max(fin.values())
    lines.append(f"The last task ends at {m}.")
    o = T[:]
    rng.shuffle(o)
    return pack(rng, "A project has these tasks. Tasks can run at the same time, but a task can start only when every task it waits for is finished.\n" + "\n".join(f"Task {t}: {dur[t]} day{'s' if dur[t] > 1 else ''}, waits for {join(dep[t]) if dep[t] else 'nothing'}." for t in o) + "\nWhat is the smallest number of days in which the whole project can be finished?", m, "integer", lines)
