| split | family | right | wrong reasoning | wrong format | no answer line | ran out of tokens |
|---|---|---|---|---|---|---|
| harder | arith | 28 | 2 | 0 | 0 | 0 |
| harder | blood | 29 | 1 | 0 | 0 | 0 |
| harder | calendar | 26 | 4 | 0 | 0 | 0 |
| harder | coding | 12 | 18 | 0 | 0 | 0 |
| harder | direction | 26 | 4 | 0 | 0 | 0 |
| harder | scheduling | 12 | 17 | 0 | 0 | 1 |
| harder | seating | 12 | 18 | 0 | 0 | 0 |
| harder | series | 29 | 1 | 0 | 0 | 0 |
| seen | arith | 51 | 9 | 0 | 0 | 0 |
| seen | blood | 52 | 8 | 0 | 0 | 0 |
| seen | calendar | 36 | 24 | 0 | 0 | 0 |
| seen | coding | 28 | 31 | 0 | 0 | 1 |
| seen | direction | 53 | 7 | 0 | 0 | 0 |
| seen | scheduling | 33 | 26 | 0 | 0 | 1 |
| seen | seating | 25 | 35 | 0 | 0 | 0 |
| seen | series | 50 | 10 | 0 | 0 | 0 |
| unseen | grid_paths | 28 | 11 | 0 | 0 | 1 |
| unseen | height_order | 25 | 14 | 0 | 0 | 1 |
| unseen | missing_digit | 39 | 1 | 0 | 0 | 0 |
| unseen | plate_stack | 23 | 17 | 0 | 0 | 0 |
| unseen | pour | 35 | 4 | 0 | 0 | 1 |
| unseen | word_edit | 5 | 35 | 0 | 0 | 0 |

## Examples: wrong reasoning

### blood-df9178790685 (correct: aunt)
Consider these statements about the members of a joint family. Divya is the wife of Ishaan. Ishaan is the brother of Zoya. Zoya is the mother of Suresh. Assume every marriage is between a man and a woman, nobody has married more than once, there are no step- or half-relations, and there are no family links other than those implied by the statements. What is Divya to Suresh? Complete the sentence "Divya is Suresh's ____." Choose one word from: father, mother, son, daughter, brother, sister, grandfather, grandmother, grandson, granddaughter, uncle, aunt, nephew, niece, husband, wife, cousin, father-in-law, mother-in-law, son-in-law, daughter-in-law, brother-in-law, sister-in-law. Answer with just the word.
--- model ---
Chain of links: Divya - Ishaan - Zoya - Suresh.
Ishaan is Zoya's brother and Zoya is Suresh's mother, so Ishaan is Suresh's father.
Divya is Ishaan's wife and Ishaan is Suresh's father, so Divya is Suresh's mother.
Therefore Divya is Suresh's mother.
ANSWER: mother

### series-def8e239619b (correct: V54)
Find the next term: A3, B4, D8, G15, K25, P38, ? Answer with just the term, no spaces.
--- model ---
Each term has a letter and a number; treat each part as its own series.
Letters as alphabet positions: A=1, B=2, D=4, G=7, K=11, P=16.
Differences between consecutive terms: +1, +2, +3, +4, +5.
Rule: the differences increase by 1 each time.
Next: difference +6: 16 + 6 = 22, which is V.
Numbers: 3, 4, 8, 15, 25, 38.
Compare with squares: 3 = 2^2 - 1, 4 = 3^2 - 5, 8 = 4^2 - 4, 15 = 5^2 - 10, 25 = 6^2 - 1.
Rule: the terms are perfect squares minus a constant.
Compare with squares: 3 = 2^2 - 1, 4 = 3^2 - 5, 8 = 4^2 - 4, 15 = 5^2 - 10, 25 = 6^2 - 1.
Rule for the constants: -1, -5, -4, -10, -1.
Next: 7^2 - 1 = 48.
So the next term is V48.
ANSWER: V48

### calendar-272f1ba08884 (correct: Monday)
Given that 6 September 2024 is a Friday, find the day of the week of 13 January 2025. Use the Gregorian calendar. Answer with just the day of the week.
--- model ---
Days from 6 September 2024 to 13 January 2025: 25 (rest of Sep) + 31 (Oct) + 30 (Nov) + 31 (Dec) + 13 (Jan) = 130 days.
130 = 7 x 18 + 4, so 4 odd days.
Count 4 forward from Friday: 1 Saturday, 2 Sunday, 3 Monday, 4 Tuesday. 13 January 2025 is 4 days after Friday in the week: Tuesday.
ANSWER: Tuesday

### calendar-adefeebd39c9 (correct: 19)
In a 31-day month, the 1st falls on a Tuesday. On what date does the 3rd Saturday of the month fall? Answer with just the integer.
--- model ---
The 1st is a Tuesday, so the first Saturday is the 7th (6 days later).
Saturdays fall on: 7, 14, 21, 28 (the month has 31 days).
The 3rd Saturday is the 21st.
ANSWER: 21

### arith-d9c4354979e8 (correct: 2340)
A mobile phone is marked at ₹12,200. The shop gives a 20% discount on the marked price. If the shopkeeper bought it for ₹400, what is the profit percentage? Give the exact value. Answer with just the number, rounded to 2 decimal places if needed.
--- model ---
Discount = 20% of 12200 = 2440; selling price = 9760.
Profit = 9760 - 400 = 9360.
Profit % = 9360 / 400 x 100 = 234.
ANSWER: 234

## Examples: ran out of tokens

### coding-c3f4203b7a6c (correct: 82)
A number code assigns one number to every word, worked out from the letters of the word. The calculation uses the alphabet positions of the letters. BREAD = 105 and ROCKET = 90. Find the code for LAPTOP. Answer with just the integer.
--- model ---
 -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6, -5, -6,

### scheduling-6d07e677154d (correct: Aditya)
This week Diya, Pranav, Aditya, Pooja and Shreya each attend exactly one job interview. No two interviews are on the same day, and the interviews are on the five days from Monday to Friday. Each candidate interviews for a different role: Accountant, Analyst, Architect, Tester and Writer.
In the clues, "earlier/later/before" means on any earlier or later day, not necessarily the adjacent one; "immediately after/before" means the very next/previous day; "exactly k days between" counts the days strictly in between, in either order.
Clues:
1. Aditya's interview is on the day immediately before the Architect interview.
2. The Accountant interview is not on Wednesday.
3. There is exactly one day between Pranav's interview and Shreya's interview.
4. Diya interviews for the Accountant role.
5. There is exactly one day between Diya's interview and the Analyst interview.
6. The Architect interview is on the day immediately after the Writer interview.
7. Pranav's interview is some time before the Tester interview.
8. Aditya's interview is some time before the Accountant interview.
Whose interview is on Monday? Answer with just the name.
--- model ---
ay or Thursday, so by clue 4, the Accountant interview must be on Monday, Tuesday or Thursday.
- The Accountant interview can only be on Monday, Tuesday or Thursday and Diya's interview can only be on Monday, Tuesday or Thursday, so by clue 4, the Accountant interview must be on Monday, Tuesday or Thursday.
- The Accountant interview can only be on Monday, Tuesday or Thursday and Diya's interview can only be on Monday, Tuesday or Thursday, so by clue 4, the Accountant interview must be on Monday, Tuesday or Thursday.
- The Accountant interview can only be on Monday, Tuesday or Thursday and Diya's interview can only be on Monday, Tuesday or Thursday, so by clue 4, the Accountant interview must be on Monday, Tuesday or Thursday.
- The Accountant interview can only be on Monday, Tuesday or Thursday and Diya's interview can only be on Monday, Tuesday or Thursday, so by clue 4, the Accountant

### fresh-hard-scheduling-22 (correct: Sana)
Hema, Deepa, Sana, Dev, Sara and Yamini each give exactly one talk, one per day, from Monday to Saturday. They are held in different cities: Patna, Guwahati, Surat, Nagpur, Madurai and Mysuru. The talks are on different subjects: Biology, History, Economics, Geography, Physics and Music. 'Exactly k days between' counts the days strictly in between.
1. The Music talk is on an earlier day than the talk in Surat.
2. There are exactly 2 days between Sana's talk and the History talk.
3. There are exactly 3 days between Dev's talk and Sara's talk.
4. There are exactly 4 days between Hema's talk and the talk in Surat.
5. The Economics talk is on the day immediately before the Geography talk.
6. There is exactly 1 day between the talk in Patna and Deepa's talk.
7. The Geography talk is on the day immediately before the Biology talk.
8. The Economics talk is on an earlier day than the talk in Patna.
9. The talk in Madurai is on the day immediately before Sana's talk.
10. The talk in Patna is on an earlier day than the Physics talk.
11. The talk in Guwahati is on the day immediately before the Physics talk.
12. Dev's talk is on an earlier day than the talk in Mysuru.
13. There are exactly 2 days between the Economics talk and Yamini's talk.
Who gives the talk in Patna? Give only the name.
--- model ---
talk in Mysuru is on the 4th day, so Dev's talk is on the 3rd day.
That leaves the talk in Madurai on the 2nd day.
That leaves the talk in Patna on the 5th day.
Clue 6: the talk in Patna is on the 5th day, so Deepa's talk is on the 3rd day.
That leaves Sana's talk on the 6th day.
Clue 2: Sana's talk is on the 6th day, so the History talk is on the 3rd day.
Clue 13: Yamini's talk is on the 5th day.
That leaves Sara's talk on the 7th day.
Clue 5: the Economics talk must be on the 1st or 2nd day.
Clue 11: the talk in Guwahati is on the 3rd day.
Only the Music talk can still be on the 1st day.
Clue 5: the Geography talk is on the 2nd day.
That leaves the Economics talk on the 1st day.
That leaves the Biology talk on the 4th day.
Clue 10: the talk in Patna is on the 5th day, so the Physics talk is on the 6th day.
That leaves the Music talk on the 1st day.
That leaves the History talk on the 3

### fresh-new-height_order-2 (correct: Mahesh)
Rekha, Mahesh, Jaya, Maya, Deepa and Yamini compare their heights, and no two are equally tall. Mahesh is shorter than Deepa. Maya is taller than Deepa. Jaya is taller than Maya. Jaya is shorter than Yamini. Mahesh is taller than Rekha. Who is the 5th tallest? Give only the name.
--- model ---
e-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this must be re-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this must be re-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this must be re-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this must be re-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this must be re-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this must be re-evaluated.

Let's re-express the correct relationships:

- From (2): M < D
- From (3): M > D → Contradiction. So, this

### fresh-new-pour-13 (correct: 11)
Jug A holds 11 litres and jug B holds 7 litres. Both are empty at first. These steps are done in order: fill jug A to the top; pour from jug A into jug B until jug A is empty or jug B is full; pour from jug B into jug A until jug B is empty or jug A is full; pour from jug A into jug B until jug A is empty or jug B is full; fill jug A to the top. How many litres are in jug A at the end? Give your answer as a single integer.
--- model ---
 into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B into A: A=7, B=3.
Pour A into B: A=4, B=7.
Pour B
