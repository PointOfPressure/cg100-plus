ref: aqa DG7, edexcel FP2 1.2, ocr 8.03c, mei Xa2
group: Discrete: Groups, edexcel Groups, ocr Groups, mei Groups
option: Discrete, edexcel FP2, ocr Additional Pure, mei Extra Pure
find: ocr 8.03d, ocr 8.03h
find: group axioms closure associativity identity inverses abelian finite infinite order period of an element cyclic symmetries of a regular polygon dihedral aqa DG8 DG9 ocr 8.03e 8.03g mei Xa3 Xa4 edexcel FP2 1.3
find: show that the set forms a group under, state the conditions necessary to form a group, find the order of G, explain why it is not a group

# Groups

A set G with a binary operation ∗ is a **group** if:
1. **Closure:** a ∗ b is in G for all a, b in G
2. **Associativity:** $(a∗b)∗c=a∗(b∗c)$
3. **Identity:** there is an e in G with $a∗e=e∗a=a$
4. **Inverses:** each a has an $a^(-1)$ in G with $a∗a^(-1)=a^(-1)∗a=e$
+ All four, each with a reason. Only one has to fail to say "not a group".
**Abelian:** also commutative.

## Example: is it a group?
{1, 2, 3, 4} with ×₅
1. Closed: the table has only 1, 2, 3, 4.
2. Multiplication mod 5 is associative.
3. Identity 1.
4. $1^(-1)=1$, $2^(-1)=3$, $3^(-1)=2$, $4^(-1)=4$
**A group**, and abelian. But {1, 2, 3} with ×₄: 2 × 2 = 0, not in it: **not closed**.
| Not a group | Why |
|---|---|
| integers, × | 2 has no inverse |
| integers, − | not associative |
| odd integers, + | not closed: 1 + 1 = 2 |
| real numbers, × | 0 has no inverse |

## Order
find: order of an element period of an element

Order of a group :: how many elements it has
Order (period) of an element a :: the smallest n ≥ 1 with $a^n=e$
In ×₅ the powers of 2 are $2^1=2$, $2^2=4$, $2^3=3$, $2^4=1$: order **4**. 4² = 1: order **2**.
Self-inverse: a² = e. The identity is the only element of order 1.

## Latin square
find: Latin square property explain why the table can't be a group

In a group's table each element stands **once** in every row and column. That fills gaps. (A Latin square need not be a group.)
**Why:** $a∗x=a∗y$, times $a^(-1)$ on the left: x = y.

## Cyclic
find: cyclic group generator aqa DG11

All elements are powers of one element g, a **generator**: G = ⟨g⟩. ×₅ on {1, 2, 3, 4} is ⟨2⟩, also ⟨3⟩.
+ To prove it: write down all the powers. Or: "it has an element whose order is the order of the group".
- Every cyclic group is abelian. A group of **prime** order is cyclic: every element but e generates it.
- In a cyclic group of order n, $g^k$ is a generator when k and n have no common factor.

## Symmetries of a polygon
find: symmetries of an equilateral triangle square rotations reflections dihedral group

A regular n-gon has **2n** symmetries: n rotations (with e), n reflections. Not abelian. The rotations alone: cyclic, order n.
```fig 120
poly 90 16 40 104 140 104 fill:blue
step 1
text 90 8 "A" c
text 30 110 "C" c
text 150 110 "B" c
cap **e**: nothing moves
step 2
text 90 8 "C" c
text 30 110 "B" c
text 150 110 "A" c
arc 90 72 16 -24 90 blue thick
arrow 106 73 103 82 blue thick
cap **r**: turn through 120° clockwise. r³ = e
step 3
text 90 8 "A" c
text 30 110 "B" c
text 150 110 "C" c
line 90 14 90 112 red dash
cap **q**: reflection in the vertical line. q² = e
step 4
text 90 8 "B" c
text 30 110 "C" c
text 150 110 "A" c
line 40 104 118 58 red dash
cap A reflection too. The six: e, r, r², q, qr, qr²
step
text 210 30 "orders"
text 210 48 "e: 1"
text 210 64 "r, r²: 3"
text 210 80 "3 reflections: 2"
```
rq = qr², not qr: the order matters.

@ edexcel
## Permutations
find: permutation group S3 symmetric group two-row notation product of permutations

A permutation says where each number goes. All permutations of n things: a group of order **n!**, combined one after the other.
```fig 58
text 60 10 "p" c
text 60 28 "1 2 3" c
text 60 46 "2 3 1" c
text 160 10 "q" c
text 160 28 "1 2 3" c
text 160 46 "2 1 3" c
text 260 10 "pq" c blue
text 260 28 "1 2 3" c blue
text 260 46 "3 2 1" c blue
```
**pq: q first, then p.** 1 → 2 → 3, 2 → 1 → 2, 3 → 3 → 1.
qp takes 1, 2, 3 to 1, 3, 2: not abelian.
- Inverse: swap the rows. Order: how often until all are back: p³ = e, q² = e.
- n = 3: the same structure as the symmetries of a triangle.
@ all

## Go on
[Check a table](solve:Further: Groups, Cayley Table)
[Subgroups](note:DG10)
[Same structure?](note:DG12)
