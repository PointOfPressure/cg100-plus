ref: aqa B6, edexcel 2.6, ocr 4.02m, mei Pj8
group: Complex Numbers
find: mei Pj18
find: multiply divide modulus-argument form multiply moduli add arguments rotation enlargement argand geometric effect of multiplying by i
find: describe the transformation when z is multiplied by

# Multiply in Mod-Arg Form

**Multiply:** multiply the moduli, **add** the arguments. **Divide:** divide the moduli, **subtract** the arguments.

$$abs(zw)=abs(z)*abs(w)$$ learn
$$arg(zw)=arg(z)+arg(w)$$
$$arg(z/w)=arg(z)-arg(w)$$
Then add or take away 2π if the argument is outside −π < θ ≤ π.

## What it does on the Argand diagram
find: rotate by 90 degrees anticlockwise about the origin, multiply by i

Multiplying by $r(cosθ+i*sinθ)$ **enlarges** by scale factor r and **turns** by θ anticlockwise, about O. Multiplying by i turns by $π/2$.

```fig 136
slider T 0.8 0 3 0.2 "Argument of w / rad"
slider R 1.5 0.5 2 0.5 "Modulus of w"
view 20 8 220 130 -4.6 4.6 -1.8 3.81
axes "Re" "Im"
arrow 0 0 1.8 0.6 blue thick
arrow 0 0 R*(1.8*cos(T)-0.6*sin(T)) R*(1.8*sin(T)+0.6*cos(T)) red thick
view
text 236 30 "z" bold blue
text 236 52 "zw" bold red
```

## Worked example
$$z=2(cos(π/3)+i*sin(π/3))$$
$$w=3(cos(π/4)+i*sin(π/4))$$
1. $|zw|=6$ and $arg(zw)=π/3+π/4=7π/12$
2. $abs(z/w)=2/3$ and $arg(z/w)=π/3-π/4=π/12$
! Forgetting to bring the argument back: $5π/4$ must be written $-3π/4$.

## Exact values, real powers
find: show that tan pi/12 = 2 - sqrt 3, exact value of cos 5pi/12, smallest n for which z^n is real

Work a product or quotient out twice: with the arguments and as a + bi, then compare.
$z=1+√3*i$ has argument $π/3$, $w=1+i$ has $π/4$, so the quotient has $π/12$.
$$z/w=((1+√3*i)(1-i))/2$$
$$=((√3+1)+(√3-1)*i)/2$$
The tangent is the imaginary part over the real part:
**$$tan(π/12)=(√3-1)/(√3+1)=2-√3$$**
$z^n$ **is real** when n × arg z is a multiple of **π**, imaginary when it is an odd multiple of $π/2$. With $arg(z)=π/5$: n = 5, 10, …

## Why it works
find: prove arg(zw) = arg z + arg w, show that

Multiply out $rs(cos(A)+i*sin(A))(cos(B)+i*sin(B))$
Real part:
$$cos(A)cos(B)-sin(A)sin(B)=cos(A+B)$$
Imaginary part:
$$sin(A)cos(B)+cos(A)sin(B)=sin(A+B)$$

## Go on
[Work one out](solve:Further: Complex Numbers)
[Powers: de Moivre](note:B8)
