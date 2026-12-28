ref: edexcel FP2 5.3, ocr 8.02e, mei TT4
boards: edexcel ocr mei
group: Number Theory, mei Pure with Technology: Number Theory
option: edexcel FP2, ocr Additional Pure, mei Pure with Technology
find: congruence congruent modulo n modular arithmetic residue remainder linear congruence ax = b (mod n) multiplicative inverse edexcel FP2 5.6 ocr 8.02f 8.02g 8.02h simultaneous quadratic residue
find: solve the congruence equation, find the least positive residue, explain why the congruence has no solutions, find the multiplicative inverse of a modulo n

# Congruences

**a ≡ b (mod n)**: n divides a − b, so a and b leave the same remainder.
| If a ≡ b and c ≡ d | then |
|---|---|
| add, subtract | a ± c ≡ b ± d |
| multiply | ac ≡ bd |
| power | $a^k≡b^k$ |

- Dividing isn't allowed like that: ka ≡ kb (mod n) gives a ≡ b (mod **n/hcf(k, n)**).

## Large powers
find: find the remainder when 3^100 is divided by 7

Find a small power that is ±1, or square again and again. $2^10$ (mod 11): $2^5=32≡-1$, so $2^10≡1$.

## ax ≡ b (mod n)
find: condition for a solution, number of solutions

Solutions exist exactly when **hcf(a, n) divides b**. Then there are hcf(a, n) of them mod n.
**hcf = 1:** multiply by the inverse of a.
7x ≡ 3 (mod 19)
1. Euclid: $1=3×19-8×7$
2. So the inverse of 7: $7^(-1)≡-8≡11$ (mod 19)
3. x ≡ 3 × 11 = 33 ≡ **14** (mod 19)
+ Check: $7×14=98=5×19+3$

**hcf > 1:** 6x ≡ 9 (mod 15): 3 divides 9. Divide **all** by 3: 2x ≡ 3 (mod 5), x ≡ 4 (mod 5): x ≡ **4, 9, 14** (mod 15).
6x ≡ 8 (mod 15): 3 doesn't divide 8: **no solution**.
@ ocr

## Two at once
find: simultaneous linear congruences Chinese remainder theorem

x ≡ 1 (mod 4), x ≡ 3 (mod 7)
1. x = 1 + 4k
2. 1 + 4k ≡ 3 (mod 7): 4k ≡ 2, k ≡ 4
3. x ≡ **17** (mod 28)

## Quadratic residues
find: quadratic residues, prove that the equation has no integer solutions

What squares can leave mod n. Mod 7: 0, 1, 4, 2. So x² ≡ 3 (mod 7) has **no** solution, and x² = 7y + 3 has none in whole numbers.
Mod 4: 0, 1. Mod 8: 0, 1, 4.
x² ≡ a (mod p), p an odd prime, a not 0: two solutions ±x, or none.
@ all

## Go on
[Work one out](solve:Further: Congruences, mod n)
@ edexcel ocr
[Euclid](note:FP2 5.1)
@ all
[Fermat](note:FP2 5.4)
