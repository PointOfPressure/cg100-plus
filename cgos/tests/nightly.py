#!/usr/bin/env python3
"""V210NIGHTLY: looks for wrong answers. Questions of the kinds A-level, Further Maths and GCSE papers ask are made from a seed, typed into the
simulator, and each answer is checked by SymPy or mpmath, never by CG100+ (nightly_kinds.py). GitHub runs it every night
(.github/workflows/nightly.yml); here:
    nightly.py run [--minutes M | --rounds N] [--seed DATE] [--part K/N] [--jobs J] [--kinds a,b] [--out FILE]
                                      asks until the time is over and writes findings.json; exit 1 if there is one that isn't known
    nightly.py again SEED KIND        one question once more: what is typed, what CG100+ says, what is right, and its smallest form
    nightly.py show FILE...           what was found, for a person (Markdown): each cause once, the known ones apart
    nightly.py merge OUT FILE...      several machines' files as one
    nightly.py kinds                  the kinds and how many questions a round has of each
A finding is a wrong answer, Working whose lines are not equal, a crash or a hang (over 20 s of processor time). "It says it can't" is counted by
kind and is none; neither is an answer the checker is not sure of. nightly-known.txt has the findings that are known, each with a line on why.
Needs: cgos/sim/build.sh, python3 with SymPy (CG_VENV: a venv that has it)."""
import glob, json, os, random, re, resource, signal, subprocess, sys, threading, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try: import sympy
except ImportError: sys.path.append((glob.glob(os.path.join(os.environ.get('CG_VENV', os.path.expanduser('~/dev/cg100/venv')), 'lib/python3*/site-packages')) or [''])[0])
for k in [k for k in os.environ if k.startswith('SIM_')]: del os.environ[k]
import warnings; warnings.filterwarnings('ignore')
SIM = os.path.abspath(os.environ.get('NIGHTLY_SIM', HERE + '/../sim/build/sim'))
KNOWN = HERE + '/nightly-known.txt'
HANG = 20               # seconds of processor time for one question
CHECK = 40              # seconds for the checker of one: after them it is not sure
ROUND = {'working': 24, 'equation': 24, 'integral': 24, 'definite': 20, 'trig': 24, 'graph': 16, 'polynomial': 16, 'inequality': 16, 'simplify': 16}      # (the others: 12)
import nightly_kinds as nk
from nightly_kinds import KINDS, Cant, Unsure, Wrong
from sciplay import plain               # (here, before the work is split: it makes a temporary folder that this process takes away)
from v210worklib import readable

# ---- asking
def standin():
    """the simulator draws with the OS image's fonts, or with the stand-in for them that anybody can make (sim/standin.py)"""
    p = os.environ.get('CG100_OS') or os.path.join(os.path.dirname(SIM), 'standin.bin')
    if not os.path.exists(p): subprocess.run([sys.executable, HERE + '/../sim/standin.py', p], check=True)
    os.environ['CG100_OS'] = os.path.abspath(p)
def sim(args, text, env, secs):
    """(what it wrote on stderr, on stdout, None or how it ended)"""
    e = dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, **env)
    def limit(): resource.setrlimit(resource.RLIMIT_CPU, (secs, secs + 1)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try: p = subprocess.run([SIM.encode()] + [a.encode('latin-1') for a in args], input=text.encode('latin-1'), capture_output=True, env=e, preexec_fn=limit, timeout=secs * 15)
    except subprocess.TimeoutExpired as t: return (t.stderr or b'').decode('latin-1'), (t.stdout or b'').decode('latin-1'), 'hang'
    end = None if p.returncode == 0 else 'hang' if -p.returncode in (signal.SIGXCPU, signal.SIGKILL) else 'crash (%s)' % (signal.Signals(-p.returncode).name if p.returncode < 0 else 'exit %d' % p.returncode)
    return p.stderr.decode('latin-1'), p.stdout.decode('latin-1'), end

def env_of(q):
    if q['way'] == 'cas': return dict(SIM_CASTEXT='1', SIM_WORKROWS='1', SIM_WORKASCII='1', **({'SIM_DEG': '1'} if q.get('deg') else {'SIM_RAD': '1'}), **({'SIM_ABI': '1'} if q.get('abi') else {}))
    if q['way'] == 'form': return dict(SIM_APP='forms', **({'SIM_RAD': '1'} if q.get('rad') else {}))
    return {'SIM_RAD': '1'}
def script(qs):
    """(arguments, stdin) that asks these, all of one way and one setting"""
    w = qs[0]['way']
    if w == 'cas': return ['--cas'] + [a for i, q in enumerate(qs) for a in (q['q'], 'nightly%d(' % i)], ''        # (no command: it says so, and that ends the answer)
    if w == 'eval': return ['--eval'], ''.join('%s\n%s\n' % (q['mode'], q['q']) for q in qs)
    if w == 'value': return ['--value'], ''.join(q['q'] + '\n' for q in qs)
    o = []
    for q in qs: o += ['echo\t@@', 'open\t1\t%d\t0' % q['n']] + ['set\t%d\t%s' % (i, v) for i, v in q['f'].items()] + ['solve', 'dump', 'close']
    return [], '\n'.join(o) + '\n'
def answers_of(qs, err, out):
    """what each said (fewer, if it stopped in the middle)"""
    w, res = qs[0]['way'], []
    if w == 'cas':
        cur = last = None
        for l in err.split('\n'):
            if re.match(r'not a command: nightly\d+\($', l):
                cur = cur or dict(shown='', text=None, notes='', rows=[])
                # (an answer that is only words leaves Ans as it was, and that is what "=" prints then)
                if last and cur['text'] == last[0] and re.search(r'(?!sqrt|cosec|sinh|cosh|tanh)[A-Za-z]{4}|^No ', cur['shown']): cur['text'] = None
                elif cur['text']: last = cur['text'], cur['shown']
                res.append(cur); cur = None; continue
            if cur is None: cur = dict(shown=l, shown_plain=readable(l.encode('latin-1')), text=None, notes='', rows=[])
            elif l.startswith('    = '): cur['text'] = cur['text'] or l[6:]
            elif l.startswith('    | '): cur['rows'].append(readable(l[6:].encode('latin-1')).replace('`pm', '±'))
            elif l.startswith('    note'): cur['notes'] += l[10:]
    elif w == 'eval':
        for l in out.split('\n'):
            m = re.match(r'OK (.*) \| (\S+) \| (\S+)$', l)
            if m: res.append(dict(shown=m[1], err='', re=float(m[2]), im=float(m[3])))
            elif l.startswith('ERR'): res.append(dict(shown=l, err=l, re=0, im=0))
    elif w == 'value':
        n, import_ = 2 * len(nk.Graph.XS), __import__('struct')
        L = [l.split(' ') for l in out.split('\n') if l]
        for i in range(0, len(L) - n + 1, n): res.append(dict(shown='', err='', rows=[(t[0] == '1', import_.unpack('>d', bytes.fromhex(t[1]))[0]) for t in L[i:i + n]]))
    else:
        for l in err.split('\n'):
            t = l.split('\t')
            if l == '@@': res.append(dict(shown='', ans=[], rows=[], err='', refused='', open=True)); continue
            if not res: continue
            r = res[-1]
            if t[0] == 'ANS': r['ans'].append((plain(t[2]), t[6] if len(t) > 6 else '', None if t[5] in ('nan', '-nan') else float(t[5])))
            elif t[0] == 'LINE' and len(t[3]) < 220: r['rows'].append(re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '^(' + ''.join(str('⁰¹²³⁴⁵⁶⁷⁸⁹'.index(c)) for c in m[0]) + ')', readable(t[3].encode('latin-1'))).replace('÷', '/').replace('×', '*').replace('√', 'sqrt'))
            elif t[0] == 'ERR':
                why = ' '.join(plain(c) for c in t[1:4] if c)
                if t[5] == 'solve': r['err'] = why or 'refused'
                else: r['refused'] = r['refused'] or '%s: %s' % (t[5], why)
            elif t[0] == 'SOLVE': r['solved'] = t[1]
        for r in res: r['shown'] = '; '.join((n.strip() + ' ' + s.strip()).strip() for n, s, v in r['ans'])[:400] or r['err']
        for r, q in zip(res, qs):
            if r['refused']: r['ans'], r['err'] = [], 'a value was refused, ' + r['refused']
    return res
def ask(qs):
    """[(its answer or None, None or how the simulator ended on it)]: together, and one by one if that went wrong"""
    if not qs: return []
    res = [None] * len(qs)
    groups = {}
    for i, q in enumerate(qs): groups.setdefault((q['way'], str(env_of(q))), []).append(i)
    for ix in groups.values():
        part = [qs[i] for i in ix]
        err, out, end = sim(*script(part), env_of(part[0]), HANG)
        got = answers_of(part, err, out)
        if end is None and len(got) == len(part):
            for i, g in zip(ix, got): res[i] = (g, None)
        elif len(part) == 1: res[ix[0]] = (got[0] if got else None, end or 'crash (no answer)')
        else:
            for i in ix: res[i] = ask([qs[i]])[0]
    return res

# ---- judging
class TooLong(Exception): pass
def judge(name, p, q, a, end, secs=CHECK):
    """(ok | cant | unsure | wrong, fault, right, how)"""
    if end: return 'wrong', 'it never ends' if end == 'hang' else 'it crashes', 'an answer or a message', 'over %d s of processor time' % HANG if end == 'hang' else end
    def late(*_): raise TooLong
    old = signal.signal(signal.SIGALRM, late); signal.alarm(secs)
    try:
        try: KINDS[name].judge(p, a)
        except Cant as e: return 'cant', str(e), '', ''
        # the plain sums in its lines
        if a.get('rows') and q['way'] in ('cas', 'form') and not re.match('No |Skew|Parallel', a.get('shown', '')):
            for l in a['rows']:
                if isinstance(l, str):
                    f = nk.false_line(l, bool(q.get('deg')) or q['way'] == 'form')
                    if f: raise Wrong('a line of the Working is not true', f, 'both sides of "%s" worked out' % l)
        return 'ok', '', '', ''
    except Wrong as e: return 'wrong', e.fault, e.right[:300], e.how[:300]
    except Unsure as e: return 'unsure', str(e)[:100], '', ''
    except TooLong: return 'unsure', 'the checker took too long', '', ''
    except Exception as e: return 'unsure', '%s: %s' % (type(e).__name__, str(e)[:80]), '', ''
    finally: signal.alarm(0); signal.signal(signal.SIGALRM, old)
def typed(q):
    if q['way'] != 'form': return q['q'] + (' in degrees' if q.get('deg') else '') + (' in Complex Mode' if q.get('abi') or q.get('mode') == '@abi' else '')
    return 'form %d (%s): ' % (q['n'], form_name(q['n'])) + ', '.join('%s %s' % (i, v) for i, v in q['f'].items())
_names = {}
def form_name(n):
    if not _names:
        for l in sim([], 'list\t1\n', {'SIM_APP': 'forms'}, 20)[0].split('\n'):
            t = l.split('\t')
            if t[0] == 'FORM': _names[int(t[2])] = t[3]
    return _names.get(n, '?')
def by_hand(q):
    """the same without nightly.py"""
    sh = lambda s: "'" + s.replace("'", "'\\''") + "'"
    args, text = script([q])
    env = ' '.join('%s=%s' % kv for kv in env_of(q).items())
    if q['way'] == 'cas': args = args[:2]
    return ('printf %s | ' % sh(text.replace('%', '%%').replace('\n', '\\n').replace('\t', '\\t')) if text else '') + env + ' cgos/sim/build/sim ' + ' '.join(map(sh, args)) + (' > /dev/null' if q['way'] == 'cas' else '')

# ---- a question from its seed, and made smaller
def question(name, seed):
    for k in range(50):
        p = KINDS[name].make(random.Random('%s %s %d' % (name, seed, k)))
        try: q = KINDS[name].ask(p)
        except Exception: q = None
        if q: return p, q
    raise SystemExit('kind %s makes no question from %s' % (name, seed))
def smaller(p):
    """the same question with one thing less in it, the biggest steps first"""
    if isinstance(p, bool) or p is None: return
    if isinstance(p, int):
        for v in dict.fromkeys((0, 1, 2, -p if p < 0 else p, p // 2 if p > 0 else -(-p // 2), p - 1 if p > 0 else p + 1)):
            if v != p and (abs(v) < abs(p) or p < 0 <= v): yield v
        return
    if not isinstance(p, tuple): return
    if p and p[0] == 'text':                    # (a sum that is only text: its numbers)
        for m in re.finditer(r'\d+', p[2]):
            for v in smaller(int(m[0])): yield (p[0], p[1], p[2][:m.start()] + str(v) + p[2][m.end():])
        return
    tree = nk.is_tree(p)
    if tree:
        for c in p[1:]: yield c
        if p[0] != 'q': yield 'x'
    for i, c in enumerate(p):
        if not (tree and i == 0):
            for v in smaller(c): yield p[:i] + (v,) + p[i + 1:]
def size(p): return len(repr(p)), sum(int(n) for n in re.findall(r'\d+', repr(p)))
def shrink(name, p, fault, until):
    """the smallest question with the same fault that is found before the time is over"""
    q = KINDS[name].ask(p)
    seen = {repr(p)}
    while time.time() < until:
        c = []
        for s in smaller(p):
            if repr(s) in seen: continue
            seen.add(repr(s))
            try: t = KINDS[name].ask(s)
            except Exception: t = None
            if t: c.append((s, t))
        c.sort(key=lambda s: size(s[0]))
        for i in range(0, len(c), 8):
            if time.time() > until: break
            part = c[i:i + 8]
            bad = lambda s, t, a, end: judge(name, s, t, a, end, 10)[:2] == ('wrong', fault)
            hit = next(((s, t) for (s, t), (a, end) in zip(part, ask([t for _, t in part])) if bad(s, t, a, end) and bad(s, t, *ask([t])[0])), None)       # (by itself as well)
            if hit: p, q = hit; break
        else: break
        if not hit: break
    return p, q
def cause(name, fault, q):
    """the same for two questions that differ only in their numbers"""
    s = q['q'] if q['way'] != 'form' else 'form%d:%s' % (q['n'], ','.join('%s=%s' % (i, v if v[0] == '#' else re.sub(r'\d+\.?\d*', 'n', v)) for i, v in q['f'].items()))
    if q['way'] != 'form': s = re.sub(r'\d+', 'n', s)
    return ('%s|%s|%s' % (name, fault, s.replace('~', '-'))).replace(' ', '_')

def look(job):
    """a batch of one kind: (counts, findings)"""
    name, seeds, secs, last, t = *job, time.time()
    qs = [question(name, s) for s in seeds]
    n = dict(asked=0, ok=0, cant=0, unsure=0, wrong=0, secs=0.0); why, found = {}, []
    for s, (p, q), (a, end) in zip(seeds, qs, ask([q for _, q in qs])):
        v, fault, right, how = judge(name, p, q, a, end)
        n['asked'] += 1; n[v] += 1
        if v in ('cant', 'unsure'): k = v + ': ' + re.sub(r'\d+', 'n', fault)[:60]; why[k] = why.get(k, 0) + 1
        if v != 'wrong': continue
        f = dict(kind=name, seed=s, fault=fault, asked=typed(q))
        # by itself: is it wrong there too?
        a2, end2 = ask([q])[0]
        if judge(name, p, q, a2, end2)[0] != 'wrong': f.update(alone=False, typed=typed(q), said=said(a, end), right=right, how=how + '. By itself it is right: only after the others of its batch', before=[typed(x) for _, x in qs[:seeds.index(s)]], cause='%s|only_after_others|%s' % (name, fault.replace(' ', '_')), by_hand=''); found.append(f); continue
        p2, q2 = shrink(name, p, fault, min(time.time() + secs, last))          # (GitHub's machine is stopped soon after the time given)
        a2, end2 = ask([q2])[0]
        v2 = judge(name, p2, q2, a2, end2)
        if v2[0] != 'wrong': p2, q2, a2, end2, v2 = p, q, a, end, (v, fault, right, how)
        f.update(typed=typed(q2), said=said(a2, end2), right=v2[2], how=v2[3], cause=cause(name, v2[1], q2), by_hand=by_hand(q2), lines=(a2 or {}).get('rows', [])[:30] if q2['way'] in ('cas', 'form') else [])
        found.append(f)
    n['secs'] = time.time() - t
    return name, n, why, found
def said(a, end):
    if end: return end
    s = a.get('shown_plain') or plain(a.get('shown', ''))
    if a.get('text'): s += '   [%s]' % a['text']
    return s[:500]

def options(a, **d):
    rest = []
    a = list(a)
    while a:
        k = a.pop(0)
        if k.startswith('--') and k[2:] in d: d[k[2:]] = a.pop(0)
        else: rest.append(k)
    return d, rest
def seeds_of(seed, part, r, n):
    """round r on machine part: a question's seed says which night, machine and place it was"""
    return ['%s-%d-%d' % (seed, part, r * 100 + i) for i in range(n)]
def run(a):
    o, rest = options(a, minutes='0', rounds='0', seed=time.strftime('%Y%m%d', time.gmtime()), part='1/1', jobs=str(min(4, os.cpu_count() or 1)), kinds=','.join(KINDS), out=HERE + '/out/nightly/findings.json', scale='1')
    if rest: sys.exit('nightly.py run: what is ' + ' '.join(rest) + '?')
    if not re.fullmatch(r'[\w.]{1,20}', o['seed']): sys.exit('a seed is letters and digits')
    names, part, minutes, rounds = o['kinds'].split(','), int(o['part'].split('/')[0]), float(o['minutes']), int(o['rounds'])
    if not minutes and not rounds: minutes = 5
    standin()
    t0 = time.time(); end = t0 + minutes * 60 if minutes else float('inf')
    count, whys, found, waiting = {n: {} for n in names}, {n: {} for n in names}, [], []
    def jobs():
        r = 0
        while (not rounds or r < rounds) and time.time() < end:
            for n in names:
                k = max(1, int(ROUND.get(n, 12) * float(o['scale'])))
                yield n, seeds_of(o['seed'], part, r, k), 60 if minutes else 15, end + 60
            r += 1
    def take(f):
        name, n, why, fs = f.result()
        for k, v in n.items(): count[name][k] = count[name].get(k, 0) + v
        for k, v in why.items(): whys[name][k] = whys[name].get(k, 0) + v
        found.extend(fs)
    with ProcessPoolExecutor(int(o['jobs'])) as ex:
        for j in jobs():
            if time.time() > end: break
            waiting.append(ex.submit(look, j))
            while len(waiting) > int(o['jobs']):
                take(waiting.pop(0))
        for f in waiting: take(f)
    res = dict(seed=o['seed'], parts=[part], minutes=round((time.time() - t0) / 60, 1), kinds=count, why=whys, findings=found, commit=commit())
    os.makedirs(os.path.dirname(os.path.abspath(o['out'])), exist_ok=True)
    with open(o['out'], 'w') as f: json.dump(res, f, indent=1)
    text, new = page([res])
    print(text)
    return bool(new)
def commit():
    try: return os.environ.get('GITHUB_SHA') or subprocess.run(['git', '-C', HERE, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    except OSError: return ''

# ---- reading
def known():
    """[(pattern of a cause, why)]: * stands for anything"""
    r = []
    for l in open(KNOWN, encoding='utf-8') if os.path.exists(KNOWN) else []:
        if l.strip() and l[0] != '#':
            c, _, w = l.strip().partition('  ')
            r.append((re.compile('.*'.join(map(re.escape, c.split('*')))), w.strip()))
    return r
def causes(res):
    """{cause: its findings, the smallest first}"""
    c = {}
    for r in res:
        for f in r['findings']: c.setdefault(f['cause'], []).append(f)
    for v in c.values(): v.sort(key=lambda f: len(f['typed']))
    return dict(sorted(c.items(), key=lambda kv: (-len(kv[1]), kv[0])))
def page(res):
    """(Markdown, the causes that aren't known)"""
    K, C = known(), causes(res)
    why = lambda c: next((w for p, w in K if p.fullmatch(c)), None)
    new, old = [c for c in C if why(c) is None], [c for c in C if why(c) is not None]
    tot = {}
    for r in res:
        for n, k in r['kinds'].items():
            t = tot.setdefault(n, {})
            for i, v in k.items(): t[i] = t.get(i, 0) + v
    asked = sum(t.get('asked', 0) for t in tot.values())
    o = ['## ' + ('%d new wrong answer%s' % (len(new), 's' * (len(new) > 1)) if new else 'Nothing new'), '',
         '%d questions, seed %s, %d machine%s. %d right, %d it says it can\'t do, %d the checker is not sure of, %d wrong (%d causes, %d of them known).' % (
             asked, ', '.join(sorted({r['seed'] for r in res})), sum(len(r['parts']) for r in res), 's' * (sum(len(r['parts']) for r in res) > 1), *[sum(t.get(k, 0) for t in tot.values()) for k in ('ok', 'cant', 'unsure', 'wrong')], len(C), len(old)), '']
    for i, c in enumerate(new, 1):
        f = C[c][0]
        o += ['### %d. %s: %s' % (i, KINDS[f['kind']].topic if f['kind'] in KINDS else f['kind'], f['fault']), '', '```',
              'typed:   ' + f['typed']] + (['made from: ' + f['asked']] if f['asked'] != f['typed'] else []) + ['CG100+:  ' + f['said'], 'right:   ' + f['right'], 'checked: ' + f['how'], 'again:   python3 cgos/tests/nightly.py again %s %s' % (f['seed'], f['kind'])]
        if f['by_hand']: o.append('by hand: ' + f['by_hand'])
        if f.get('before'): o.append('after:   ' + ' ; '.join(f['before'][-4:]))
        o += ['cause:   ' + c, '```']
        if len(C[c]) > 1: o.append('%d times: ' % len(C[c]) + ', '.join(g['seed'] for g in C[c][:8]))
        o.append('')
    if old: o += ['**Known** (cgos/tests/nightly-known.txt):', ''] + ['- %s x%d: `%s` %s' % (KINDS[C[c][0]['kind']].topic if C[c][0]['kind'] in KINDS else '?', len(C[c]), C[c][0]['typed'], why(c)) for c in old] + ['']
    o += ['<details><summary>By kind</summary>', '', '| kind | asked | right | can\'t | not sure | wrong | seconds |', '|---|---|---|---|---|---|---|']
    o += ['| %s | %s |' % (n, ' | '.join(str(round(t.get(k, 0))) for k in ('asked', 'ok', 'cant', 'unsure', 'wrong', 'secs'))) for n, t in tot.items()]
    o += ['', 'Why not (most first):', '']
    for n in tot:
        w = {}
        for r in res:
            for k, v in r['why'].get(n, {}).items(): w[k] = w.get(k, 0) + v
        if w: o.append('- %s: ' % n + '; '.join('%s x%d' % (k.replace('\n', ' '), v) for k, v in sorted(w.items(), key=lambda kv: -kv[1])[:5]))
    return '\n'.join(o + ['', '</details>', '']), new
def merge(files):
    rs = [json.load(open(f)) for f in files]
    if not rs: sys.exit('nothing to merge')
    m = dict(seed=rs[0]['seed'], parts=[p for r in rs for p in r['parts']], minutes=max(r['minutes'] for r in rs), commit=rs[0]['commit'], kinds={}, why={}, findings=[f for r in rs for f in r['findings']])
    for r in rs:
        for k in ('kinds', 'why'):
            for n, d in r[k].items():
                t = m[k].setdefault(n, {})
                for i, v in d.items(): t[i] = t.get(i, 0) + v
    return m
def tell(title, name, p, q):
    a, end = ask([q])[0]; v = judge(name, p, q, a, end)
    print('%-9s %s\n%-9s %s' % (title, typed(q), 'CG100+:', said(a, end)))
    if q['way'] in ('cas', 'form'): print(''.join('            | %s\n' % l for l in (a or {}).get('rows', [])), end='')
    print('%-9s %s' % ('verdict:', v[0] + (', ' + v[1] if v[1] else '')))
    if v[0] == 'wrong': print('%-9s %s\n%-9s %s\n%-9s %s' % ('right:', v[2], 'checked:', v[3], 'by hand:', by_hand(q)))
    print()
    return v
def again(seed, name):
    if name not in KINDS: sys.exit('the kinds: ' + ' '.join(KINDS))
    standin()
    p, q = question(name, seed)
    v = tell('asked:', name, p, q)
    if v[0] == 'wrong':
        p2, q2 = shrink(name, p, v[1], time.time() + 60)
        if p2 != p: tell('smallest:', name, p2, q2)
    return v[0] == 'wrong'

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['run']: sys.exit(run(a[1:]))
    if a[:1] == ['again'] and len(a) == 3: sys.exit(again(a[1], a[2]))
    if a[:1] == ['show'] and a[1:]: t, n = page([json.load(open(f)) for f in a[1:]]); print(t); sys.exit(bool(n))
    if a[:1] == ['merge'] and a[2:]:
        m = merge(a[2:])
        with open(a[1], 'w') as f: json.dump(m, f, indent=1)
        sys.exit(0)
    if a[:1] == ['kinds']: print('\n'.join('%-14s %3d  %s' % (n, ROUND.get(n, 12), k.topic) for n, k in KINDS.items())); sys.exit(0)
    print(__doc__); sys.exit(2)
