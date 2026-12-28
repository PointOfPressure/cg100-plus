ref: aqa D7, edexcel FP1 2.4
boards: aqa edexcel
option: edexcel FP1
group: Further Algebra and Functions
find: limit limits l'hopital's rule l'Hospital hopital lhopital indeterminate form 0/0 tends to zero maclaurin limit
find: evaluate the limit as x tends to 0, use l'Hopital's rule to show that

# Limits

A limit that looks like $0/0$: use the series of top and bottom, or **l'Hôpital's rule**: differentiate top and bottom **separately**, then try again.

## By series
find: limit using maclaurin series

$$lim(x→0,(sin(x)-x)/x^3)$$
1. $sin(x)-x=-x^3/6+x^5/120-...$
2. Divide by x³: $-1/6+x^2/120-...$
3. x → 0: the limit is **$-1/6$**
+ Expand far enough: the lowest power that does not cancel. Write "+ …" or "+ terms in x²", and only then let x → 0.

## l'Hôpital's rule
If $f(x)/g(x)$ is $0/0$ or $∞/∞$, its limit is the limit of $(f'(x))/(g'(x))$, if that exists.
$$lim(x→0,(e^(2x)-1-2x)/x^2)$$
1. $0/0$, so differentiate: $(2e^(2x)-2)/(2x)$
2. Still $0/0$. Again: $(4e^(2x))/2$
3. x → 0: the limit is **2**
+ Say "0/0" each time before you use the rule.
! Using the quotient rule. Top and bottom are differentiated on their own.
! Using it when it isn't $0/0$ or $∞/∞$: $(x+1)/(x+2)→1/2$ as x → 0, not 1.

## Other forms
find: limit of x ln x, x^x, 0 times infinity, 1 to the infinity

- **0 × ∞**, such as $x*ln(x)$: write it as $ln(x)/(1/x)$
- $1^∞$ or $0^0$, such as $x^x$: take ln, find that limit, then e to it

$x*ln(x)→0$ as x → 0⁺, and $x^k*e^(-x)→0$ as x → ∞ (k > 0).
@ aqa
[Used in improper integrals](note:E1)
@ all

## Go on
[Work one out](solve:Further: Limit, l'Hôpital)
[Maclaurin series](note:D5)
