"""Write out small steps that solutions jump over: counting weekdays and mapping letters.

    python clarify.py --data data

Error analysis: calendar and coding puzzles failed although the method was right. The solutions said 'Move 6 days back
from Sunday: Monday' or 'PALACE becomes KZOZXV' in one go. Here the days are counted and the letters are paired one by one.
Only solutions change; questions, answers and ids stay the same. Solutions written by the base model are not touched."""
import argparse
import json
import re

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
D = "(" + "|".join(DAYS) + ")"


def walk(start, n, sign):
    i = DAYS.index(start)
    return ", ".join(f"{k} {DAYS[(i + sign * k) % 7]}" for k in range(1, n + 1))


def _day(m, start, n, back, end, text):
    n, sign = int(n), -1 if back else 1
    if not 2 <= n <= 6 or DAYS[(DAYS.index(start) + sign * n) % 7] != end:
        return m.group(0)
    return f"Count {n} {'back' if back else 'forward'} from {start}: {walk(start, n, sign)}. {text}"


def days(s):
    s = re.sub(rf"Move (\d) days? (back|forward|ahead|on)\w* from {D}: {D}\.", lambda m: _day(m, m[3], m[1], m[2] == "back", m[4], m[0]), s)
    s = re.sub(rf"([^\n.]*?) is (\d) days? (after|before) {D} in the week: {D}\.", lambda m: _day(m, m[4], m[2], m[3] == "before", m[5], m[0].strip()), s)
    s = re.sub(rf"([^\n.:]*? is earlier), so count (\d) days? back from {D}: {D}\.", lambda m: _day(m, m[3], m[2], True, m[4], m[0].strip()), s)
    s = re.sub(rf"(\d) day\(s\) (after|before) {D} is {D}\.", lambda m: _day(m, m[3], m[1], m[2] == "before", m[4], f"So it is {m[4]}."), s)
    return s


def letters(s):
    """'PALACE becomes KZOZXV' gets its letter pairs when it is a letter-by-letter change (here: opposite letters)."""
    def f(m):
        a, b = m[1], m[2]
        if len(a) != len(b) or any(ord(x) + ord(y) != 155 for x, y in zip(a, b)):
            return m[0]
        return ", ".join(f"{x}->{y}" for x, y in zip(a, b)) + f", so {a} becomes {b}."
    return re.sub(r"\b([A-Z]{3,}) becomes ([A-Z]{3,})\.", f, s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    a = ap.parse_args()
    for name in ("pool", "withheld"):
        p, n = f"{a.data}/{name}.jsonl", 0
        rows = [json.loads(l) for l in open(p, encoding="utf-8")]
        for r in rows:
            new = letters(r["solution"]) if r["family"] == "coding" else days(r["solution"]) if r["family"] == "calendar" else r["solution"]
            assert new.rsplit("ANSWER:", 1)[1] == r["solution"].rsplit("ANSWER:", 1)[1]
            n += new != r["solution"]
            r["solution"] = new
        with open(p, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        print(f"{p}: {n} of {len(rows)} solutions made clearer")


if __name__ == "__main__":
    main()
