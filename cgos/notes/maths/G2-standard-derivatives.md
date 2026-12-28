ref: aqa G2, edexcel 7.2
group: aqa G: Differentiation, edexcel 7 Differentiation
find: derivatives table differentiate x^n e^x ln x sin cos tan a^x power rule sec cosec cot standard results
find: find dy/dx, differentiate y = 3x^4, differentiate square root, differentiate 1/x^2, derivative of 2^x

# Standard Derivatives

| y | $dy/dx$ | |
|---|---|---|
| $x^n$ | $n*x^(n-1)$ | learn |
| $e^(kx)$ | $k*e^(kx)$ | learn |
| $ln(x)$ | $1/x$ | learn |
| $a^(kx)$ | $k*a^(kx)*ln(a)$ | learn |
| $sin(kx)$ | $k*cos(kx)$ | learn |
| $cos(kx)$ | $-k*sin(kx)$ | learn |
| $tan(kx)$ | $k*sec^2(kx)$ | given |
These are only true with x in **radians**.
@ aqa
The booklet has tan x. The k comes from the chain rule.
@ all

## The other given ones
find: derivative of sec x, cosec x, cot x

| y | $dy/dx$ |
|---|---|
| $sec(x)$ | $sec(x)*tan(x)$ |
| $cosec(x)$ | $-cosec(x)*cot(x)$ |
| $cot(x)$ | $-cosec^2(x)$ |
@ edexcel
The booklet has them with kx: sec kx gives k sec kx tan kx, and so on.
@ aqa
With kx inside, multiply by k.
@ all

## Powers of x
find: root x, 1/x, negative and fractional powers, expand first, split a fraction

**Get every term into the form** $ax^n$ **first.** Multiply by the power, then take 1 off it.
| y | Write | $dy/dx$ |
|---|---|---|
| $5x^3$ | | $15x^2$ |
| $√x$ | $x^(1/2)$ | $1/2*x^(-1/2)$ |
| $4/x^2$ | $4x^(-2)$ | $-8x^(-3)$ |
| $(x^2+3)/x$ | $x+3x^(-1)$ | $1-3x^(-2)$ |
| $7$ | | $0$ |
! $1/x$ differentiates to $-1/x^2$, not to ln x.
! e² and ln 3 are only numbers: their derivative is 0.

## Why aˣ gives aˣ ln a
find: prove derivative of a^x, show that d/dx of 2^x is 2^x ln 2

1. Write it with e:
$$a^x=e^(x*ln(a))$$
2. Differentiate, ln a is only a number:
**$$ln(a)×e^(x*ln(a))=a^x*ln(a)$$**

## ln with a number in it
find: differentiate ln(3x), ln x^2

$ln(3x)=ln(3)+ln(x)$, so its derivative is **$1/x$**, not $1/(3x)$.
$ln(x^2)=2ln(x)$, so its derivative is $2/x$.

## Go on
[Product, quotient, chain rule](note:G4)
[Integrals](note:H2)
[Search: differentiate](search:differentiate)
