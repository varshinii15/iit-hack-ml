"""Shared helpers. Every generator returns dict(question, answer, answer_type, solution)."""
NAMES = ("Aarav Aditi Akash Amara Anil Bela Chirag Daksh Deepa Dev Elena Esha Farah Gautam Gita Hari Hema Imran Ira "
         "Jaya Joel Kabir Kiran Lata Leo Mahesh Maya Mira Mohan Naina Neha Nisha Omar Pallavi Prem Rekha Rishi Ritu "
         "Rohit Sahil Sana Sara Shreya Sonia Tara Tina Uma Vani Vikas Vivek Yamini Zara").split()

HINT = {  # wording follows the organisers' answer-format instructions, with light variation
    "name": ["Answer with just the name.", "Give only the name."],
    "integer": ["Answer with just the integer.", "Give your answer as a single integer."],
    "decimal": ["Answer with just the number, rounded to 2 decimal places if needed."],
    "day": ["Answer with just the day of the week."],
    "direction": ["Answer with just the direction (e.g. North, South-West)."],
    "word": ["Answer with just the word.", "Reply with only the word."],
    "sequence": ["Answer with just the term, no spaces."],
    "time": ["Answer in 24-hour HH:MM format."],
}


def names(rng, k):
    return rng.sample(NAMES, k)


def join(xs, last="and"):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1]


def fmt(x):
    """Number as text, at most 2 decimals, half-up."""
    from decimal import Decimal, ROUND_HALF_UP
    from fractions import Fraction
    f = Fraction(x)
    q = (Decimal(f.numerator) / Decimal(f.denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    s = f"{q:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def hhmm(m):
    m %= 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def pack(rng, question, answer, answer_type, solution, hint=None):
    if isinstance(solution, (list, tuple)):
        solution = "\n".join(solution)
    return {"question": question.strip() + " " + (hint or rng.choice(HINT[answer_type])), "answer": str(answer),
            "answer_type": answer_type, "solution": solution.strip() + f"\nANSWER: {answer}"}
