ref: aqa H6, edexcel 8.6
group: aqa H: Integration, edexcel 8 Integration
find: integrate using partial fractions integrate rational function ln fraction split into partial fractions hence integrate
find: hence find the exact value of the integral, in the form ln k, a + ln b

# Integrals: Partial Fractions

1. **Split** the fraction.
2. A part over a bracket gives a ln:
**$$∫A/(ax+b)*dx=A/a*ln|ax+b|$$**
3. A part over a squared bracket gives a power, not ln:
**$$∫B/(ax+b)^2*dx=-B/(a(ax+b))$$**
4. Put the limits in, join the logs.

## Worked example
find: 5x+1 over (x-1)(x+2), combine logs, exact answer

> $∫_2^4 (5x+1)/((x-1)(x+2))*dx$
1. Split it:
$$=∫_2^4 (2/(x-1)+3/(x+2))*dx$$
2. Integrate:
$$=[2ln|x-1|+3ln|x+2|]_2^4$$
3. Put the ends in:
$$=(2ln(3)+3ln(6))-(2ln(1)+3ln(4))$$
4. Join the logs: $=ln(9)+ln(216)-ln(64)$
**$$=ln(243/8)$$**
! ln 1 = 0: write it, don't lose it.
! $1/(1-x)$ integrates to $-ln|1-x|$. a is −1.

## Top not smaller than the bottom
find: improper fraction, divide first

> $∫(x^2+1)/(x-1)*dx$
1. Divide first:
$$=∫(x+1+2/(x-1))*dx$$
2. Integrate:
$$=x^2/2+x+2ln|x-1|+c$$

## Go on
[Partial Fractions](solve:Partial Fractions)
[Partial fractions: how to split](note:B10)
[Laws of logs](note:F4)
