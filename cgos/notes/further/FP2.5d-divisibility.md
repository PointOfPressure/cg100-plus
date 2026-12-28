ref: edexcel FP2 5.5, ocr 8.02b
boards: edexcel ocr
group: Number Theory
option: edexcel FP2, ocr Additional Pure
find: divisibility tests divisible by 2 3 4 5 6 8 9 10 11 digit sum alternating sum ocr 8.02c test for 7 13 17
find: prove the divisibility test for 11, find the missing digits so that the number is divisible by

# Divisibility Tests

| By | Test |
|---|---|
| 2, 5, 10 | last digit |
| 4 | the last **two** digits, as a number |
| 8 | the last **three** |
| 3, 9 | sum of the digits |
| 6 | by 2 **and** 3 |
| 11 | digits with **+ − + −** from the right: 0 or a multiple of 11 |

91 828: 8 − 2 + 8 − 1 + 9 = 22, so 11 divides it.

## Prove one
find: show that a number is divisible by 9 if and only if the sum of its digits

$N=a+10b+100c+...$
- **9 (and 3):** 10 ≡ 1, so $N≡a+b+c+...$
- **11:** 10 ≡ −1, so $N≡a-b+c-...$
- **4:** 100 ≡ 0, so $N≡a+10b$
The remainder is the same too, so "if and only if" comes for free.

## By 36, 72, …
Split into factors with no common factor: 36 = 4 × 9, 72 = 8 × 9.
- 36 = 6 × 6 doesn't do: 12 passes the test for 6.
@ ocr

## Other primes
find: algorithmic test for divisibility by 7 13 17 19 23

N = 10a + b (b the last digit). Find k with 10k ≡ 1 (mod p). Then p divides N exactly when it divides **a + kb**.
| p | Use | p | Use |
|---|---|---|---|
| 7 | a − 2b | 31 | a − 3b |
| 13 | a + 4b | 37 | a − 11b |
| 17 | a − 5b | 41 | a − 4b |
| 19 | a + 2b | 43 | a + 13b |
| 23 | a + 7b | 47 | a − 14b |
| 29 | a + 3b | | |

**Proof for 7:**
$$10a+b=10(a-2b)+21b$$
7 divides 21b, and hcf(10, 7) = 1.
1001: 100 − 2 = 98, 9 − 16 = −7: divisible by 7.
@ all

## Go on
[Work one out](solve:Further: Divisibility, Digits)
[Congruences](note:FP2 5.3)
