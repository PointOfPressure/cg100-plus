ref: aqa SA6, ocr 5.02e, mei SR7
boards: aqa ocr mei
group: Statistics: Discrete Variables
option: Statistics
find: mei SR8 SR9
find: discrete uniform distribution mean variance proof equally likely fair dice spinner aqa SA7
find: prove that the variance of the discrete uniform distribution is (n^2 - 1)/12

# Discrete Uniform

X takes 1, 2, …, n, each with probability **$1/n$**.
@ aqa
$$E(X)=(n+1)/2$$ learn
$$Var(X)=(n^2-1)/12$$ learn
@ ocr mei
$$E(X)=(n+1)/2$$ given
$$Var(X)=(n^2-1)/12$$ given
@ all
Fair dice, n = 6: mean 3.5, variance $35/12$.

## When is it a model?
+ A finite list of outcomes, all **equally likely** (a fair dice, a random digit). Say what is equally likely in the question.

## Prove the mean
$$E(X)=∑r×1/n=1/n×1/2*n(n+1)$$
**$$=1/2*(n+1)$$**

## Prove the variance
1. The formula for Σr²:
$$E(X^2)=1/n×1/6*n(n+1)(2n+1)$$
$$=1/6*(n+1)(2n+1)$$
2. Take the mean squared away:
$$Var(X)=1/6*(n+1)(2n+1)-1/4*(n+1)^2$$
3. Take out $(n+1)/12$:
$$=(n+1)/12*(2(2n+1)-3(n+1))$$
4. The bracket is n − 1:
**$$=((n+1)(n-1))/12=(n^2-1)/12$$**
+ Take the factor $(n+1)/12$ out at once. The formula for Σr² is in the booklet.

## Other values
find: uniform distribution on 0 to 9, 5 10 15 20

Write them as aX + b.
- 5, 10, …, 50 is 5X with n = 10: mean 5 × 5.5 = 27.5, variance $25×99/12=206.25$
- 0 to 9 is X − 1 with n = 10: mean 4.5, variance $99/12=8.25$
- The formulas are only for 1 to n.

## Go on
[Work one out](solve:Further: Uniform Distribution)
[Continuous uniform](note:SD7)
