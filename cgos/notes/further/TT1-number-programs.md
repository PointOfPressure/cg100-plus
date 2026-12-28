ref: mei TT1
boards: mei
group: Pure with Technology: Number Theory
option: mei Pure with Technology
find: program number theory python Euler's totient function phi Euler's theorem Wilson's theorem Pell's equation Pythagorean triples Diophantine equation prime test unique factorisation mei TT2 TT3 TT6 TT7 TT8 TT9 TT10 pells wilsons
find: create a program to find the solutions, write out your program in full, explain a limitation of the program, use Euler's theorem to find the remainder

# Number Theory Programs

$$a^(φ(n))≡1$$
**Euler:** (mod n), a and n coprime.
$$a^(p-1)≡1$$
**Fermat:** (mod p), p prime, not a factor of a.
$$(p-1)!≡-1$$
**Wilson:** (mod p), exactly when p is prime.

**φ(n)**: how many of 1 to n are coprime to n. φ(p) = p − 1.

## A program for φ
find: totient program python gcd

```code
from math import gcd
def phi(n):
    c = 0
    for m in range(1, n + 1):
        if gcd(m, n) == 1:
            c = c + 1
    return c
print(phi(1000))
```
φ(12) = 4, φ(100) = 40, φ(1000) = **400**.
By hand: n × $(1-1/p)$ for each prime factor p. For 1000 these are 2 and 5:
$$1000×1/2×4/5$$
**$$=400$$**

## Last digits with Euler
find: last two digits of a power

Last two digits of $7^2026$:
1. φ(100) = 40, so $7^40≡1$ (mod 100)
2. 2026 = 40 × 50 + 26, so $7^2026≡7^26$
3. $7^4=2401≡1$ and 26 = 4 × 6 + 2
4. $7^26≡7^2$ = **49**
+ An answer mod n is one of 0 to n − 1: write 2, not 16 (mod 7).

## Search for whole numbers
find: brute force search for solutions nested loops pell's equation

x² − 2y² = 1 (**Pell**), x below 1000:
```code
for x in range(1, 1000):
    for y in range(1, x):
        if x*x - 2*y*y == 1:
            print(x, y)
```
(3, 2), (17, 12), (99, 70), (577, 408).
From one solution to more: $(3+2√2)^n=x+y√2$, so the next is **(3x + 4y, 2x + 3y)**. For every n that isn't a square there are infinitely many.
$x/y$ is close to $√2$: $577/408=1.414216$.

## Pythagorean triples
find: x^2 + y^2 = z^2 primitive triples

```code
N = 30
for a in range(1, N):
    for b in range(a, N):
        for c in range(b, N + 1):
            if a*a + b*b == c*c:
                print(a, b, c)
```
b starts at a: each triple comes once. All primitive ones (no common factor): $m^2-n^2$, 2mn, $m^2+n^2$, with m > n coprime and one of them even.

## Is it prime?
```code
def prime(n):
    if n < 2: return False
    d = 2
    while d*d <= n:
        if n % d == 0: return False
        d = d + 1
    return True
```
Factors come in pairs, one of them ≤ $√n$: stop there.

## Limits of a program
find: limitation of a short program improve the program

- It only looks **up to a limit**: finding nothing is no proof.
- Three loops: twice N, 8 times as long. Better: two loops, and work out the third number.
- Decimals are rounded: test with **whole numbers** (x*x == n), not with sqrt.
- The same solution twice: start the inner loop at the outer number.

## Prove it
find: prove there are no integer solutions modulo 4

Look at both sides modulo 3, 4 or 8. Squares are 0 or 1 (mod 4), so x² + y² = 4k + 3 has no whole solutions.
Every whole number > 1 is a product of primes in **one** way only (order aside).

## Go on
[Congruences](note:FP2 5.3)
[Fermat](note:FP2 5.4)
