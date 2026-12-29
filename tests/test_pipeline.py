import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from official_scorer import extract_answer, normalize_answer
from solve import extract, settled, vote
from clarify import days, letters
assert vote(["12", "13", "13.0"]) == "13"
assert vote(["Leo", "Mira"]) == "Leo"          # tie -> greedy round
assert vote(["", "", "07:45"]) == "07:45"
assert vote([]) == ""
assert settled(["4", "4", "4.0"]) and not settled(["4", "4", "5", "4"]) and settled(["4", "4", "5", "4", "4"]) and not settled(["", "", ""])
assert days("Move 3 days back from Sunday: Thursday.") == "Count 3 back from Sunday: 1 Saturday, 2 Friday, 3 Thursday. Move 3 days back from Sunday: Thursday."
assert letters("ABC becomes ZYX.") == "A->Z, B->Y, C->X, so ABC becomes ZYX." and letters("ABC becomes CBA.") == "ABC becomes CBA."
for t, ty, a in [("x\nANSWER: **North-East**.", "direction", "North-East"), ("Final Answer:\nANSWER: 1,200", "integer", "1200"), ("ANSWER: 3\nANSWER: 4", "integer", "4"),
                 ("ANSWER: -5", "integer", "-5"), ("ANSWER: 26-11-35", "sequence", "26-11-35"), ("ANSWER: 7.50", "decimal", "7.5"), ("**ANSWER:** 07:05", "time", "07:05"), ("ANSWER: @", "sequence", "@"), ("no answer", "name", "")]:
    assert normalize_answer(extract(t), ty) == normalize_answer(extract_answer(t), ty) == a, (t, extract(t), extract_answer(t))
print("pipeline checks ok")
