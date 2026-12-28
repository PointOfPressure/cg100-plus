ref: aqa DG1, edexcel FP2 1.1, ocr 8.03a, mei Xa1
group: Discrete: Groups, edexcel Groups, ocr Groups, mei Groups
option: Discrete, edexcel FP2, ocr Additional Pure, mei Extra Pure
find: binary operation commutative commutativity associative associativity identity element inverse Cayley table composition table modular arithmetic mod n closure closed aqa DG2 DG3 DG4 DG5 DG6 ocr 8.03b
find: show that the operation is commutative, determine whether is associative, prove that is the identity element, find the inverse of, complete the Cayley table

# Binary Operations

A **binary operation** ∗ on a set S takes two elements of S and gives one answer. If all answers are in S, S is **closed** under ∗.
| Property | Show |
|---|---|
| **commutative** | $a∗b=b∗a$ |
| **associative** | $(a∗b)∗c=a∗(b∗c)$ |
| **identity e** | $a∗e=a*" and "*e∗a=a$ |
| **inverse of a** | $a∗b=e*" and "*b∗a=e$ |
All of them for **every** element of S.

## Prove or disprove
find: fully justify, counter-example

- **True:** letters, both sides worked out until they are the same.
- **False:** **one** example with numbers. $(5-3)-1=1$ but $5-(3-1)=3$: subtraction isn't associative.
! Showing it for a few numbers: no proof.
Known: matrix multiplication and doing one function after another are associative, but usually not commutative. + and × are both.

## Worked example
find: x*y = x + y + xy

$x∗y=x+y+xy$ on the real numbers except −1.
1. **Commutative:** $y∗x=y+x+yx=x∗y$, as + and × are.
2. **Associative:** $x∗(y∗z)$ gives the same as
$$(x∗y)∗z=x+y+z+xy+xz+yz+xyz$$
3. **Identity:** x ∗ e = x gives $e+xe=0$, so $e(1+x)=0$ for all x: **e = 0**
4. **Inverse:** $x+y+xy=0$ gives
**$$y=-x/(1+x)$$**
+ Elements can be pairs or matrices: the same steps. For an inverse write (a, b) ∗ (x, y) = e and solve for x and y.
+ Not commutative? Then check e and the inverse on **both** sides.

## Cayley table
find: Cayley table modulo multiplication table of remainders

Row first, then column: a ∗ b is in row a, column b.
{1, 2, 3, 4} under multiplication mod 5:
| ×₅ | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| **1** | 1 | 2 | 3 | 4 |
| **2** | 2 | 4 | 1 | 3 |
| **3** | 3 | 1 | 4 | 2 |
| **4** | 4 | 3 | 2 | 1 |

- **Closed:** only elements of the set in it.
- **Identity:** its row and column repeat the headings.
- **Inverse:** find e in a's row: 2 × 3 = 1, so $2^(-1)=3$.
- **Commutative:** symmetric about the diagonal.
- Associative can't be seen in a table.

## Modular arithmetic
find: integers modulo n remainder

a +ₙ b, a ×ₙ b: add or multiply, keep the **remainder** after dividing by n. 4 ×₅ 3 = 12 − 10 = 2.

@ mei
## Sets
find: mei XS1 XS2, set notation set difference complement empty set subset rational irrational numbers

| Write | Meaning |
|---|---|
| N, Z, Q, R, C | 1, 2, 3 …; integers; fractions; real; complex numbers |
| x ∈ A | x is in A |
| A ⊆ B | everything in A is in B (A = B allowed) |
| A ⊂ B | the same, but A ≠ B |
| A′, A \ B | not in A; in A but not in B |
| ∅ | the empty set, a subset of every set |
| n(A) | how many elements A has |

Rational + irrational is always **irrational**. Irrational + irrational can be either: $√2+(1-√2)=1$.
@ all

## Go on
[Work one out](solve:Further: Binary Operation a*b)
[A table](solve:Further: Groups, Cayley Table)
[Groups](note:DG7)
