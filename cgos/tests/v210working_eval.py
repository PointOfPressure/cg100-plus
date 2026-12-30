"""V210WORKING: the lines of a Working read back and compared (v210workingtest.py): a small reader of the calculator's one-line text,
with values that carry their derivative, so "= x²sin x - ∫2x sin x dx" can be compared with the question without integrating anything."""
import math, re
SUP = dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789'))
class D:                                # a value and its derivative by x
    __slots__ = ('v', 'd')
    def __init__(s, v, d=0.0): s.v, s.d = v, d
    def __add__(a, b): return D(a.v + b.v, a.d + b.d)
    def __sub__(a, b): return D(a.v - b.v, a.d - b.d)
    def __mul__(a, b): return D(a.v * b.v, a.d * b.v + a.v * b.d)
    def __truediv__(a, b): return D(a.v / b.v, (a.d * b.v - a.v * b.d) / b.v ** 2)
    def __neg__(a): return D(-a.v, -a.d)
    def pow(a, b):
        if b.d == 0:
            if b.v == 0: return D(1.0)
            if b.v == 1: return a
            if a.v < 0 and abs(b.v - round(b.v)) > 1e-12:         # an odd root of a negative number
                q = 1 / b.v
                if abs(q - round(q)) < 1e-9 and round(q) % 2: r = -(-a.v) ** b.v; return D(r, b.v * r / a.v * a.d)
                raise ValueError('root')
            n = round(b.v) if abs(b.v - round(b.v)) < 1e-12 else b.v
            return D(a.v ** n, n * a.v ** (n - 1) * a.d)
        r = a.v ** b.v
        return D(r, r * (b.d * math.log(a.v) + b.v * a.d / a.v))
F = {'sin': (math.sin, math.cos), 'cos': (math.cos, lambda x: -math.sin(x)), 'tan': (math.tan, lambda x: 1 / math.cos(x) ** 2),
     'ln': (lambda x: math.log(abs(x)), lambda x: 1 / x), 'log': (lambda x: math.log10(x), lambda x: 1 / x / math.log(10)),
     'sinh': (math.sinh, math.cosh), 'cosh': (math.cosh, math.sinh), 'tanh': (math.tanh, lambda x: 1 / math.cosh(x) ** 2),
     'arcsin': (math.asin, lambda x: 1 / math.sqrt(1 - x * x)), 'arccos': (math.acos, lambda x: -1 / math.sqrt(1 - x * x)), 'arctan': (math.atan, lambda x: 1 / (1 + x * x)),
     'arcsinh': (math.asinh, lambda x: 1 / math.sqrt(1 + x * x)), 'arccosh': (math.acosh, lambda x: 1 / math.sqrt(x * x - 1)), 'arctanh': (math.atanh, lambda x: 1 / (1 - x * x)),
    'arsinh': (math.asinh, lambda x: 1 / math.sqrt(1 + x * x)), 'arcosh': (math.acosh, lambda x: 1 / math.sqrt(x * x - 1)), 'artanh': (math.atanh, lambda x: 1 / (1 - x * x)),
     'sec': (lambda x: 1 / math.cos(x), lambda x: math.sin(x) / math.cos(x) ** 2), 'cosec': (lambda x: 1 / math.sin(x), lambda x: -math.cos(x) / math.sin(x) ** 2),
     'cot': (lambda x: 1 / math.tan(x), lambda x: -1 / math.sin(x) ** 2)}
NAMES = sorted(F, key=len, reverse=True)
class Bad(Exception): pass
class Reader:
    """env: letters to D; rate: ('u','x') to a number (du/dx, dy/du)"""
    def __init__(self, s, env, rate=None):
        self.s, self.i, self.env, self.rate = s.replace(' ', '').replace('−', '-'), 0, env, rate or {}
    def at(self, t): return self.s.startswith(t, self.i)
    def take(self, t):
        if not self.at(t): raise Bad('%r wanted at %d of %r' % (t, self.i, self.s))
        self.i += len(t)
    def whole(self):
        r = self.sum()
        if self.i < len(self.s): raise Bad('left %r of %r' % (self.s[self.i:], self.s))
        return r
    def sum(self):
        r = None
        while True:
            if self.at('+'): self.i += 1; r = self.term() if r is None else r + self.term()
            elif self.at('-'): self.i += 1; t = self.term(); r = -t if r is None else r - t
            elif r is None: r = self.term()
            else: return r
    def term(self):
        r = None
        while self.i < len(self.s):
            c = self.s[self.i]
            if c in '+)],=<>;' or c == '|' and self.bars: break
            if c == '-':
                if self.s[self.i - 1] not in '×÷/': break
                self.i += 1; r = r * -self.factor(); continue
            if c in '×*': self.i += 1; continue
            if c in '÷/': self.i += 1; r = r / (-self.factor(True) if self.at('-') and self.take('-') is None else self.factor()); continue
            if c == 'd' and self.stop_d(): break
            f = self.factor()
            r = f if r is None else r * f
        if r is None: raise Bad('nothing at %d of %r' % (self.i, self.s))
        return r
    def stop_d(self): return self.i + 1 < len(self.s) and self.s[self.i + 1] in 'xuwθt' and self.deep
    deep = bars = 0
    def integral(self):
        self.take('∫')
        lo = hi = None
        if self.at('['):
            self.take('['); lo = self.sum(); self.take(','); hi = self.sum(); self.take(']')
        a = self.i
        self.deep += 1
        g = D(1.0) if self.at('d') else self.sum()
        self.deep -= 1
        b = self.i
        self.take('d'); v = self.s[self.i]; self.i += 1
        if hi is None: return D(0.0, g.v * self.env[v].d)
        return D(simpson(lambda x: self.again(a, b, {v: D(x, 1.0)}).v, lo.v, hi.v))
    def again(self, a, b, env):
        if a == b: return D(1.0)
        r = Reader(self.s[a:b], dict(self.env, **env), self.rate)
        return r.whole()
    def factor(self, neg=False):
        r = self.atom()
        while self.i < len(self.s):
            c = self.s[self.i]
            if c in SUP:
                t = ''
                while self.i < len(self.s) and self.s[self.i] in SUP: t += SUP[self.s[self.i]]; self.i += 1
                r = r.pow(D(float(t)))
            elif c == '^': self.i += 1; r = r.pow(-self.atom() if self.at('-') and self.take('-') is None else self.atom())
            elif c == '!': self.i += 1; r = D(math.gamma(r.v + 1))
            elif c == '°': self.i += 1; r = r * D(math.pi / 180)
            else: break
        return r
    def atom(self):
        s = self.s
        m = re.compile(r'\((d²?)([a-z])\)÷\(d([a-zθ])²?\)').match(s, self.i)
        if m:
            self.i = m.end()
            k = (m.group(2), m.group(3))
            if m.group(1) == 'd²' or k not in self.rate: raise Bad('rate ' + m.group())
            return D(self.rate[k])
        if self.at('∫'): return self.integral()
        m = re.compile(r'\d+(\.\d+)?|\.\d+').match(s, self.i)
        if m: self.i = m.end(); return D(float(m.group()))
        if self.at('√'): self.i += 1; return self.bracket().pow(D(0.5))
        for n in NAMES:
            if self.at(n) and (self.at(n + '(') or self.at(n + '|') or s[self.i + len(n):self.i + len(n) + 1] in SUP or self.at(n + '^') or self.at(n + '⁻¹')):
                self.i += len(n)
                p = None
                if self.at('⁻¹'): self.i += 2; n = 'arc' + n
                if self.i < len(s) and s[self.i] in SUP: p = float(SUP[s[self.i]]); self.i += 1
                elif self.at('^'): self.i += 1; p = self.atom().v
                x = self.bracket()
                f, g = F[n]
                r = D(f(x.v), g(x.v) * x.d if x.d else 0.0)
                return r if p is None else r.pow(D(p))
        c = s[self.i:self.i + 1]
        if c in ('(', '|'): return self.bracket()
        if c == 'π': self.i += 1; return D(math.pi)
        if c == 'e' and 'e' not in self.env: self.i += 1; return D(math.e)
        if c in self.env: self.i += 1; return self.env[c]
        raise Bad('%r at %d of %r' % (c, self.i, s))
    def bracket(self):
        if self.at('|'): self.i += 1; self.bars += 1; r = self.sum(); self.bars -= 1; self.take('|'); return D(abs(r.v), r.d * (1 if r.v > 0 else -1))
        self.take('(')
        a = self.i
        d0, b0, self.deep, self.bars = self.deep, self.bars, 0, 0
        box = self.box()
        if box is None: self.i = a; r = self.sum()
        else: r = box
        self.deep, self.bars = d0, b0
        self.take(')')
        return r
    def box(self):                       # (F(x),a,b): [F(x)] from a to b
        d, k, cut = 0, self.i, []
        while k < len(self.s):
            c = self.s[k]
            if c in '([': d += 1
            elif c in ')]':
                if not d: break
                d -= 1
            elif c == ',' and not d: cut.append(k)
            k += 1
        if len(cut) != 2: return None
        t = self.s[self.i:cut[0]]
        lo, hi = Reader(self.s[cut[0] + 1:cut[1]], self.env).whole(), Reader(self.s[cut[1] + 1:k], self.env).whole()
        v = 'u' if re.search(r'(?<![a-z])u', t) else 'w' if re.search(r'(?<![a-z])w', t) else self.env.get('var', 'x')
        self.i = k
        f = lambda x: Reader(t, dict(self.env, **{v: D(x, 1.0)})).whole().v
        return D(f(hi.v) - f(lo.v))
def simpson(f, a, b, n=400):
    e = (b - a) * 1e-9
    h = (b - a) / n
    return (f(a + e) + f(b - e) + sum((4 if k % 2 else 2) * f(a + k * h) for k in range(1, n))) * h / 3
def value(s, env, rate=None): return Reader(s, env, rate).whole()
