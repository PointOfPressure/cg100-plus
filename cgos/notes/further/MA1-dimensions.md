ref: aqa MA1, ocr 6.01a, mei Mq1
boards: aqa ocr mei
group: Mechanics: Dimensions
option: Mechanics
find: mei Mq2 Mq3 Mq4 Mq5 Mq6 Mq7
find: dimensional analysis dimensions M L T dimensionally consistent predict formula powers indices aqa MA2 ocr 6.01b 6.01c 6.01d 6.01e
find: show that the equation is dimensionally consistent, find the values of a b and c, find the dimensions of k

# Dimensional Analysis

Every quantity is made of mass **M**, length **L** and time **T**. The terms of an equation must all have the **same dimensions**.

## Table
find: dimensions of force energy power pressure density momentum

| Quantity | From | Dimensions |
|---|---|---|
| speed | length ÷ time | $L*T^(-1)$ |
| acceleration | speed ÷ time | $L*T^(-2)$ |
| force, weight | ma | $M*L*T^(-2)$ |
| momentum, impulse | mv | $M*L*T^(-1)$ |
| energy, work, moment | Fd | $M*L^2*T^(-2)$ |
| power | energy ÷ time | $M*L^2*T^(-3)$ |
| pressure | F ÷ area | $M*L^(-1)*T^(-2)$ |
| density | m ÷ volume | $M*L^(-3)$ |
| angular speed | angle ÷ time | $T^(-1)$ |
| stiffness k | F ÷ length | $M*T^(-2)$ |
| angle, e, μ, sin, numbers | | none |

+ Write [v] = $L*T^(-1)$: square brackets mean "the dimensions of".

## Is it consistent?
find: check a formula, error check

$v^2=u^2+2as$, term by term:
1. [v²] = $(L*T^(-1))^2=L^2*T^(-2)$
2. [u²] is the same: $L^2*T^(-2)$
3. [2as] = $L*T^(-2)×L=L^2*T^(-2)$
4. All the same: **consistent**.
+ What stands in sin, cos, $e^x$ or ln has **no** dimensions.
! "So the formula is right." Consistent is not proof: a number (such as the 2) can't be checked.

## Find the powers
find: predict a formula, period of a pendulum

The period t of a pendulum may depend on its mass m, length l and g:
$$t=k*m^a*l^b*g^c$$
k a number.
1. Dimensions: $T=M^a*L^b*(L*T^(-2))^c$
2. M: a = 0
3. L: b + c = 0
4. T: −2c = 1, so $c=-1/2$ and $b=1/2$
5. Back into the formula:
**$$t=k*√(l/g)$$**
+ Write one equation for each of M, L and T.
+ a = 0 means: the mass makes no difference.
- g is not just a number: [g] = $L*T^(-2)$.

## Find the dimensions of a constant
Make it the subject. $F=(G*m_1*m_2)/r^2$ gives
$$G=(F*r^2)/(m_1*m_2)$$
1. [G] = $(M*L*T^(-2)×L^2)/M^2$
2. = **$M^(-1)*L^3*T^(-2)$**
+ Units follow: m³ kg⁻¹ s⁻².

## Change the units
find: convert units density kg m^-3 to g cm^-3, percentage change

The dimensions say how: density $M*L^(-3)$, 1 kg = 1000 g, 1 m = 100 cm.
1000 kg m⁻³: $(1000×1000)/100^3=1$, so **1 g cm⁻³**
**Percentage change:** $t=k*√(l/g)$, l 10% longer: t is $√1.1=1.049$ times as long, **4.9%** more. k isn't needed.

## Go on
[Work one out](solve:Further: Dimensions)
