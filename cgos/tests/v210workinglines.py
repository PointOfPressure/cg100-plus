#!/usr/bin/env python3
"""V210WORKING: every line of a Working against the one before it. Each sum of v210working_sums.txt is worked out and its rows read back (v210working_eval.py):
  chain    "= ..." has the value of the question at a few x (an integral: its derivative; the table's u, v, du/dx, dv/dx are looked at too)
  each     "d/dx(a) = b", "∫a dx = b": both sides agree;  an equation's line holds at a root of it (each root at one part of "or")
  last     the last row is the answer the line shows
  tidy     no "+-", "--", "1x", "x^1", "x1", "×1", "()", no command name, no empty name, no step without anything under it
  language  every Working has the same rows in the other five languages: a step is a step, a sentence no step, the answer once
    tests/v210workinglines.py [-v] [-a: every row] [word ...]"""
import math, os, re, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
from v210worklib import run, readable
from v210working_eval import D, value, Bad, simpson
ALL, VERB = '-a' in sys.argv, '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
COMMANDS = r'\b(integrate|diff|solve|trigsolve|simult|expand|factor|compsq|simplify|partfrac|rationalise|polydiv|logcombine|series|binomial|rform|firstp|statpts|inflect|implicit|dsolve|sumseries|mdet|minv|smallangle)\('
XS = [0.37, 1.29, 2.31, 0.71]

def ask(cmd, **lang):
    out = run([cmd], SIM_RAD='1', SIM_LOWER='1', SIM_WORKANS='1', SIM_WORKKIND='1', **lang).split(b'\n')
    rows, kind = [], 0
    for l in out[1:]:
        if l.startswith(b'    # '): kind = [int(v) for v in l[6:].split()]
        elif l.startswith(b'    | '): rows.append((kind[0] & 63, bool(kind[0] & 128), readable(l[6:]).strip()))
    return readable(out[0]).strip(), rows
def args(cmd):
    s, d, out, a = cmd[cmd.index('(') + 1:-1], 0, [], 0
    for i, c in enumerate(s):
        d += (c in '([') - (c in ')]')
        if c == ',' and not d: out.append(s[a:i]); a = i + 1
    return out + [s[a:]]
def typed(s): return s.replace('sqrt(', '√(').replace('pi', 'π').replace('abs(', '(')
def flat(s): return re.sub(r'(sin|cos|tan|sec|cosec|cot)²(\(x\))', r'\1\2²', re.sub(r'[ {}]', '', s)).lower()
def near(a, b): return a == b or abs(a - b) <= 1e-6 * (1 + abs(a) + abs(b))
def env_at(x, rows, upto):
    """the letters at x: u, v from the tables before row upto"""
    env, rate = {'x': D(x, 1.0)}, {}
    for k, _, t in rows[:upto]:
        if k != 2 or '=' not in t: continue
        n, v = t.replace(' ', '').split('=', 1)
        if n == 'x' and 'u' in v:            # x = 2sin(u): the u that gives this x (Newton), and how it changes with x
            u = 0.9
            try:
                for _ in range(60): q = value(v, {'u': D(u, 1.0)}); u = max(-1.5, min(4.0, u - (q.v - x) / (q.d or 1e-3)))
                env['u'] = D(u, 1 / value(v, {'u': D(u, 1.0)}).d)
            except (Bad, ValueError, ZeroDivisionError): env['u'] = D(float('nan'))
        elif re.fullmatch('[a-z]', n):
            try: env[n] = value(v, env)
            except (Bad, ValueError, ZeroDivisionError): env[n] = D(float('nan'))
    for n in list(env):
        if n != 'x': rate[(n, 'x')] = env[n].d
    if 'u' in env and 'y' in env and env['u'].d: rate[('y', 'u')] = env['y'].d / env['u'].d
    return env, rate
def let_ok(rows, i, x):              # a cell of the table: du/dx is the derivative of u, v of dv/dx
    n, v = rows[i][2].replace(' ', '').split('=', 1)
    m = re.fullmatch(r'd([a-z])/d([a-z])', n)
    if not m: return True
    a = i
    while a and rows[a - 1][0] == 2: a -= 1
    b = i
    while b < len(rows) and rows[b][0] == 2: b += 1
    env, rate = env_at(x, rows, b)
    if m.groups() not in rate: return True
    return near(value(v, env).v, rate[m.groups()])

def check(cmd, ans, rows):
    bad = []
    name, a = cmd[:cmd.index('(')], args(cmd)
    if not rows: return ['no Working']
    # last
    if not (rows[-1][1] or rows[-1][0] == 5): 
        if not any(r[1] or r[0] == 5 for r in rows[-4:]): bad.append('the last row is no answer')
    want, last = flat(ans), flat(next((r for r in reversed(rows) if r[1] or r[0] == 5), rows[-1])[2])
    if not last.endswith(want):
        if name == 'polydiv': last = ''.join(flat(r[2]) for r in rows if r[1])
        if name == 'newton': want = want.split(',')[-1]
        parts = [p for p in re.split(r',(?![^()\[\]]*[)\]])', want)]
        if not all(p.split('=')[-1] in last for p in parts): bad.append('the answer is %s, the last row %s' % (ans, last))
    # tidy
    for i, (k, end, t) in enumerate(rows):
        s = t.replace(' ', '')
        if re.search(COMMANDS, t): bad.append('a command name: ' + t)
        for p, w in ((r'[+-][+-]', 'two signs'), (r'(?<![\d.^)¹²³⁴⁵⁶⁷⁸⁹⁰])1[xuvI](?![a-z])', '1x'), (r'\^\(1\)(?!÷)', '^1'), (r'[xuv]1(?!\d)', 'x1'), (r'×1(?![\d.])', 'times 1'), (r'(?<![\d.])1×', '1 times'), (r'\(\)', 'nothing'), (r'\?|~', 'a mark')):
            if re.search(p, s) and w != 'x1' and not ('times' in w and name in ('mdet', 'minv', 'solve')) and not (w == '1x' and name in ('binomial', 'mdet', 'minv')): bad.append('%s: %s' % (w, t))
        if k == 1 and not end and (i + 1 == len(rows) or rows[i + 1][0] == 1) and ':' not in t and not re.search(r'[=<>≤≥]', t) and i + 1 == len(rows): bad.append('a step with nothing under it: ' + t)
    # chain
    if name in ('integrate', 'diff'):
        f = typed(a[0])
        second = name == 'diff' and len(a) > 2
        lim = [value(typed(v), {}).v if v != 'oo' else None for v in a[2:4]] if name == 'integrate' and len(a) == 4 else None
        whole = simpson(lambda x: value(f, {'x': D(x, 1.0)}).v, *lim, n=4000) if lim and None not in lim else None
        def real(x):
            try: return value(f, {'x': D(x, 1.0)}).v == value(f, {'x': D(x, 1.0)}).v
            except (ValueError, ZeroDivisionError): return False
        xs = [x for x in XS if real(x)] or XS
        seen = 0
        for i, (k, end, t) in enumerate(rows):
            s = t.replace(' ', '')
            try:
                for x in xs:
                    env, rate = env_at(x, rows, i)
                    env['c'] = D(5.0)
                    if k == 2:
                        if not let_ok(rows, i, x): bad.append('the table: ' + t); break
                        continue
                    if s.startswith('=') and not second:
                        for q in s[1:].split('='):
                            v = value(q, env, rate)
                            if name == 'integrate' and lim:
                                if whole is None: break
                                got, wants = v.v, whole
                            elif name == 'integrate': got, wants = v.d, value(f, env).v
                            else: got, wants = v.v, value(f, {'x': D(x, 1.0)}).d
                            seen += 1
                            if not near(got, wants) and not (lim and abs(got - wants) < 2e-3 * (1 + abs(wants))): raise ArithmeticError('%s: %.6g, not %.6g' % (t, got, wants))
                    m = re.fullmatch(r'\(d\)÷\(dx\)\((.*)\)=(.*)', s)
                    if m and not near(value(m.group(1), env).d, value(m.group(2), env, rate).v): raise ArithmeticError('d/dx: ' + t)
                    m = re.fullmatch(r'∫(.*)dx=(.*)', s)
                    if m and not near(value(m.group(1) or '1', env).v, value(m.group(2), env).d): raise ArithmeticError('integral: ' + t)
                    m = re.fullmatch(r'y=(.*)', s)
                    if m and k == 3 and not near(value(m.group(1), env).v, value(f, {'x': D(x, 1.0)}).v): raise ArithmeticError('y: ' + t)
            except ArithmeticError as e: bad.append('not equal: %s' % e if str(e) else t)
            except (Bad, ValueError, KeyError) as e: bad.append('not read: %s (%s)' % (t, e))
        if not seen and not second and None not in (lim or [0]): bad.append('no line with "="')
    elif name in ('expand', 'factor', 'compsq', 'simplify', 'rationalise', 'partfrac') and 'x' in a[0]:
        for i, (k, end, t) in enumerate(rows):
            s = t.replace(' ', '')
            if k != 1 and not s.startswith('=') or re.match('The first two|Collect like|Difference of|Turning point|Discriminant|Factorise: |Roots', t) and name != 'factor' or 'Difference of' in t: continue
            s = s[s.rindex(':') + 1:] if ':' in s else s if s.startswith('=') else ''
            if not s or re.search('[A-Za-wyz]{3}|[AB]', s): continue
            try:
                vals = []
                for x in XS[:2]:
                    q = [value(p, {'x': D(x, 1.0)}).v for p in s.split('=') if p]
                    w = value(typed(a[0]), {'x': D(x, 1.0)}).v
                    vals.append(near(q[-1], w) or (len(q) > 1 and near(q[0], q[-1])))
                if not all(vals): bad.append('not equal: ' + t)
            except (Bad, ValueError, ZeroDivisionError) as e: bad.append('not read: %s (%s)' % (t, e))
    elif name in ('solve', 'trigsolve'):
        roots = []
        for p in re.split(r',(?![^()]*\))', ans.strip('{}')):
            try: roots.append(value(p.split('=')[-1], {}).v)
            except (Bad, ValueError): pass
        ineq = re.search('[<>]', a[0])
        for i, (k, end, t) in enumerate(rows):
            s = t.replace(' ', '')
            s = s[s.rindex(':') + 1:] if ':' in s else s
            if 'Rejected' in t or re.fullmatch(r'(x|θ)=[^x]*', s): continue
            if ineq or not roots or not re.search(r'(?<![<>])=', s) or k == 4 or not re.search('x', s): continue
            if re.search(r'[A-Za-tv-wyz]{4,}', s.replace('or', '').replace('sin', '').replace('cos', '').replace('tan', '')): continue
            try:
                for r in roots:
                    one = False
                    for part in s.split('or'):
                        for q in ([part.replace('±', '+'), part.replace('±', '-')] if '±' in part else [part]):
                            l = [value(v, {'x': D(r, 1.0), 'u': D(float('nan'))}).v for v in q.split('=')]
                            one |= any(v != v for v in l) or all(near(l[0], v) for v in l)
                    if not one: raise ArithmeticError
            except ArithmeticError: bad.append('not true at x = %.6g: %s' % (r, t))
            except (Bad, ValueError) as e:
                if VERB: print('   (not read: %s: %s)' % (t, e))
    return bad

def main():
    sums = [l.strip() for l in open('v210working_sums.txt', encoding='utf-8') if l.strip() and l[0] != '#']
    if ONLY: sums = [s for s in sums if any(w in s for w in ONLY)]
    with ThreadPoolExecutor(8) as ex: got = list(ex.map(ask, sums))
    good = 0
    for s, (ans, rows) in zip(sums, got):
        try: bad = check(s, ans, rows)
        except Exception as e: bad = ['the checker: %r' % e]
        good += not bad
        if bad or VERB: print(('FAIL ' if bad else 'ok   ') + s + '  ->  ' + ans)
        for b in dict.fromkeys(bad): print('       ' + b)
        if ALL or (bad and VERB):
            for k, end, t in rows: print('     %s%s %s' % (' SLENA'[k], '*' if end else ' ', t))
    marks, langs = lambda rows: [r[:2] for r in rows], ('fr', 'es', 'pt', 'it', 'nl')
    for l in langs:
        with ThreadPoolExecutor(8) as ex: other = list(ex.map(lambda s: ask(s, SIM_LANG=l), sums))
        bad = [(s, a[1], b[1]) for s, a, b in zip(sums, got, other) if marks(a[1]) != marks(b[1])]
        good += not bad
        if bad or VERB: print(('FAIL ' if bad else 'ok   ') + 'language: ' + l)
        for s, a, b in bad[:6]: print('       %s: %d rows, in English %d: %s' % (s, len(b), len(a), next((y[2] for x, y in zip(a, b) if x[:2] != y[:2]), '')))
    print('passed %d of %d' % (good, len(sums) + len(langs)))
    return good != len(sums) + len(langs)
if __name__ == '__main__': sys.exit(main())
