ref: mei NU1
boards: mei
group: Numerical Methods
option: mei Numerical Methods
find: absolute error relative error rounding chopping expected error maximum error propagation of errors subtracting nearly equal quantities loss of accuracy spreadsheet precision mei NU2 NU3 NU4 NU5 NU6
find: find the maximum possible relative error, explain why the answer is so inaccurate, find the expected error in the sum

# Errors

x the exact value, X the approximation:
> Absolute error = **X − x**
> Relative error = $(X-x)/x$
$2/3$ taken as 0.667: absolute 0.000 333, relative 0.0005 (0.05%).
Positive: X is too large.

## Rounding and chopping
find: rounding chopping maximum error average expected error

To n places, one unit u in the last place:
| | X − x | On average |
|---|---|---|
| rounding | $-u/2*" to "*u/2$ | 0 |
| chopping | −u to 0 | $-u/2$ |

Chopping always makes a positive number **too small**. 7.86 to 1 d.p.: rounded 7.9, chopped 7.8.
**Sum of 200 numbers with 1 d.p., each chopped to a whole number:** most for one is 0.9, so at most 200 × 0.9 = 180. On average 0.45 each: expect **90** too small.
Rounded instead, the errors mostly cancel.

## Errors in a calculation
find: error propagation sums differences products quotients

| | |
|---|---|
| sum, difference | the largest **absolute** errors add up |
| product, quotient | the **relative** errors add up (nearly) |
| $x^n$ | n × the relative error |
| f(x) | $≈f'(x)*" × the error in x"$ |

x = 2.1 ± 0.05: x³ has an error of about
$$3x^2×0.05=3×2.1^2×0.05$$
**$$=0.66$$**
Relative: $0.05/2.1=0.024$, three times that is 0.071.
**Range of a result:** put in the ends of the intervals, the ones that make it largest, then smallest.
P = 40 (rounded), Q = 8 (chopped): P is 39.5 to 40.5, Q is 8 to 9.
- Smallest: $39.5/9=4.39$
- Largest: $40.5/8=5.06$

## Subtracting nearly equal numbers
find: loss of significant figures nearly equal

$√901=30.017$ to 5 figures. $√901-30=0.017$: only **2** figures left. The absolute error is the same, but the relative error is huge.
Better: $1/(sqrt(901)+30)=0.016662$
+ "p and 2q are nearly equal, so their difference has a large relative error, and dividing by it (or a power) makes the result unreliable."

## Computers
find: spreadsheet stores more digits than displayed

They keep only so many figures, and store **more** than the cells show: two cells that look equal can differ. Small errors also come from 0.1 and the like, which have no exact binary form.
The same sum in another **order** can give another result: add small numbers first.

## Go on
[Work one out](solve:Further: Relative Error)
[Order of convergence](note:NU7)
