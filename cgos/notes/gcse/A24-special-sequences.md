ref: A24
group: A: Algebra
find: fibonacci sequence geometric progression triangular numbers square numbers cube numbers common ratio surd special sequences
find: write down the name of the sequence, fibonacci type sequence with a and b, geometric progression with surds, find the common ratio

# Special Sequences

| Name | Terms | nth term |
|---|---|---|
| square | 1, 4, 9, 16 | n² |
| cube | 1, 8, 27, 64 | n³ |
| triangular | 1, 3, 6, 10, 15 | $(n(n+1))/2$ |
| powers of 2 | 2, 4, 8, 16 | $2^n$ |
| arithmetic | same step, + d | linear |
| geometric | same factor, × r | $r^n*" in it"$ |
| Fibonacci | 1, 1, 2, 3, 5, 8 | add the last two |

## Geometric
find: common ratio, next term of a geometric progression, surds

Ratio r = a term ÷ the one before.
> 3, $3*sqrt(5)$, 15, ...: $r=sqrt(5)$. Next: **$15*sqrt(5)$**, then 75.
Two terms known: 1st is 4, 3rd is 36. r² = 9, r = 3 or −3.
! 4, 20, 36: that is adding the same, not multiplying.

## Fibonacci type
find: each term is the sum of the previous two terms, show that the 6th term is, find a and b

> a, b, a + b, a + 2b, 2a + 3b, 3a + 5b ...
> 3rd term 7, 6th term 29.
1. a + b = 7 and 3a + 5b = 29
2. × 3: 3a + 3b = 21, so 2b = 8
3. **b = 4, a = 3**: 3, 4, 7, 11, 18, 29

## Triangular numbers
find: prove that the sum of two consecutive triangular numbers is a square number

```fig 50
dot 30 40 4 blue
dot 80 40 4 blue
dot 92 40 4 blue
dot 86 29 4 blue
dot 140 40 4 blue
dot 152 40 4 blue
dot 164 40 4 blue
dot 146 29 4 blue
dot 158 29 4 blue
dot 152 18 4 blue
text 30 10 "1" c
text 86 10 "3" c
text 152 5 "6" c
text 200 30 "Add 2, then 3, then 4 ..."
```
> Two neighbours added make a square number:
$$(n(n+1))/2+((n+1)(n+2))/2$$
$$=((n+1)(2n+2))/2$$
**$$=(n+1)^2$$**

## Go on
[Special Sequences](form:Special Sequences)
[Sequence with Letters](form:Sequence with Letters)
[Linear nth term](note:A23)
