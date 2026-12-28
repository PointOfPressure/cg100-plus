ref: edexcel FP2 5.1, ocr 8.02d
boards: edexcel ocr
group: Number Theory
option: edexcel FP2, ocr Additional Pure
find: division theorem Euclidean algorithm highest common factor hcf gcd Bezout's identity back substitution coprime prime Euclid's lemma edexcel FP2 5.2 ocr 8.02i 8.02j 8.02k euclids bezouts
find: use the Euclidean algorithm to find the highest common factor, find integers a and b such that

# Euclid's Algorithm

**Division:** a = qb + r with 0 ≤ r < b, in only one way.
Each hcf(a, b) = hcf(b, r). Go on until r = 0: the **last remainder that isn't 0** is the hcf.

## Worked example
hcf(1071, 462)
1. 1071 = 2 × 462 + 147
2. 462 = 3 × 147 + **21**
3. 147 = 7 × 21 + 0
hcf = **21**

## Bezout's identity
find: Bezout's identity back substitution, find x and y with ax + by = hcf

There are whole numbers x, y with **ax + by = hcf(a, b)**. Go back up the lines:
1. $21=462-3×147$
2. Put 147 in:
$$21=462-3×(1071-2×462)$$
3. Collect:
**$$21=7×462-3×1071$$**
! Multiplying the brackets out into one number. Keep 1071 and 462 as they are.
+ Check with the calculator: 3234 − 3213 = 21.
ax + by = c has whole solutions exactly when the hcf divides c. All others: add b/h to x and take a/h from y.

## Coprime
find: show that two expressions are coprime, relatively prime, Euclid's lemma

hcf = 1: **coprime**. If d divides b and c, it divides **bx + cy** for all whole x, y.
**Show** that 5n + 3 and 3n + 2 are coprime: a common factor d also divides
$$5(3n+2)-3(5n+3)=1$$
so d = 1.
**Euclid's lemma:** a divides rs and hcf(a, r) = 1, then a divides s.
**Fundamental theorem:** each whole number above 1 is a product of primes in one way only.

## Go on
[Work one out](solve:Further: Euclid's Algorithm, HCF)
[Congruences](note:FP2 5.3)
