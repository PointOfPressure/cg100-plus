ref: aqa D4, edexcel 4.4, ocr 4.06b, mei Ps2
group: Further Algebra and Functions
find: method of differences telescoping sum partial fractions cancel terms sum to infinity series diferences
find: use the method of differences to show that, hence find the sum to infinity, show that 1/r - 1/(r+2)

# Method of Differences

If each term can be written as **f(r) − f(r + 1)**, nearly everything cancels when you add them up. Fractions: use **partial fractions** first.

## Worked example
$$1/(r(r+2))=1/2*(1/r-1/(r+2))$$
Write the first and last rows under each other. Terms in the same colour cancel:
```fig 150
text 20 10 "½ ["
text 60 10 "1" bold
text 92 10 "−"
text 130 10 "1/3" red
text 60 30 "1/2" bold
text 92 30 "−"
text 130 30 "1/4" green
text 60 50 "1/3" red
text 92 50 "−"
text 130 50 "1/5" blue
text 60 70 "…"
text 130 70 "…"
text 60 90 "1/(n − 1)" purple
text 118 90 "−"
text 130 90 "1/(n + 1)" bold
text 60 110 "1/n" yellow
text 92 110 "−"
text 130 110 "1/(n + 2)" bold
text 200 110 "]"
text 220 10 "r = 1" grey
text 220 30 "r = 2" grey
text 220 50 "r = 3" grey
text 220 90 "r = n − 1" grey
text 220 110 "r = n" grey
text 20 138 "Left over: two at the start, two at the end."
```
1. What is left:
$$1/2*(1+1/2-1/(n+1)-1/(n+2))$$
2. Over one denominator:
**$$=3/4-(2n+3)/(2(n+1)(n+2))$$**
+ Show at least the first two or three rows and the last two: the marks are for seeing what cancels.
+ A gap of 2 between the terms leaves **two** at each end; a gap of 1 leaves one.

## To infinity
find: sum to infinity, limit as n tends to infinity

As n → ∞ the end terms → 0, so the sum is $3/4$.
+ Say it: "as n → ∞, $1/(n+1)→0$ and $1/(n+2)→0$".

## Three terms in a row
find: three partial fractions, 1/(r(r+1)(r+2))

A split such as $A/r+B/(r+1)+C/(r+2)$ cancels **down the diagonals**. Write four rows at the start and three at the end.

## Other kinds
| Term | Is |
|---|---|
| $ln((r+1)/r)$ | $ln(r+1)-ln(r)$ |
| $24r^2+2$ | $(2r+1)^3-(2r-1)^3$ |
| $r×r!$ | $(r+1)!-r!$ |

Their sums from 1 to n: $ln(n+1)$ for the first, $(n+1)!-1$ for the last. The second proves $∑r^2$: sum both sides.

## Go on
[Work one out](solve:Further: Sum of a Series)
[Standard sums](note:D3)
