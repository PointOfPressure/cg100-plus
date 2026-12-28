ref: aqa H1, edexcel 8.1, ocr 4.07a, mei Pa3
group: Hyperbolic Functions
find: hyperbolic functions sinh cosh tanh sech cosech coth definition domain range graph exponential hiperbolic ocr 4.07b
find: sketch the graph of y = cosh x, state the range of, using the definitions in terms of exponentials

# sinh, cosh, tanh

$$sinh(x)=1/2*(e^x-e^(-x))$$ learn
$$cosh(x)=1/2*(e^x+e^(-x))$$ learn
$$tanh(x)=sinh(x)/cosh(x)=(e^(2x)-1)/(e^(2x)+1)$$ learn

## Graphs
```fig 140
view 60 4 300 136 -4 4 -2.2 2.2
axes "x" "y"
step 1
plot (e^(x)-e^(-x))/2 -1.55 1.55 blue thick
cap **sinh x**: odd, through O with gradient 1. Any y.
step 2
plot (e^(x)+e^(-x))/2 -1.4 1.4 blue thick
dot 0 1
cap **cosh x**: even, lowest point (0, 1). y ≥ 1.
step 3
plot (e^(x)-e^(-x))/(e^(x)+e^(-x)) -4 4 blue thick
line -4 1 4 1 red dash
line -4 -1 4 -1 red dash
cap **tanh x**: odd, asymptotes y = ±1. −1 < y < 1.
step 4
plot 2/(e^(x)+e^(-x)) -4 4 blue thick
cap **sech x** = 1/cosh x: 0 < y ≤ 1
step 5
plot 2/(e^(x)-e^(-x)) 0.45 4 blue thick
plot 2/(e^(x)-e^(-x)) -4 -0.45 blue thick
cap **cosech x** = 1/sinh x: x ≠ 0, y ≠ 0
step 6
plot (e^(x)+e^(-x))/(e^(x)-e^(-x)) 0.49 4 blue thick
plot (e^(x)+e^(-x))/(e^(x)-e^(-x)) -4 -0.49 blue thick
line -4 1 4 1 red dash
line -4 -1 4 -1 red dash
cap **coth x** = 1/tanh x: x ≠ 0, y > 1 or y < −1
```

+ They move and stretch like any other graph: y = 2 cosh(x − 1) + 3 has its lowest point at (1, 5).

## Domain and range
| | Domain | Range |
|---|---|---|
| sinh | all x | all y |
| cosh | all x | y ≥ 1 |
| tanh | all x | −1 < y < 1 |
| sech | all x | 0 < y ≤ 1 |
| cosech | x ≠ 0 | y ≠ 0 |
| coth | x ≠ 0 | y < −1, y > 1 |

## Exact values
find: exact value of sinh(ln 2)

1. $e^(ln(3))=3$ and $e^(-ln(3))=1/3$
2. $sinh(ln(3))=1/2*(3-1/3)$ = **$4/3$**
3. $cosh(ln(3))=1/2*(3+1/3)$ = **$5/3$**
4. $tanh(ln(3))=4/3÷5/3$ = **$4/5$**
+ $e^(ln(a))=a$ and $e^(-ln(a))=1/a$.
- sinh is not "sin h": no degrees, no radians, no period.

## Go on
[Work one out](solve:Further: sinh, cosh, tanh)
[Identities, equations](note:H6)
[Inverses](note:H3)
