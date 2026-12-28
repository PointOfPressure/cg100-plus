ref: edexcel FS1 6.1b, ocr 5.06b, mei SH3
boards: edexcel ocr mei
group: Statistics: Chi-Squared Tests, edexcel FS1: Chi-Squared Tests
option: edexcel FS1, ocr Statistics, mei Statistics
find: goodness of fit chi-squared test fit a poisson binomial geometric uniform distribution expected frequencies degrees of freedom combine classes ocr 5.06c 5.06d mei SH4
find: test whether the data can be modelled by a Poisson distribution, state the number of degrees of freedom, calculate the expected frequencies

# Goodness of Fit

H₀: the data follow the model. H₁: they don't.
$$X^2=∑((O-E)^2/E)$$
E = total × probability from the model. Large X²: bad fit, **reject** (always the upper tail).
> Degrees of freedom = classes − 1 − number of parameters **estimated from the data**

## Method
1. H₀ and H₁ with the model named.
2. If a parameter isn't given, estimate it: λ = mean; binomial $p="mean"/n$.
3. E for each class. The last class is "**or more**": 1 − the others. The E add up to the total.
@ edexcel ocr
4. Any E below **5**: join it to its neighbour (O and E).
5. X², degrees of freedom **after** joining.
6. Compare with the table. Say it in the words of the question.
@ mei
4. Small E (below 5): the test isn't reliable; join classes if the question does.
5. X², degrees of freedom after joining.
6. Compare with the table. Say it in the words of the question.
@ all

## Is the die fair?
```fig 38
box 0 0 362 18 fill:blue
text 6 9 "Score" bold
text 80 9 "1" c
text 126 9 "2" c
text 172 9 "3" c
text 218 9 "4" c
text 264 9 "5" c
text 310 9 "6" c
text 6 27 "O" bold
text 80 27 "8" c
text 126 27 "12" c
text 172 27 "9" c
text 218 27 "14" c
text 264 27 "6" c
text 310 27 "11" c
```

1. E = 10 each.
2. The differences squared, over 10:
$$X^2=(4+4+1+16+16+1)/10$$
**$$=4.2$$**
3. ν = 6 − 1 = 5, 5%: 11.07. 4.2 < 11.07: no evidence that it is unfair.

## Poisson with λ from the data
find: fit poisson mean estimated

```fig 56
box 0 0 362 18 fill:blue
text 6 9 "x" bold
text 70 9 "0" c
text 124 9 "1" c
text 178 9 "2" c
text 232 9 "3" c
text 286 9 "4" c
text 340 9 "5" c
text 6 27 "O" bold
text 70 27 "18" c
text 124 27 "32" c
text 178 27 "28" c
text 232 27 "14" c
text 286 27 "6" c
text 340 27 "2" c
line 0 36 362 36 grey thin
text 6 45 "E" bold
text 70 45 "19.40" c blue
text 124 45 "31.81" c blue
text 178 45 "26.09" c blue
text 232 45 "14.26" c blue
text 286 45 "8.44" c blue
```

1. Mean 164/100 = **1.64**
2. E = 100 × P(x). The last class is 4 or more: O = **8**, E = **8.44**
3. X² = 0.27
4. ν = 5 classes − 1 − 1 = **3**, 5%: 7.815
5. 0.27 < 7.815: Poisson is a suitable model.
! Forgetting the extra − 1 for λ.
! Rounding E to whole numbers.

## Which model, how many estimated?
| Model (k classes) | ν |
|---|---|
| uniform, ratio, everything given | k−1 |
| Poisson, binomial, geometric with the parameter estimated | k−2 |
| normal with μ and σ estimated | k−3 |

## Go on
[Work one out](solve:Further: Goodness of Fit, χ²)
[Association](note:SE1)
[Poisson](note:SB1)
