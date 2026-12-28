ref: aqa F5, edexcel 6.5
group: aqa F: Exponentials and logarithms, edexcel 6 Exponentials and logarithms
find: solve a^x = b exponential equation take logs both sides hidden quadratic in e^x disguised quadratic change of base
find: solve 3^(2x+1) = 5, solve e^2x - 5e^x + 6 = 0, 3 significant figures, exact answer in terms of ln

# Solve aˣ = b

1. Take **ln** (or log) of both sides.
2. The power comes down: **$x*ln(a)=ln(b)$**
3. Divide: **$x=ln(b)/ln(a)$**

> $3^(2x+1)=20$
1. Take ln, the power comes down: $(2x+1)*ln(3)=ln(20)$
2. Divide:
$$2x+1=ln(20)/ln(3)=2.7268...$$
3. **x = 0.863**
! $ln(20)/ln(3)$ is not $ln(20/3)$.

## Different bases
find: 2^(x+1) = 5^x, x on both sides, collect the x terms

> $2^(x+1)=5^x$
1. Take ln: $(x+1)*ln(2)=x*ln(5)$
2. All x on one side: $ln(2)=x*ln(5)-x*ln(2)$
$$ln(2)=x(ln(5)-ln(2))$$
3. Divide. ln 5 − ln 2 is ln 2.5:
**$$x=ln(2)/ln(2.5)=0.756$$**

## A hidden quadratic
find: quadratic in e^x, let y = e^x, substitution, 2^(2x), 9^x

> $e^(2x)-5e^x+6=0$
1. $e^(2x)=(e^x)^2$. Let $y=e^x$: $y^2-5y+6=0$
2. y = 2 or y = 3
3. Back to x: **$x=ln(2)$** or **$x=ln(3)$**
Others: $9^x=(3^x)^2$, $2^(x+1)=2×2^x$, $e^(-x)=1/e^x$ (times $e^x$).
+ When y is negative or 0: "no solution, because $e^x>0$".

## Inequalities
find: inequality with a power, 0.8^n < 0.1, least integer n, sign changes when dividing by a negative log

> $0.8^n<0.1$, n a whole number
1. Take ln: $n*ln(0.8)<ln(0.1)$
2. ln 0.8 is **negative**, so the sign turns:
$$n>ln(0.1)/ln(0.8)=10.3$$
3. n = **11**
@ edexcel
## Change of base
find: change the base of a logarithm, log base 4 to log base 2

$$log(a,x)=log(b,x)/log(b,a)$$ given
b can be any other base.
**$$log_4(x)=log_2(x)/log_2(4)=1/2*log_2(x)$$**
It turns an equation with two bases into one with one base.
@ all
## Go on
[Equation with Logs](solve:Equation with Logs)
[Growth and decay](note:F7)
[Laws of logs](note:F4)
