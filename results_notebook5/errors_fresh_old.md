| split | family | right | wrong reasoning | wrong format | no answer line | ran out of tokens |
|---|---|---|---|---|---|---|
| harder | arith | 26 | 4 | 0 | 0 | 0 |
| harder | blood | 24 | 6 | 0 | 0 | 0 |
| harder | calendar | 21 | 9 | 0 | 0 | 0 |
| harder | coding | 4 | 26 | 0 | 0 | 0 |
| harder | direction | 23 | 7 | 0 | 0 | 0 |
| harder | scheduling | 8 | 21 | 0 | 0 | 1 |
| harder | seating | 8 | 21 | 0 | 0 | 1 |
| harder | series | 27 | 3 | 0 | 0 | 0 |
| seen | arith | 48 | 12 | 0 | 0 | 0 |
| seen | blood | 48 | 12 | 0 | 0 | 0 |
| seen | calendar | 22 | 37 | 0 | 0 | 1 |
| seen | coding | 22 | 38 | 0 | 0 | 0 |
| seen | direction | 45 | 15 | 0 | 0 | 0 |
| seen | scheduling | 28 | 32 | 0 | 0 | 0 |
| seen | seating | 26 | 34 | 0 | 0 | 0 |
| seen | series | 41 | 19 | 0 | 0 | 0 |
| unseen | grid_paths | 35 | 5 | 0 | 0 | 0 |
| unseen | height_order | 22 | 18 | 0 | 0 | 0 |
| unseen | missing_digit | 36 | 4 | 0 | 0 | 0 |
| unseen | plate_stack | 30 | 10 | 0 | 0 | 0 |
| unseen | pour | 34 | 6 | 0 | 0 | 0 |
| unseen | word_edit | 4 | 35 | 0 | 0 | 1 |

## Examples: wrong reasoning

### blood-df9178790685 (correct: aunt)
Consider these statements about the members of a joint family. Divya is the wife of Ishaan. Ishaan is the brother of Zoya. Zoya is the mother of Suresh. Assume every marriage is between a man and a woman, nobody has married more than once, there are no step- or half-relations, and there are no family links other than those implied by the statements. What is Divya to Suresh? Complete the sentence "Divya is Suresh's ____." Choose one word from: father, mother, son, daughter, brother, sister, grandfather, grandmother, grandson, granddaughter, uncle, aunt, nephew, niece, husband, wife, cousin, father-in-law, mother-in-law, son-in-law, daughter-in-law, brother-in-law, sister-in-law. Answer with just the word.
--- model ---
Chain of links: Divya - Ishaan - Zoya - Suresh.
Ishaan is Zoya's brother and Zoya is Suresh's mother, so Ishaan is Suresh's mother.
Divya is Ishaan's wife and Ishaan is Suresh's mother, so Divya is Suresh's mother's wife, i.e. Suresh's mother-in-law.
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
Compare with squares: 3 = 2^2 - 1, 4 = 3^2 - 5, 8 = 4^2 - 8, 15 = 5^2 - 10, 25 = 6^2 - 11, 38 = 7^2 - 13.
Rule: the terms inside the squareroot signs are perfect squares (1^2, 2^2, 3^2, ...) and the constants decrease by 1 each time.
Next: 8^2 - 16 = 64 - 16 = 48.
So the next term is V48.
ANSWER: V48

### calendar-272f1ba08884 (correct: Monday)
Given that 6 September 2024 is a Friday, find the day of the week of 13 January 2025. Use the Gregorian calendar. Answer with just the day of the week.
--- model ---
Days from 6 September 2024 to 13 January 2025: 13 (rest of Sep) + 31 (Oct) + 30 (Nov) + 31 (Dec) + 13 (Jan) = 128 days.
128 = 7 x 18 + 2, so 2 odd days.
Count 2 forward from Friday: 1 Saturday, 2 Sunday. 13 January 2025 is 2 days after Friday in the week: Sunday.
ANSWER: Sunday

### calendar-adefeebd39c9 (correct: 19)
In a 31-day month, the 1st falls on a Tuesday. On what date does the 3rd Saturday of the month fall? Answer with just the integer.
--- model ---
The 1st is a Tuesday, so the first Saturday is the 4th (3 days later).
Saturdays fall on: 4, 11, 18, 25 (the month has 31 days).
The 3rd Saturday is the 18th.
ANSWER: 18

### arith-7d4dccdfc027 (correct: 45)
In the 21st innings of the season, Pooja scored 85 runs, which raised the batting average by 2 runs. Pooja was out in every innings. What is the batting average after the 21st innings? Answer with just the integer.
--- model ---
Let the batting average before the 21st innings be $ x $.  
Then, the total runs scored before the 21st innings is $ 21x $.  

After the 21st innings, Pooja scored 85 runs, so the total runs scored is $ 21x + 85 $.  

The batting average after the 21st innings is:  
$$
\frac{21x + 85}{22}
$$

We are told that this average is 2 runs higher than the previous average:  
$$
\frac{21x + 85}{22} = x + 2
$$

Multiply both sides by 22:  
$$
21x + 85 = 22x + 44
$$

Subtract $ 21x $ from both sides:  
$$
85 = x + 44
$$

Subtract 44 from both sides:  
$$
x = 41
$$

Now, the batting average after the 21st innings is:  
$$
x + 2 = 41 + 2 = 43
$$

ANSWER: 43

## Examples: ran out of tokens

### calendar-52a259cb6433 (correct: 2062)
Varun wants to reuse a 2051 wall calendar. What is the first year after 2051 whose calendar is exactly the same as that of 2051? Use the Gregorian calendar. Answer with just the integer.
--- model ---
7:1 (total 40), 2078:2 (total 42), 2079:1 (total 43), 2080:2 (total 45), 2081:1 (total 46), 2082:2 (total 48), 2083:1 (total 49), 2084:2 (total 51), 2085:1 (total 52), 2086:2 (total 54), 2087:1 (total 55), 2088:2 (total 57), 2089:1 (total 58), 2090:2 (total 60), 2091:1 (total 61), 2092:2 (total 63), 2093:1 (total 64), 2094:2 (total 66), 2095:1 (total 67), 2096:2 (total 69), 2097:1 (total 70), 2098:2 (total 72), 2099:1 (total 73), 2100:2 (total 75), 2101:1 (total 76), 2102:2 (total 78), 2103:1 (total 79), 2104:2 (total 81), 2105:1 (total 82), 2106:2 (total 84), 2107:1 (total 85), 2108:2 (total 87), 2109:1 (total 88), 2110:2 (total 90), 2111:1 (total 91), 2112:2 (total 93), 2113:1 (total 94), 2114:2 (total 96), 2115:1 (total 97), 2116:2 (total 99), 2117:1 (total 100), 2118:2 (total 102), 2119:1 (total 103), 2120:2 (total 105), 2121:1 (total 106), 2122:2 (total 108), 2123:1 (total 109), 212

### fresh-hard-seating-26 (correct: Vikas)
8 friends, Naina, Uma, Tara, Elena, Leo, Mohan, Daksh and Vikas, sit evenly spaced around a circular table, all facing the centre.
1. Elena sits 3rd to the right of Mohan.
2. Elena sits immediately to the right of Uma.
3. Tara sits 4th to the left of Elena.
4. Naina and Vikas are not neighbours.
5. Daksh sits 2nd to the right of Uma.
6. Uma sits 3rd to the left of Vikas.
Who sits 2nd to the right of Elena? Answer with just the name.
--- model ---
not in seat 3.
Clue 2: Elena is not in seat 2.
Clue 1: Mohan is not in seat 2.
Suppose Daksh were in seat 2. Clue 5: Daksh is in seat 2; 2 - 2 = 0, plus 8 = 8, so Uma is in seat 8. Clue 2: Uma is in seat 8; 8 - 1 = 7, so Elena is in seat 7. Then clue 1 cannot hold, so this is ruled out.
Clue 5: Uma is not in seat 8.
Clue 2: Elena is not in seat 7.
Clue 1: Mohan is not in seat 1.
Clue 3: Tara is not in seat 4.
Suppose Daksh were in seat 3. Clue 5: Daksh is in seat 3; 3 - 2 = 1, so Uma is in seat 1. Then clue 2 cannot hold, so this is ruled out.
Clue 5: Uma is not in seat 1.
Clue 2: Elena is not in seat 6.
Clue 1: Mohan is not in seat 5.
Suppose Daksh were in seat 4. Clue 5: Daksh is in seat 4; 4 - 2 = 2, so Uma is in seat 2. Clue 2: Uma is in seat 2; 2 - 1 = 1, so Elena is in seat 1. Then clue 1 cannot hold, so this is ruled out.
Clue 5: Uma is not in seat 2.
Clue 2: Elena is not in seat 

### fresh-hard-scheduling-12 (correct: Vani)
Jaya, Mira, Lata, Hema, Zara and Vani each give exactly one talk, one per day, from Monday to Saturday. They are held in different cities: Mysuru, Madurai, Guwahati, Surat, Patna and Nagpur. The talks are on different subjects: Biology, Economics, Geography, History, Music and Physics. 'Exactly k days between' counts the days strictly in between.
1. Lata's talk is on the day immediately before the Biology talk.
2. There are exactly 2 days between the History talk and Hema's talk.
3. There are exactly 4 days between the talk in Surat and the talk in Mysuru.
4. The Geography talk is on the day immediately before Jaya's talk.
5. The Physics talk is on the day immediately before the Music talk.
6. The Economics talk is on the day immediately before Zara's talk.
7. The talk in Patna is on the day immediately before Jaya's talk.
8. There are exactly 2 days between Lata's talk and Vani's talk.
9. Lata's talk is on an earlier day than the Physics talk.
10. There are exactly 3 days between the talk in Madurai and Hema's talk.
11. Mira's talk is on an earlier day than the talk in Guwahati.
12. The Geography talk is on an earlier day than the talk in Mysuru.
Who gives the talk in Patna? Give only the name.
--- model ---
usic talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That leaves the Music talk on Thursday.
That leaves the Physics talk on Wednesday.
That

### fresh-new-word_edit-32 (correct: TPPENAL)
Start with the word PLANET. Do these steps in order, each on the result of the step before: swap the first and the last letter; write the last letter once more at the end; move the first letter to the end; write the letters in reverse order. What is the result? Answer with just the term, no spaces.
--- model ---
"TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" = "TEPLAN" + "T" =
