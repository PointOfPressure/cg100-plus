ref: edexcel FP2 5.4, ocr 8.02l, mei TT5
boards: edexcel ocr mei
group: Number Theory, mei Pure with Technology: Number Theory
option: edexcel FP2, ocr Additional Pure, mei Pure with Technology
find: Fermat's little theorem a^(p-1) = 1 mod p order of a modulo p pseudoprime least positive residue ocr 8.02m 8.02n 8.02o fermats
find: use Fermat's little theorem to find the remainder, find the order of 2 modulo 7

# Fermat's Little Theorem

For **p prime**, and p not a factor of a:
$$a^(p-1)≡1$$ learn
(mod p). For every a: $a^p≡a$ (mod p).

## Worked example
$3^100$ (mod 7)
1. 7 is prime and doesn't divide 3: $3^6≡1$
2. 100 = 16 × 6 + 4
3. $3^100=(3^6)^16×3^4$
4. $≡1^16×81$, so **4**
+ Say "7 is prime, 7 doesn't divide 3".
! Using p as the power: $3^7≡3$, not 1.
- For n not prime it needn't be true.

## Inverse
$a^(p-2)$ is the inverse of a mod p.
$3^(-1)$ (mod 7): $3^5=243≡5$
@ ocr

## Order of a
find: order of a modulo p is a factor of p-1

Order :: the smallest n ≥ 1 with $a^n≡1$ (mod p)
It is always a factor of p − 1. 2 (mod 7): 2, 4, 1: order **3**. To find it test only the factors of p − 1.

## Not only for primes
find: pseudo-prime converse of Fermat's little theorem is false

$2^340≡1$ (mod 341), but 341 = 11 × 31. So the theorem **can't prove** that a number is prime. 341 is a **pseudo-prime** to base 2. It can prove that one is **not** prime.

## Sum to a power
find: (a+b)^p = a^p + b^p mod p binomial

$(a+b)^p≡a^p+b^p$ (mod p): p divides every ᵖCᵣ in between.
@ all

## Go on
[Work one out](solve:Further: Remainders, Fermat)
[Congruences](note:FP2 5.3)
