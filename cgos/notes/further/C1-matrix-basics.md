ref: aqa C1, edexcel 3.1, ocr 4.03b, mei Pm1
group: Matrices
find: ocr 4.03a, ocr 4.03c
find: add subtract multiply matrices conformable order of a matrix scalar identity matrix zero matrix not commutative matrixes AB BA
find: aqa C2 work out AB, find the value of k such that, which products exist

# Matrix Arithmetic

Multiply **row by column**. AB exists only if A has as many **columns** as B has **rows**. AB is usually not BA.

## Multiplying
find: how to multiply matrices, size of the product

m rows and n columns: the **order** is m × n. (m × **n**)(**n** × p) gives m × p. The two inside numbers must match.
```fig 84
grid 20 10 26 36 36
row "1" "2" fill:blue bold
row "3" "4"
grid 112 10 26 36 36
row "0" "1"
row "2" "5"
line 18 8 12 8 12 64 18 64
line 94 8 100 8 100 64 94 64
line 110 8 104 8 104 64 110 64
line 186 8 192 8 192 64 186 64
text 200 36 "="
grid 222 10 26 48 48
row "4" "11" fill:green bold
row "8" "23"
line 220 8 214 8 214 64 220 64
line 320 8 326 8 326 64 320 64
text 12 76 "Top left: 1 × 0 + 2 × 2 = 4.  Top right: 1 × 1 + 2 × 5 = 11"
```
! Multiplying entry by entry.

## Special matrices
find: identity matrix I, zero matrix 0, transpose of a matrix M^T

| | |
|---|---|
| I, identity | 1s down the diagonal, 0s elsewhere. AI = IA = A |
| 0, zero | all 0s. A + 0 = A, A0 = 0 |
| kA | every entry × k |
@ aqa
**Transpose** $M^T$: the rows become the columns. $(AB)^T=B^T*A^T$, the other way round.
@ all

## Algebra of matrices
find: (A+B)^2 expand matrices, associative, distributive

$(AB)C=A(BC)$ and $A(B+C)=AB+AC$. But
$$(A+B)^2=A^2+AB+BA+B^2$$
! Writing 2AB. That needs AB = BA.
- AB = 0 does **not** mean A = 0 or B = 0.

## Go on
[Work one out](solve:Further: Matrices)
[Inverses](note:C6)
