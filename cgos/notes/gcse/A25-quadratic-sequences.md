ref: A25
group: A: Algebra
find: quadratic sequence nth term second difference an^2+bn+c
find: find an expression for the nth term of the quadratic sequence, the first four terms of a quadratic sequence are

# Quadratic Sequences

The **second** differences are the same. Half of it is the number in front of n².

```fig 104
text 40 16 "5" c bold
text 100 16 "12" c bold
text 160 16 "23" c bold
text 220 16 "38" c bold
text 70 42 "+7" c blue
text 130 42 "+11" c blue
text 190 42 "+15" c blue
text 100 68 "+4" c red
text 160 68 "+4" c red
text 240 42 "1st differences" blue
text 240 68 "2nd differences" red
text 40 94 "4 ÷ 2 = 2, so it starts with 2n²" bold
```

## The rest of it
find: subtract 2n^2, find b and c

> 5, 12, 23, 38
| Row | n = 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| term | 5 | 12 | 23 | 38 |
| 2n² | 2 | 8 | 18 | 32 |
| **left** | 3 | 4 | 5 | 6 |
The row left over, 3, 4, 5, 6, has nth term n + 2.
**$2n^2+n+2$**
+ Check with n = 3: 18 + 3 + 2 = 23.
! Writing 4n², the whole second difference.

## With equations instead
find: a+b+c, 3a+b, 2a

For an² + bn + c:
| Equals | |
|---|---|
| 2a | second difference: 4 |
| 3a + b | first of the 1st differences: 7 |
| a + b + c | first term: 5 |
a = 2, b = 1, c = 2.

## Which term is it?
> Which term of n² + 3n is 130?
1. n² + 3n − 130 = 0
2. (n + 13)(n − 10) = 0, so the **10th**

## Go on
[nth Term of a Sequence](form:nth Term of a Sequence)
[Linear nth term](note:A23)
[Quadratic equations](note:A18)
