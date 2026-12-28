ref: aqa H4, edexcel 8.4
group: aqa H: Integration, edexcel 8 Integration
find: integration as the limit of a sum rectangles delta x sigma strips riemann
find: express the limit as an integral, evaluate the limit of the sum as delta x tends to 0

# Integral as a Limit

**Thin rectangles, f(x) high and δx wide, added up. As δx → 0 the sum becomes the integral.**
$$lim(δx→0,sum(f(x)*δx,x,a,b))=int(f(x),a,b)$$ learn

```fig 150
slider N 4 1 8 1 "Rectangles"
view 14 6 190 104 0 4.3 0 4.6
poly ((0+N-abs(0-N))*2/N) 0 ((1+N-abs(1-N))*2/N) 0 ((1+N-abs(1-N))*2/N) 0.25*((0+N-abs(0-N))*2/N)^2 ((0+N-abs(0-N))*2/N) 0.25*((0+N-abs(0-N))*2/N)^2 fill:blue blue
poly ((1+N-abs(1-N))*2/N) 0 ((2+N-abs(2-N))*2/N) 0 ((2+N-abs(2-N))*2/N) 0.25*((1+N-abs(1-N))*2/N)^2 ((1+N-abs(1-N))*2/N) 0.25*((1+N-abs(1-N))*2/N)^2 fill:blue blue
poly ((2+N-abs(2-N))*2/N) 0 ((3+N-abs(3-N))*2/N) 0 ((3+N-abs(3-N))*2/N) 0.25*((2+N-abs(2-N))*2/N)^2 ((2+N-abs(2-N))*2/N) 0.25*((2+N-abs(2-N))*2/N)^2 fill:blue blue
poly ((3+N-abs(3-N))*2/N) 0 ((4+N-abs(4-N))*2/N) 0 ((4+N-abs(4-N))*2/N) 0.25*((3+N-abs(3-N))*2/N)^2 ((3+N-abs(3-N))*2/N) 0.25*((3+N-abs(3-N))*2/N)^2 fill:blue blue
poly ((4+N-abs(4-N))*2/N) 0 ((5+N-abs(5-N))*2/N) 0 ((5+N-abs(5-N))*2/N) 0.25*((4+N-abs(4-N))*2/N)^2 ((4+N-abs(4-N))*2/N) 0.25*((4+N-abs(4-N))*2/N)^2 fill:blue blue
poly ((5+N-abs(5-N))*2/N) 0 ((6+N-abs(6-N))*2/N) 0 ((6+N-abs(6-N))*2/N) 0.25*((5+N-abs(5-N))*2/N)^2 ((5+N-abs(5-N))*2/N) 0.25*((5+N-abs(5-N))*2/N)^2 fill:blue blue
poly ((6+N-abs(6-N))*2/N) 0 ((7+N-abs(7-N))*2/N) 0 ((7+N-abs(7-N))*2/N) 0.25*((6+N-abs(6-N))*2/N)^2 ((6+N-abs(6-N))*2/N) 0.25*((6+N-abs(6-N))*2/N)^2 fill:blue blue
poly ((7+N-abs(7-N))*2/N) 0 ((8+N-abs(8-N))*2/N) 0 ((8+N-abs(8-N))*2/N) 0.25*((7+N-abs(7-N))*2/N)^2 ((7+N-abs(7-N))*2/N) 0.25*((7+N-abs(7-N))*2/N)^2 fill:blue blue
plot 0.25*x^2 0 4 red thick
axes "" ""
view
math 200 20 "y=x^2/4" red
text 292 36 "from 0 to 4" red
num 200 68 "Rectangles: " 8*(N-1)*(2*N-1)/(3*N*N) 3
text 200 108 "Area:"
math 244 92 "16/3=5.33"
text 200 141 "More of them: closer."
```

## In a question
find: limit sigma 2x delta x, write as an integral

> The limit of $∑2x*δx$, from x = 1 to x = 4, as δx → 0
1. It is this integral:
$$=∫_1^4 2x*dx$$
2. Work it out:
**$$=[x^2]_1^4=16-1=15$$**
+ The integral sign with its limits and "dx" is the first mark. The value is the second.
The Σ has gone, so there is no "lim" and no δx in the integral.

## Go on
[Trapezium rule](note:I3)
[Integration: the idea](note:H1)
