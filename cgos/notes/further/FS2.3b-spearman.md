ref: edexcel FS2 3.2, ocr 5.08e, mei Sb8
boards: edexcel ocr mei
group: Statistics: Correlation, Regression, edexcel FS2: Regression, Correlation
option: edexcel FS2, ocr Statistics, mei Statistics
find: mei Sb9 Sb10
find: Spearman's rank correlation coefficient ranks judges tied ranks association test edexcel FS2 3.3 ocr 5.08f 5.08g mei Sb9 Sb10 spearmans
find: calculate Spearman's rank correlation coefficient, test at the 5% level whether the judges agree, why is spearman's more suitable

# Spearman's Rank

Rank both lists (both the same way round), d = difference of the ranks:
$$r_s=1-(6∑d^2)/(n(n^2-1))$$
1: the same order. −1: the opposite order.

## Worked example
```fig 56
box 0 0 362 18 fill:blue
text 6 9 "A's rank" bold
text 100 9 "1" c
text 134 9 "2" c
text 168 9 "3" c
text 202 9 "4" c
text 236 9 "5" c
text 270 9 "6" c
text 304 9 "7" c
text 338 9 "8" c
text 6 27 "B's rank" bold
text 100 27 "2" c
text 134 27 "1" c
text 168 27 "3" c
text 202 27 "5" c
text 236 27 "4" c
text 270 27 "8" c
text 304 27 "6" c
text 338 27 "7" c
line 0 36 362 36 grey thin
text 6 45 "d²" bold
text 100 45 "1" c blue
text 134 45 "1" c blue
text 168 45 "0" c blue
text 202 45 "1" c blue
text 236 45 "1" c blue
text 270 45 "4" c blue
text 304 45 "1" c blue
text 338 45 "1" c blue
```

Σd² = 10:
$$r_s=1-(6×10)/(8×63)$$
**$$=0.881$$**
! The "1 −" inside the fraction. It stands before it.
+ Σd must be 0: a quick check.

## Test
find: hypothesis test association spearman critical value

1. H₀: ρₛ = 0, no association in the population. H₁: > 0, < 0 or ≠ 0.
2. n = 8, 5%, one tail: 0.6429
3. 0.881 > 0.6429: reject H₀. "There is evidence that the judges agree."
Spearman's own table, not the one for r.

## Why rₛ and not r?
- The data are ranks, or judgements.
- The points follow a curve that only rises (or only falls).
- The data are not from a bivariate normal distribution. This test needs no such condition: it is **non-parametric**.
But ranks throw information away: where both fit, r is better.
@ edexcel

## Ties
find: tied ranks average

Give each the **mean** of the places: two in places 3 and 4 get 3.5 each. Then work out **r of the ranks**: the formula with d² is only exact without ties.
@ all

## Go on
[Work one out](solve:Further: Spearman's Rank Test)
[Correlation](note:FS2 3.1)
