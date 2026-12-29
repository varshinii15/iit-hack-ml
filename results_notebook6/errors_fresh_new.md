| split | family | right | wrong reasoning | wrong format | no answer line | ran out of tokens |
|---|---|---|---|---|---|---|
| harder | arith | 26 | 4 | 0 | 0 | 0 |
| harder | blood | 28 | 2 | 0 | 0 | 0 |
| harder | calendar | 26 | 4 | 0 | 0 | 0 |
| harder | coding | 18 | 12 | 0 | 0 | 0 |
| harder | direction | 26 | 4 | 0 | 0 | 0 |
| harder | scheduling | 9 | 9 | 0 | 0 | 12 |
| harder | seating | 17 | 9 | 0 | 0 | 4 |
| harder | series | 28 | 2 | 0 | 0 | 0 |
| seen | arith | 51 | 9 | 0 | 0 | 0 |
| seen | blood | 49 | 10 | 0 | 0 | 1 |
| seen | calendar | 36 | 24 | 0 | 0 | 0 |
| seen | coding | 35 | 25 | 0 | 0 | 0 |
| seen | direction | 51 | 9 | 0 | 0 | 0 |
| seen | scheduling | 43 | 17 | 0 | 0 | 0 |
| seen | seating | 45 | 15 | 0 | 0 | 0 |
| seen | series | 47 | 13 | 0 | 0 | 0 |
| unseen | grid_paths | 27 | 13 | 0 | 0 | 0 |
| unseen | height_order | 24 | 16 | 0 | 0 | 0 |
| unseen | missing_digit | 34 | 6 | 0 | 0 | 0 |
| unseen | plate_stack | 24 | 16 | 0 | 0 | 0 |
| unseen | pour | 31 | 6 | 0 | 0 | 3 |
| unseen | word_edit | 2 | 38 | 0 | 0 | 0 |

## Examples: wrong reasoning

### blood-df9178790685 (correct: aunt)
Consider these statements about the members of a joint family. Divya is the wife of Ishaan. Ishaan is the brother of Zoya. Zoya is the mother of Suresh. Assume every marriage is between a man and a woman, nobody has married more than once, there are no step- or half-relations, and there are no family links other than those implied by the statements. What is Divya to Suresh? Complete the sentence "Divya is Suresh's ____." Choose one word from: father, mother, son, daughter, brother, sister, grandfather, grandmother, grandson, granddaughter, uncle, aunt, nephew, niece, husband, wife, cousin, father-in-law, mother-in-law, son-in-law, daughter-in-law, brother-in-law, sister-in-law. Answer with just the word.
--- model ---
Chain of links: Divya - Ishaan - Zoya - Suresh.
Ishaan is Zoya's brother and Zoya is Suresh's mother, so Ishaan is Suresh's father.
Divya is Ishaan's wife and Ishaan is Suresh's father, so Divya is Suresh's father's wife, i.e. Suresh's mother-in-law.
Therefore Divya is Suresh's mother-in-law.
ANSWER: mother-in-law

### series-def8e239619b (correct: V54)
Find the next term: A3, B4, D8, G15, K25, P38, ? Answer with just the term, no spaces.
--- model ---
Each term has a letter and a number; treat each part as its own series.
Letters as alphabet positions: A=1, B=2, D=4, G=7, K=11, P=16.
Differences between consecutive terms: +1, +2, +3, +4, +5.
Rule: the differences increase by 1 each time.
Next: difference +6: 16 + 6 = 22, which is V.
Numbers: 3, 4, 8, 15, 25, 38.
Compare with squares: 3 = 2^2 - 1, 4 = 3^2 - 5, 8 = 4^2 - 8, 15 = 5^2 - 10, 25 = 6^2 - 11.
Rule: the terms are perfect squares minus increasingly negative constants.
Next: 9^2 - 16 = 64 - 16 = 48.
So the next term is V48.
ANSWER: V48

### calendar-272f1ba08884 (correct: Monday)
Given that 6 September 2024 is a Friday, find the day of the week of 13 January 2025. Use the Gregorian calendar. Answer with just the day of the week.
--- model ---
Days from 6 September 2024 to 13 January 2025: 24 (rest of Sep) + 31 (Oct) + 30 (Nov) + 31 (Dec) + 13 (Jan) = 139 days.
139 = 7 x 19 + 6, so 6 odd days.
Count 6 forward from Friday: 1 Saturday, 2 Sunday, 3 Monday, 4 Tuesday, 5 Wednesday, 6 Thursday. 13 January 2025 is 6 days after Friday in the week: Thursday.
ANSWER: Thursday

### calendar-adefeebd39c9 (correct: 19)
In a 31-day month, the 1st falls on a Tuesday. On what date does the 3rd Saturday of the month fall? Answer with just the integer.
--- model ---
The 1st is a Tuesday, so the first Saturday is the 6th (5 days later).
Saturdays fall on: 6, 13, 20, 27 (the month has 31 days).
The 3rd Saturday is the 20th.
ANSWER: 20

### arith-d9c4354979e8 (correct: 2340)
A mobile phone is marked at ₹12,200. The shop gives a 20% discount on the marked price. If the shopkeeper bought it for ₹400, what is the profit percentage? Give the exact value. Answer with just the number, rounded to 2 decimal places if needed.
--- model ---
Discount = 20% of 12200 = 2440; selling price = 9760.
Profit = 9760 - 400 = 9360.
Profit % = 9360 / 400 x 100 = 234.
ANSWER: 234

## Examples: ran out of tokens

### blood-77b7d97221a4 (correct: aunt)
Omkar is the son of Divya. Dev is the father of Zoya. Zoya is female. Harsh is Divya's husband. Harsh is the son of Dev. Bhavna is the mother of Zoya. Assume every marriage is between a man and a woman, nobody has married more than once, there are no step- or half-relations, and there are no family links other than those implied by the statements. What is Zoya to Omkar? Complete the sentence "Zoya is Omkar's ____." Choose one word from: father, mother, son, daughter, brother, sister, grandfather, grandmother, grandson, granddaughter, uncle, aunt, nephew, niece, husband, wife, cousin, father-in-law, mother-in-law, son-in-law, daughter-in-law, brother-in-law, sister-in-law. Answer with just the word.
--- model ---
 Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna's child and Bhavna is Zoya's mother, so Zoya is Bhavna's child.
Zoya is Bhavna

### fresh-hard-seating-7 (correct: 0)
9 people, Farah, Uma, Vani, Gautam, Prem, Mohan, Aditi, Esha and Shreya, sit in a single row of 9 seats, all facing north. Left and right are from the point of view of the people seated. 'k-th to the right of X' means k seats away on X's right.
1. There are exactly 2 people between Uma and Gautam.
2. Uma sits 5th to the right of Esha.
3. There are exactly 5 people between Prem and Gautam.
4. Gautam sits 5th to the right of Farah.
5. There are exactly 5 people between Shreya and Vani.
6. Vani sits just to the right of Mohan.
How many people are strictly between Gautam and Vani? Give your answer as a single integer.
--- model ---
ah can be in seat 1 or 4 and Gautam can be in seat 4 or 9, so Farah is in seat 4 and Gautam is in seat 9. Then clue 3 cannot hold, so this is ruled out.
So Esha is in seat 3.
Clue 2: Esha is in seat 3; 3 + 5 = 8, so Uma is in seat 8.
Clue 1: Uma is in seat 8; 8 + 3 = 11 (does not exist) or 8 - 3 = 5, so Gautam is in seat 5.
Clue 3: Gautam is in seat 5; 5 + 6 = 11 (does not exist) or 5 - 6 = -1 (does not exist), so Prem is in seat 1.
That leaves Farah in seat 4.
So far: Farah 4, Uma 8, Gautam 5, Prem 1, Esha 3. Open: Vani 2/9; Mohan 6/7/9; Aditi 2/6/7; Shreya 7/9.
Clue 4: Gautam is in seat 5; 5 - 5 = 0 (does not exist), so Farah is in seat 4.
Clue 5: Shreya can be in seat 7 or 9 and Vani can be in seat 2 or 9, so Shreya is in seat 9 and Vani is in seat 3.
That leaves Aditi in seat 2.
Left to right: Prem, Aditi, Esha, Farah, Gautam, Mohan, Vani, Uma, Shreya.
Gautam is in seat 5 and Vani is

### fresh-hard-seating-12 (correct: Rekha)
9 people, Vivek, Akash, Zara, Shreya, Imran, Chirag, Yamini, Sara and Rekha, sit in a single row of 9 seats, all facing north. Left and right are from the point of view of the people seated. 'k-th to the right of X' means k seats away on X's right.
1. Yamini and Zara are not next to each other.
2. Shreya does not sit at either end.
3. Sara sits somewhere to the left of Imran.
4. Akash sits 4th to the right of Shreya.
5. Sara sits just to the right of Chirag.
6. There are exactly 3 people between Yamini and Shreya.
7. There are exactly 2 people between Sara and Rekha.
8. There are exactly 5 people between Vivek and Zara.
Who sits 7th from the left end? Give only the name.
--- model ---
, so Vivek must be in seat 5 or 7.
Suppose Akash were in seat 8. That leaves Yamini in seat 7. That leaves Vivek in seat 5. Then clue 7 cannot hold, so this is ruled out.
So Akash is in seat 7.
That leaves Vivek in seat 5.
That leaves Yamini in seat 8.
So far: Vivek 5, Akash 7, Yamini 8. Open: Zara 1/2; Shreya 3/4; Rekha 4/6/7/9.
Clue 4: Akash is in seat 7; 7 - 4 = 3, so Shreya is in seat 3.
Clue 6: Shreya is in seat 3; 3 + 4 = 7 or 3 - 4 = -1 (does not exist), so Yamini is in seat 7.
Clue 5: Chirag can be in seat 2, 4 or 6 and Sara can be in seat 1, 2, 4 or 6, so Chirag must be in seat 1 or 2 and Sara must be in seat 2 or 3.
Clue 7: Sara can be in seat 2 or 3 and Rekha can be in seat 4, 6 or 9, so Sara is in seat 3 and Rekha is in seat 6.
That leaves Zara in seat 1.
That leaves Chirag in seat 2.
That leaves Imran in seat 4.
Left to right: Zara, Chirag, Shreya, Imran, Vivek, Rekha, Akash

### fresh-hard-seating-15 (correct: 9)
9 people, Kabir, Daksh, Sonia, Amara, Ira, Anil, Hema, Akash and Rekha, sit in a single row of 9 seats, all facing north. Left and right are from the point of view of the people seated. 'k-th to the right of X' means k seats away on X's right.
1. There is exactly one person between Daksh and Akash.
2. There are exactly 4 people between Daksh and Kabir.
3. Sonia sits somewhere to the left of Amara.
4. There are exactly 2 people between Sonia and Rekha.
5. Daksh occupies one of the two end seats.
6. Sonia and Ira are not next to each other.
7. There is exactly one person between Anil and Sonia.
8. There are exactly 5 people between Anil and Amara.
In which position from the left end does Ira sit? Answer with just the integer.
--- model ---
t in seat 2.
Suppose Anil were in seat 7. That leaves Amara in seat 9. That leaves Daksh in seat 1. Then clue 1 cannot hold, so this is ruled out.
So Anil is in seat 3.
Clue 7: Anil is in seat 3; 3 + 2 = 5 or 3 - 2 = 1, so Sonia must be in seat 1 or 5.
Clue 4: Sonia can be in seat 1 or 5 and Rekha can be in seat 5, 6 or 9, so Rekha must be in seat 2 or 8.
Clue 6: Sonia can be in seat 1 or 5 and Ira can be in seat 4, 5, 6, 7 or 8, so Ira is not in seat 5.
Clue 8: Anil is in seat 3; 3 + 6 = 9 or 3 - 6 = -3 (does not exist), so Amara is in seat 9.
That leaves Akash in seat 7.
So far: Amara 9, Akash 7, Anil 3. Open: Kabir 4/6; Daksh 1/9; Sonia 1/5; Ira 4/6/8; Rekha 2/8.
Clue 1: Akash is in seat 7; 7 + 2 = 9 or 7 - 2 = 5, so Daksh is in seat 1.
That leaves Sonia in seat 5.
Clue 2: Daksh is in seat 1; 1 + 5 = 6 or 1 - 5 = -4 (does not exist), so Kabir is in seat 6.
Clue 4: Sonia is in seat 5; 

### fresh-hard-seating-17 (correct: Ritu)
9 people, Sahil, Esha, Mohan, Hema, Neha, Aditi, Lata, Leo and Ritu, sit in a single row of 9 seats, all facing north. Left and right are from the point of view of the people seated. 'k-th to the right of X' means k seats away on X's right.
1. There is exactly one person between Leo and Ritu.
2. Hema sits somewhere to the left of Neha.
3. Hema is not 4th from the left end.
4. Lata and Neha are not next to each other.
5. Esha sits somewhere to the left of Aditi.
6. Leo sits somewhere to the left of Lata.
7. There are exactly 2 people between Lata and Sahil.
8. Lata sits somewhere to the left of Sahil.
9. There are exactly 2 people between Neha and Aditi.
10. Sahil does not sit at either end.
11. Esha sits 4th to the right of Leo.
12. Esha and Aditi are not next to each other.
Who sits 3rd from the left end? Answer with just the name.
--- model ---
 were in seat 5. Clue 9: Aditi is in seat 5; 5 + 3 = 8 or 5 - 3 = 2, so Neha is in seat 8. Clue 12: Aditi is in seat 5, so Esha is in seat 2. Then clue 11 cannot hold, so this is ruled out.
Clue 9: Neha must be in seat 2, 3 or 4.
Clue 2: Hema must be in seat 1, 2 or 3.
Clue 3: Hema must be in seat 1 or 2.
Clue 9: Aditi must be in seat 1, 6 or 9.
Suppose Aditi were in seat 9. Clue 9: Aditi is in seat 9; 9 + 3 = 12 (does not exist) or 9 - 3 = 6, so Neha is in seat 6. Clue 12: Aditi is in seat 9, so Esha is in seat 1. That leaves Hema in seat 2. Then clue 11 cannot hold, so this is ruled out.
So Aditi is in seat 6.
Clue 9: Aditi is in seat 6; 6 + 3 = 9 or 6 - 3 = 3, so Neha is in seat 3.
Clue 7: Lata must be in seat 4 or 7 and Sahil must be in seat 1, 4 or 7.
Clue 11: Leo must be in seat 1, 2 or 8 and Esha must be in seat 5 or 6.
Clue 1: Ritu must be in seat 4, 5 or 7.
So far: Neha 3, Aditi
