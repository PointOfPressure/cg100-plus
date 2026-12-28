ref: aqa SC1, edexcel FS1 8.1
boards: aqa edexcel
group: Statistics: Errors in Tests, edexcel FS1: Quality of Tests
option: Statistics, edexcel FS1
find: type I error type II error power of a test significance level aqa SC2 type 1 type 2 probability of error size of a test
find: state in context what is meant by a Type I error, find the probability of a Type II error, calculate the power of the test

# Errors and Power

Type I error :: rejecting H₀ when H₀ is **true**
Type II error :: **not** rejecting H₀ when it is **false**
**Power** = 1 − P(Type II)
It is P(rejecting H₀ when it is false).

H₀ rejected: only a Type I error is possible. Not rejected: only a Type II.

## In context
Say what is claimed **and** what is really so: "to conclude that the mean number of calls has increased when it has not".
! Only the definition. It needs the words of the question.

## Type I
find: probability of a type I error

= P(being in the critical region, **with the value in H₀**).
| Test | P(Type I) |
|---|---|
| normal, t | the significance level exactly |
| binomial, Poisson | the **actual** level, below it |

H₀: λ = 6, critical region X ≥ 11: P(Type I) = 0.0426.

## Type II and power
find: calculate probability of type II error given the true mean

You need the **true** value.
1. Write the region where H₀ is **not** rejected: X ≤ 10
2. Take the true value, say λ = 10
3. P(Type II) = P(X ≤ 10) with λ = 10: **0.583**
4. Power = 1 − 0.583 = **0.417**

## With a normal mean
find: type II error normal distribution critical value sample mean

σ = 10, n = 25, H₀: μ = 50, H₁: μ > 50, 5%. Really μ = 55.
1. Critical value: $50+1.645×10/√25=53.29$
2. P(Type II) = P(mean < 53.29) with μ = 55
3. $z=(53.29-55)/2=-0.855$: **0.196**
4. Power **0.804**
```fig 112
view 20 8 350 92 43 62 -0.02 0.47
plot 0.4*e^(-(x-50)^2/8) 43 62 blue thick
plot 0.4*e^(-(x-55)^2/8) 53.29 62 yellow fill:yellow
plot 0.4*e^(-(x-55)^2/8) 43 53.29 red fill:red
plot 0.4*e^(-(x-50)^2/8) 53.29 62 blue full:blue
plot 0.4*e^(-(x-55)^2/8) 43 62 red thick
line 43 0 62 0
line 53.29 0 53.29 0.45 dash
view
text 146 8 "H₀" blue c
text 236 8 "true" red c
text 200 104 "53.29" c
text 60 104 "red: Type II" red
text 300 104 "blue: Type I" blue c
```

@ edexcel
## Power function
find: size of a test, power function, compare two tests edexcel FS1 8.2

**Size** = P(Type I)
**Power function** = P(rejecting H₀) as a function of the true parameter.
H₀: p = 0.3, reject when X ≤ 1, X ~ B(10, p):
1. Power = P(X = 0) + P(X = 1):
$$(1-p)^10+10p*(1-p)^9$$
**$$=(1-p)^9*(1+9p)$$**
2. Size: p = 0.3 gives **0.149**
3. True p = 0.1: power **0.736**
```fig 100
view 30 6 250 86 0 0.52 0 1.12
axes "p" "power"
tick x 0.1 "0.1"
tick x 0.3 "0.3"
plot (1-x)^9*(1+9*x) 0 0.5 blue thick
line 0.3 0 0.3 0.149 red dash
line 0.1 0 0.1 0.736 green dash
view
text 262 34 "size 0.149" red l
text 262 54 "power 0.736" green l
```
Two tests of the same size: take the one with the greater power for the values that matter.
@ all

## Make the test better
find: how to increase the power, reduce type II error

+ A **larger sample**: more power, the same P(Type I).
+ A higher significance level: more power, but **more** Type I errors.
+ The further the true value is from H₀, the greater the power.

## Go on
[Work one out](solve:Further: Test, Type I and II)
[Poisson test](note:SB5)
