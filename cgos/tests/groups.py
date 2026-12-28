#!/usr/bin/env python3
"""Which suites a change needs. The rules are in groups.txt.
    groups.py pick [BASE]     the suites for everything that is different from BASE, uncommitted and new files too: the quick ones,
                              "--", the slow ones. BASE: a commit; none: where this branch left main
    groups.py why [BASE]      the same for people: each changed file and what it asks for
    groups.py split SUITE...  these suites as "quick -- slow", the slow ones in the order they should start"""
import fnmatch, functools, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
T = 'cgos/tests/'


def rules(path=os.path.join(HERE, 'groups.txt')):
    r = {}
    for l in open(path):
        if l[0] != '#' and ':' in l:
            k, v = l.split(':', 1)
            r[k.strip()] = v.split()
    return r


R = rules()
SLOW = [k for k in R if k not in ('all', 'none', 'macros', 'notes')]
hit = lambda f, pats: any(fnmatch.fnmatchcase(f, p) for p in pats)


def suites():
    return [l.split()[0] for l in open(os.path.join(HERE, 'baseline.txt')) if len(l.split()) == 3]


def split(names):
    names = set(names)
    return [n for n in suites() if n in names and n not in SLOW] + sorted(names - set(suites()) - set(SLOW)), [n for n in SLOW if n in names]


def git(*a, bad=''):
    p = subprocess.run(['git', '-C', ROOT, *a], capture_output=True)
    return p.stdout.decode('utf-8', 'replace') if p.returncode == 0 else bad


def base():
    for m in ('main', 'origin/main', 'upstream/main'):
        b = git('merge-base', 'HEAD', m).strip()
        if b: return b
    return None


def changed(b):
    f = git('diff', '--name-only', '--no-renames', '-z', b, bad=None)
    return None if f is None else sorted({x for x in (f + git('ls-files', '-o', '--exclude-standard', '-z')).split('\0') if x})


def calculator_only(text, macros=R['macros']):
    """the lines that only the calculator's build compiles, or that this can't tell"""
    out, stack = [], []                              # each #if: True = its lines count now
    for l in re.sub(r'\\\n', ' ', text).split('\n'):
        m = re.match(r'\s*#\s*(if|ifdef|ifndef|elif|else|endif)\b(.*)', l)
        if not m:
            if any(s[0] for s in stack): out.append(l.strip())
            continue
        k, c = m[1], re.sub(r'/\*.*?\*/|//.*', '', m[2]).strip()
        ours = any(re.search(r'\b%s\b' % x, c) for x in macros)
        if k == 'endif': stack and stack.pop()
        elif k in ('else', 'elif'):
            if stack: stack[-1][0] = stack[-1][1] if k == 'else' else stack[-1][1] or ours
        elif not ours: stack.append([False, False])
        elif c == 'M2_HOST' and k == 'ifdef': stack.append([False, True])              # [these lines, those after #else]
        elif c == 'M2_HOST' and k == 'ifndef': stack.append([True, False])
        else: stack.append([True, True])
        if any(s[0] for s in stack) or ours: out.append(l.strip())
    return out


@functools.cache
def text(n):
    try: return open(os.path.join(HERE, n + '.py'), encoding='utf-8', errors='replace').read()
    except OSError: return ''


@functools.cache
def reach(s):
    """the test files a suite is made of: what it imports or starts, and what those do"""
    seen, todo = set(), [s]
    while todo:
        n = todo.pop()
        if n in seen or not text(n): continue
        seen.add(n)
        for m in re.findall(r'^[ \t]*(?:import|from)[ \t]+([\w, ]+)', text(n), re.M): todo += [x.split()[0] for x in m.split(',') if x.split()]
        todo += [x[:-3] for x in re.findall(r'\b\w+\.py\b', text(n))]
    return seen


@functools.cache
def tests_that_name(p):
    """the slow suites that load p (a file or folder in cgos/tests), or compare with that folder, themselves or through a helper"""
    return [s for s in SLOW if any((n + '.py' == p if p.endswith('.py') else p in text(n)) for n in reach(s))]


def needs(f, b):
    """the slow suites a change of this file asks for, and why"""
    if hit(f, R['all']): return SLOW, 'counts for all'
    too = [s for s in SLOW if hit(f, [p[1:] for p in R[s] if p[0] == '+'])]
    own = [s for s in SLOW if s not in too and hit(f, R[s])]
    if f.startswith(T) and not f.endswith('.md'): return too + [s for s in SLOW if s in own or s in tests_that_name(f[len(T):].split('/')[0])], 'used by them'
    if own: return too + own, 'their subject'
    if hit(f, R['none']): return too, 'nothing the others look at'
    if re.match(r'cgos/(src/[^/]+\.(c|h|inc)|mpy\w*/.*\.(c|h))$', f):
        was, p = git('show', '%s:%s' % (b, f)), os.path.join(ROOT, f)
        now = open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else ''
        if calculator_only(was) == calculator_only(now): return too, 'the simulator compiles all that changed'
        return SLOW, 'code that only the calculator has'
    return SLOW, 'not in groups.txt'


def pick(b=None, log=None):
    b = b or base()
    files = changed(b) if b else None
    if files is None:
        if log: log('no commit to compare with: every suite')
        return split(suites() + SLOW)
    if files and all(hit(f, R.get('notes', [])) for f in files):
        if log: log("only the subjects' notes changed")
        return split(['v210notestest', 'v210practicaltest'])
    want = set()
    for f in files:
        n, why = needs(f, b)
        want |= set(n)
        if log: log('%-44s %s: %s' % (f, 'every slow suite' if len(n) == len(SLOW) else ' '.join(n) or '-', why))
    known = set(suites())
    return split([s for s in known if s not in SLOW or s in want])


if __name__ == '__main__':
    k, a = (sys.argv[1:2] or [''])[0], sys.argv[2:]
    if k in ('pick', 'why'):
        q, s = pick(a[0] if a else None, print if k == 'why' else None)
        print(' '.join(q + ['--'] + s) if k == 'pick' else '%d quick suites, %d of %d slow ones: %s' % (len(q), len(s), len(split(suites())[1]), ' '.join(s) or 'none'))
    elif k == 'split':
        q, s = split(a)
        print(' '.join(q + ['--'] + s))
    else: sys.exit(__doc__)
