ref: edexcel FS2 3.1, ocr 5.08a, mei Sb4
boards: edexcel ocr mei
group: Statistics: Correlation, Regression, edexcel FS2: Regression, Correlation
option: edexcel FS2, ocr Statistics, mei Statistics
find: mei Sb1 Sb2 Sb3
find: product moment correlation coefficient pmcc Pearson r correlation test bivariate normal coding effect size ocr 5.08b 5.08c 5.08d mei Sb5 Sb6 Sb7
find: test whether there is evidence of positive correlation, state an assumption about the distribution, effect of coding on r

# Correlation, r

$$r=S_(xy)/sqrt(S_(xx)*S_(yy))$$
From −1 to 1. How close the points lie to a **straight line**: ±1 on it, 0 no linear correlation.
**Coding** (x → ax + b with a > 0) doesn't change r.
x: 1 to 5, y: 2, 3, 5, 6, 9:
$$r=17/√(10×30)$$
**$$=0.981$$**

## Test
find: hypothesis test for rho equals zero

1. H₀: **ρ = 0**. H₁: ρ > 0, ρ < 0 or ρ ≠ 0. ρ is for the **population**.
2. Critical value from the table: n, level, one or two tails.
3. |r| above it: reject H₀.
4. "There is evidence of positive correlation between … and …"
n = 5, 5%, one tail: 0.8054. 0.981 > 0.8054: evidence of positive correlation.
+ Condition: the pairs come from a **bivariate normal** distribution. In the scatter diagram: points roughly in an **ellipse**.
! H₀: r = 0. r is the sample's, always known.
- Correlation isn't cause: a third thing may drive both.

## Is r the right one?
find: why is the pmcc not appropriate, non-linear, outlier

| Data | Use |
|---|---|
| ellipse, linear | r |
| curved but always up or down; ranks; judges' marks | Spearman's rₛ |
| one variable isn't random (chosen times) | no test: only a regression line |

One outlier can make r large or small by itself. Look at the diagram.
@ mei

## Effect size
find: effect size cohen large sample significant but small

With a very large sample even r = 0.05 is significant. Then ask how **big** the effect is: r itself is the effect size.
@ all

## Go on
[Work one out](solve:Further: r and Regression Line)
[Spearman](note:FS2 3.2)
[Regression](note:FS2 1.1)
