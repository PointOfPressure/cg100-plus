ref: edexcel FP2 3.3, mei Xm5
boards: edexcel mei
group: Matrices
option: edexcel FP2, mei Extra Pure
find: Cayley-Hamilton theorem characteristic equation matrix satisfies its own characteristic equation inverse powers cayley hamilton
find: use the Cayley-Hamilton theorem to find the inverse, express M^3 in the form aM + bI

# Cayley-Hamilton Theorem

> Every square matrix satisfies its own characteristic equation.
Put **M** for λ, and **I** beside the constant.
$$M=[[3,1],[2,2]]$$
$λ^2-5λ+4=0$, so **$M^2-5M+4I=0$**
2 × 2: λ² − (sum of the diagonal)λ + det = 0.

## Inverse
find: find the inverse of M using Cayley-Hamilton

1. Multiply by $M^(-1)$: $M-5I+4M^(-1)=0$
2. **$M^(-1)=1/4*(5I-M)$**
$$M^(-1)=1/4*[[2,-1],[-2,3]]$$

## Powers
find: express M^3 M^4 in terms of M and I

1. $M^2=5M-4I$
2. Times M, then replace M²:
$$M^3=5M^2-4M$$
$$=5(5M-4I)-4M$$
**$$=21M-20I$$**
3. For M⁴ multiply again, and replace M² again.

## 3 × 3
$λ^3-4λ^2+λ+6=0$ gives
$$M^3=4M^2-M-6I$$
$$M^(-1)=-1/6*(M^2-4M+I)$$
! The constant without I: a matrix and a number can't be added.
! Writing det(M − M) = 0 as a "proof".

## Go on
[Work one out](solve:Further: Cayley-Hamilton Theorem)
[Eigenvalues](note:C10)
[Diagonalise](note:C11)
