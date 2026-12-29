"""Possibility-table engine: one small constraint reasoner behind every 'who is where' puzzle.

Each item has a set of positions it may still take. Clues shrink the sets, and every shrink becomes one line of the
written solution, so the text the model learns from is exactly the reasoning that solved the puzzle. If the table
stops shrinking, the engine tries one assumption and shows the contradiction. A puzzle is kept only when the table
is fully solved, which also proves that its answer is unique."""


class Clue:
    def __init__(self, text, items, test, off=None, gap=None):
        self.text, self.items, self.test = text, tuple(items), test  # test(*positions) -> bool
        self.off, self.gap = off, gap  # second = first + off, or the two are gap apart


class Contradiction(Exception):
    pass


class Table:
    goal = None  # optional test: stop as soon as the question can be answered
    EXPLAIN = False  # True (notebook 6): also write the options of both people and a short state list. Off keeps older data identical.

    def __init__(self, groups, positions, label, clues, say=None, num=None, mod=None):
        self.num, self.mod = num, mod  # position -> written number; mod = seats round a table
        self.groups, self.pos, self.label, self.clues = groups, list(positions), label, clues
        self.dom = {i: set(self.pos) for g in groups for i in g}
        self.group = {i: g for g in groups for i in g}
        self.say = say or {i: i for i in self.dom}
        self.lines = []

    def show(self, d):
        """'in seat 2, 3 or 5'; the shared words are written once to save tokens."""
        xs = [self.label(p) for p in self.pos if p in d]
        if len(xs) == 1 or " " not in xs[0]:
            return join_or(xs)
        pre = xs[0].rsplit(" ", 1)[0] + " "
        return pre + join_or([x[len(pre):] for x in xs])

    def tell(self, item, s, old):
        if len(s) == 1:
            return f"{self.say[item]} is {self.show(s)}"
        if len(s) > 3 and len(old - s) < len(s):
            return f"{self.say[item]} is not {self.show(old - s)}"
        return f"{self.say[item]} must be {self.show(s)}"

    def log(self, line):
        self.lines.append(line[0].upper() + line[1:])

    def _set(self, dom, item, new):
        if not new:
            raise Contradiction(item)
        dom[item] = new

    def _elim(self, dom, item, log):
        """item was just fixed: no other item of its kind can share the position."""
        p = next(iter(dom[item]))
        for o in self.group[item]:
            if o != item and p in dom[o]:
                self._set(dom, o, dom[o] - {p})
                if len(dom[o]) == 1:
                    log(f"That leaves {self.say[o]} {self.show(dom[o])}.")
                    self._elim(dom, o, log)

    def _apply(self, dom, clue):
        its = clue.items
        if len(its) == 1:
            return {its[0]: {p for p in dom[its[0]] if clue.test(p)}}
        a, b = its
        same = self.group[a] is self.group[b]
        ok = [(p, q) for p in dom[a] for q in dom[b] if not (same and p == q) and clue.test(p, q)]
        return {a: {p for p, _ in ok}, b: {q for _, q in ok}}

    def equations(self):
        """The clues that fix a distance, written as sums."""
        out = []
        for k, c in enumerate(self.clues, 1):
            k = getattr(c, "no", k)
            if self.num and c.off is not None:
                out.append(f"({k}) {c.items[1]} = {c.items[0]} {'+' if c.off > 0 else '-'} {abs(c.off)}")
            elif self.num and c.gap:
                out.append(f"({k}) {c.items[1]} = {c.items[0]} + {c.gap} or - {c.gap}")
        return ["Clues as sums: " + "; ".join(out) + "."] if out else []

    def _why(self, dom, c):
        """Known fact and arithmetic behind a step: 'Aarav is in seat 1; 1 - 3 = -2, plus 8 = 6, so '."""
        if len(c.items) != 2:
            return ""
        known = [j for j in (0, 1) if len(dom[c.items[j]]) == 1]
        if self.EXPLAIN and not known and (max(len(dom[i]) for i in c.items) <= 3 or min(len(dom[i]) for i in c.items) <= 2 < len(self.pos) - 1):
            return " and ".join(f"{self.say[i]} " + ("is still open" if len(dom[i]) == len(self.pos) else f"can be {self.show(dom[i])}") for i in c.items) + ", so "
        if len(known) != 1:
            return ""
        j = known[0]
        x = next(iter(dom[c.items[j]]))
        txt = f"{self.say[c.items[j]]} is {self.label(x)}"
        steps = [c.off if j == 0 else -c.off] if c.off is not None else [c.gap, -c.gap] if c.gap else []
        if self.num and steps:
            v, sums, lo, hi = self.num(x), [], self.num(self.pos[0]), self.num(self.pos[-1])
            for o in steps:
                r = v + o
                t = f"{v} {'+' if o > 0 else '-'} {abs(o)} = {r}"
                if not lo <= r <= hi:
                    if not self.mod:
                        t += " (does not exist)"
                    else:
                        t += f", {'minus' if r > hi else 'plus'} {self.mod} = {r - self.mod if r > hi else r + self.mod}"
                sums.append(t)
            txt += "; " + " or ".join(sums)
        return txt + ", so "

    def recap(self):
        """'So far: Dev 1, Isha 6. Open: Ravi 2/5; Lata 3/4.' keeps the state in view."""
        if not (self.EXPLAIN and self.num) or len(self.lines) - getattr(self, "seen", 0) < 5:
            return
        self.seen = len(self.lines) + 1
        N = lambda i: "/".join(str(self.num(p)) for p in self.pos if p in self.dom[i])
        fix = [f"{i} {N(i)}" for i in self.dom if len(self.dom[i]) == 1]
        opn = [f"{i} {N(i)}" for i in self.dom if 1 < len(self.dom[i]) <= 3]
        if fix and opn:
            self.lines.append("So far: " + ", ".join(fix) + ". Open: " + "; ".join(opn) + ".")

    def _propagate(self, dom, log):
        while True:
            if dom is self.dom:
                if self.goal and self.goal(dom):
                    return
                self.recap()
            best = None
            for k, c in enumerate(self.clues, 1):
                new = self._apply(dom, c)
                ch = {i: s for i, s in new.items() if s != dom[i]}
                if not ch:
                    continue
                for s in ch.values():
                    if not s:
                        raise Contradiction(getattr(self.clues[k - 1], "no", k))
                gain = (sum(len(s) == 1 for s in ch.values()), sum(len(dom[i]) - len(s) for i, s in ch.items()))
                if best is None or gain > best[0]:
                    best = (gain, k, ch)
            if best:
                _, k, ch = best
                parts = [self.tell(i, s, dom[i]) for i, s in ch.items()]
                log(f"Clue {getattr(self.clues[k - 1], 'no', k)}: " + self._why(dom, self.clues[k - 1]) + " and ".join(parts) + ".")
                fixed = [i for i, s in ch.items() if len(s) == 1]
                for i, s in ch.items():
                    self._set(dom, i, s & dom[i])
                for i in fixed:
                    self._elim(dom, i, log)
                continue
            for g in self.groups:  # a position only one item can take
                if len(g) != len(self.pos):
                    continue
                for p in self.pos:
                    can = [i for i in g if p in dom[i]]
                    if not can:
                        raise Contradiction(p)
                    if len(can) == 1 and len(dom[can[0]]) > 1:
                        dom[can[0]] = {p}
                        log(f"Only {self.say[can[0]]} can still be {self.label(p)}.")
                        self._elim(dom, can[0], log)
                        break
                else:
                    continue
                break
            else:
                return

    def solve(self, max_trials=3):
        self.trials = 0
        try:
            self._propagate(self.dom, self.log)
            while any(len(s) > 1 for s in self.dom.values()) and not (self.goal and self.goal(self.dom)):
                if self.trials >= max_trials or not self._trial():
                    return False
                self._propagate(self.dom, self.log)
        except Contradiction:
            return False
        return True

    def _trial(self):
        for i in sorted((i for i in self.dom if len(self.dom[i]) > 1), key=lambda i: (len(self.dom[i]), i)):
            for p in sorted(self.dom[i]):
                d, sub = {k: set(v) for k, v in self.dom.items()}, []
                d[i] = {p}
                try:
                    self._elim(d, i, sub.append)
                    self._propagate(d, sub.append)
                except Contradiction as e:
                    if len(sub) > 3:
                        continue
                    self.trials += 1
                    why = f"clue {e.args[0]} cannot hold" if e.args and isinstance(e.args[0], int) else "two items clash"
                    self.lines.append(f"Suppose {self.say[i]} were {self.label(p)}. " + " ".join(sub) + f" Then {why}, so this is ruled out.")
                    self.dom[i] = self.dom[i] - {p}
                    if len(self.dom[i]) == 1:
                        self.lines.append(f"So {self.say[i]} is {self.show(self.dom[i])}.")
                        self._elim(self.dom, i, self.log)
                    return True
        return False


def join_or(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " or " + xs[-1]


def build(rng, groups, positions, label, pool, say=None, max_chars=1900, max_trials=2, min_lines=3, num=None):
    """Add true clues until the table solves, then drop the ones that are not needed. Returns (clues, table) or None."""
    pool = pool[:]
    rng.shuffle(pool)
    mk = lambda cs: Table(groups, positions, label, cs, say, num)
    clues = []
    for c in pool:
        clues.append(c)
        if len(clues) >= len(groups[0]) - 1 and mk(clues).solve(max_trials):
            break
    else:
        return None
    for c in clues[:]:
        rest = [x for x in clues if x is not c]
        if mk(rest).solve(max_trials):
            clues = rest
    rng.shuffle(clues)
    t = mk(clues)
    if not t.solve(max_trials) or len(t.lines) < min_lines or len("\n".join(t.lines)) > max_chars:
        return None
    return clues, t
