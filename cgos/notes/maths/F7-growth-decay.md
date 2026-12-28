ref: aqa F7, edexcel 6.7
group: aqa F: Exponentials and logarithms, edexcel 6 Exponentials and logarithms
find: exponential growth and decay model half life radioactive drug concentration population compound interest cooling temperature limitation refinement initial rate
find: find the initial value, find the value of k, how long until, rate of change when t =, long term value, explain a limitation of the model

# Growth and Decay

**$y=A*e^(kt)$**: A is the amount at the start (t = 0). k > 0 grows, k < 0 decays.
| Asked for | Do |
|---|---|
| initial value | put t = 0 |
| k | put in a known pair, then take ln |
| when | put in y, then take ln |
| rate of change: differentiate | $dy/dt=Ak*e^(kt)$ |
| in the long run | let t go to ∞ |
For t going to ∞, $e^(-kt)$ goes to 0.

```fig 118
slider K -0.4 -1 0.6 0.1 "k"
view 14 8 200 92 0 6 0 8
axes "t" "y"
plot 3*e^(K*x) 0 6 blue thick
dot 0 3 4 red
view
math 214 8 "y=3e^(kt)" blue
text 214 46 "starts at 3" red
text 214 68 "k > 0: up. k < 0: down"
```

## Worked example
find: mass of a radioactive substance, half-life, how long until 10 grams

> 80 g decays to 50 g in 6 days: $m=80e^(-kt)$.
1. Put the pair in, divide by 80:
$$50=80e^(-6k)$$
$$e^(-6k)=0.625$$
2. Take ln:
**$$k=-ln(0.625)/6=0.0783$$**
3. **Half-life:** half is left
$$0.5=e^(-kt)$$
**$$t=ln(2)/k=8.85$$**
so **8.85 days**.
4. **Rate at t = 6:**
**$$dm/dt=-km=-0.0783×50=-3.92$$**
in g per day.
+ Keep k in the calculator with all its digits.
+ Units and a sentence: "the mass is falling at 3.92 g per day".

## With a level it goes to
find: cooling, T = 20 + 70e^(-kt), room temperature, limiting value, long term

> $T=20+70e^(-0.1t)$ (°C, minutes)
- Start: 20 + 70 = 90 °C
- Long run: $e^(-0.1t)$ goes to 0, so T goes to **20 °C**, the temperature of the room.
- When is T = 50?
$$e^(-0.1t)=3/7$$
$$t=10ln(7/3)=8.47$$
so after 8.47 minutes.

## Is the model any good?
find: limitation, criticise, refine the model, why unsuitable for large t

- **Growth:** it goes up without a limit. Space, food or buyers run out.
- **Decay:** it never reaches exactly 0.
- Conditions may change; the numbers must be whole (people, animals).
- **Better:** a model that levels off, such as $y=L-A*e^(-kt)$, or a different k after some time.
+ Compare a real value with the model's: "the model gives 412, the real number is 405, so it is good for t = 10".

## Go on
[Exponential Model](solve:Exponential Model)
[Straight lines from logs](note:F6)
[Differential equations](note:H7)
