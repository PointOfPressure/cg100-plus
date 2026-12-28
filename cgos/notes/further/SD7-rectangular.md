ref: aqa SD7, edexcel FS2 2.4, ocr 5.03, mei SR19b
group: Statistics: Continuous Variables, edexcel FS2: Continuous Variables
option: Statistics, edexcel FS2
find: rectangular distribution continuous uniform distribution U(a,b) mean variance proof rounding error
find: prove that the variance of the rectangular distribution is (b-a)^2/12, state the distribution

# Rectangular Distribution

The same density everywhere between a and b (also called **continuous uniform**):
$$f(x)=1/(b-a)$$
$$E(X)=1/2*(a+b)$$
$$Var(X)=(b-a)^2/12$$
@ aqa
Learn all three.
@ edexcel ocr
All three are given.
@ mei
The mean and variance are given.
@ all
```fig 84
line 30 66 330 66
box 90 26 170 40 "area 1" blue fill:blue
text 90 76 "a" c
text 260 76 "b" c
text 84 26 "1/(b − a)" r
line 175 66 175 20 red dash
text 175 12 "mean" red c
```

## Probability
Just **width × height**. X on 2 to 10: $P(X>7)=3×1/8$ = **$3/8$**.
Between a and b:
$$F(x)=(x-a)/(b-a)$$

## When is it a model?
find: rounding to the nearest, waiting time for a bus

+ Every value between a and b equally likely.
- A length given to the nearest cm: the error lies between −0.5 and 0.5, $"SD"=1/√12=0.289$ cm.
- A bus every 12 minutes, you come at a random moment: the wait is 0 to 12.

## Prove the mean
1. Integrate:
$$E(X)=∫_a^b x/(b-a)*dx=(b^2-a^2)/(2(b-a))$$
2. $b^2-a^2=(b-a)(b+a)$, cancel b − a:
**$$=1/2*(a+b)$$**

## Prove the variance
1. The mean of X²:
$$E(X^2)=(b^3-a^3)/(3(b-a))$$
$$=1/3*(a^2+ab+b^2)$$
2. Take the mean squared away:
$$Var(X)=1/3*(a^2+ab+b^2)-1/4*(a+b)^2$$
3. Over 12: $4a^2+4ab+4b^2-3a^2-6ab-3b^2$
$$=1/12*(a^2-2ab+b^2)$$
**$$=(b-a)^2/12$$**
+ The standard deviation is its root: $(b-a)/√12$.

## Go on
[Work one out](solve:Further: Uniform Distribution)
[Discrete uniform](search:discrete uniform)
