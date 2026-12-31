#!/usr/bin/env python3
"""V210SHOW: Show Me (cgos/src/showme.h), what the simulator can see of it. v210showemu.py plays the lessons on the emulated calculator.

1. lessons  every lesson of cgos/lessons/ gets to the answer it says, in three countries, in French, in Full Screen and in a theme; what is
            compiled in is what the files say; a mistake in a file is said with its line
2. found    by the words of its find: line and by SHOW ME; one row, second; not by other words, with the + off, or without its part
3. player   pause, a step back and on, faster and slower, AC, BACK, HOME; at the end Your Turn
4. turn     the right key goes on, another one does nothing but say which it is, and so does waiting
5. forms    every question type has an example; TOOLS > Show Me in its form, and what was typed there is there again after it
6. mine     somebody's files, variables and history are the same after a lesson, and what was open is open again
    python3 tests/v210showtest.py [-v]
Prints 'passed N of M'."""
import io, json, os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import numpy as np
from PIL import Image
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, '../tools')
import lessoncheck as LC                                                        # noqa: E402
import mklessons as MK                                                          # noqa: E402
VERB = '-v' in sys.argv
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
LESSONS = MK.lessons()
HOME = [l for l in LESSONS if not l['form']]
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:500]))


def run(keys='', **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')


def last(log): return re.split(r'^KEY (?!PAUSE|PLAY)', log, flags=re.M)[-1]
def texts(log): return [LC.decode(t) for t in re.findall(r'^(?:TEXT|MATH) -?\d+ -?\d+ (.*)$', last(log), re.M)]
def bar(log):
    """what the bar said last (its texts are in the first 12 rows)"""
    return [LC.decode(t) for t in re.findall(r'^TEXT -?\d+ -?(?:\d|1[01]) (.*)$', last(log), re.M)]


LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
FIND = lambda w: 'CATALOG ' + ' '.join('DOT' if c == ' ' else LETTER[c] for c in w.upper()) + ' '
rows = lambda w, **env: texts(run(FIND(w), **env)[2])[1:]
ex = ThreadPoolExecutor(8)

# 1 ------------------------------------------------------------------------------------------------------------------------------
new = MK.made()
for f, t in new.items(): check('%s is what the lessons give' % f, open('../src/' + f).read() == t, 'run tools/mklessons.py')
WAYS = [('United Kingdom', {}), ('International', dict(SIM_COUNTRY='int')), ('United States', dict(SIM_COUNTRY='us')), ('French', dict(SIM_LANG='fr')), ('Full Screen', dict(SIM_FULL='1')), ('Amber', dict(SIM_THEME='Amber'))]
jobs = [(n, i, l, env) for i, l in enumerate(LESSONS) for n, env in WAYS if not l['form'] or n in ('United Kingdom', 'French')]
def plain(l, env):
    """in another language: of what the last screen has to show, the numbers and the maths"""
    if 'SIM_LANG' not in env: return l
    return dict(l, see=[w for t in l['see'] for w in re.sub('[A-Za-z]{2,}', ' ', t).replace('=', '= ').replace(',', ' ').split() if re.search(r'\d', w)])


for (n, i, l, env), w in zip(jobs, ex.map(lambda j: LC.wrong(SIM, j[1], plain(j[2], j[3]), **j[3]), jobs)): check('%s, %s: it gets to its answer' % (l['name'], n), not w, w)
js = json.loads(subprocess.run([sys.executable, '../tools/mklessons.py', '--json'], capture_output=True, text=True).stdout or '[]')
check('--json: every lesson, its keys as a player elsewhere reads them', len(js) == len(LESSONS) and js[0]['steps'][0] == ['HOME:Distribution', 'Open Distribution'], js[:1])
d = scratch.path('bad')
os.makedirs(d)
GOOD = 'title: T\nfind: t\nask: A.\nsee: 3\n\n1 2 EXE | One\n| Two\n'
for what, old, new_, said in (('a key that is none', '1 2', '1 FOO', 'bad.txt:6: FOO is no key'), ('an app that is none', '1 2', 'HOME:Nowhere 2', 'no app is called Nowhere'),
                              ('a letter Casio has not', 'One', 'One \u20ac', 'no Casio code'), ('no answer at the end', '| Two\n', '', 'the last step is the answer'),
                              ('nothing to see', 'see: 3\n', '', 'no see:'), ('too long a text', 'One', 'O' * 60, 'letters to say'), ('an unknown line', 'ask: A.', 'question: A.', 'bad.txt:3: neither')):
    open(d + '/bad.txt', 'w', encoding='utf-8').write(GOOD.replace(old, new_, 1))
    try: MK.read(d + '/bad.txt'); got = 'nothing'
    except MK.Wrong as w: got = str(w)
    check('a lesson with %s: said' % what, said in got, got)
open(d + '/bad.txt', 'w').write(GOOD)
check('... and without: read', len(MK.read(d + '/bad.txt')['steps']) == 2)

# 2 ------------------------------------------------------------------------------------------------------------------------------
for l in HOME:
    row = 'Show Me: ' + l['title']
    for w in [w.strip() for w in l['find'].split(',')]:
        t = rows(w)
        check('"%s": its row is second (first when nothing else is found)' % w, row in t[:2] and sum(x.startswith('Show Me') for x in t) == 1, t)
    check('SHOW ME %s: first' % l['title'].split()[0].upper(), rows('show me ' + l['find'].split(',')[0].split()[0])[:1] and rows('show me ' + l['find'].split(',')[0])[0] == row, rows('show me ' + l['find'].split(',')[0]))
check('SHOW ME: the list, one row', [x for x in rows('show me') if x.startswith('Show Me')] == ['Show Me'] and rows('show me')[0] == 'Show Me', rows('show me'))
for w in ('binomial', 'normal', 'show', 'mean', 'line', 'theme', 'photon', 'max', 'x', 'expected value'): check('"%s": no row of it' % w, not any(x.startswith('Show Me') for x in rows(w)), rows(w))
t = rows('simultaneous', SIM_BOARD='2')
check('GCSE: under the first three', t[3:4] == ['Show Me: Simultaneous'] and any(x.startswith('Two Equations') for x in t[:3]), t)
for n, env in (('the + off', dict(SIM_VANILLA='1')), ('its part not there', dict(SIM_NOPART='show'))):
    for w in ('show me', 'binomial probability', 'integral'): check('%s, "%s": no row of it' % (n, w), not any('Show Me' in x for x in rows(w, **env)), rows(w, **env))
t = texts(run(FIND('show me') + 'OK')[2])
check('the list has them', t[0] == 'Show Me' and t[1:4] == [l['title'] for l in HOME[:3]], t)
t = texts(run(FIND('binomial probability') + 'DOWN OK')[2])
check('the page: the question, Show Me, Your Turn, the keys', all(x in t for x in [LESSONS[0]['title'], *LESSONS[0]['ask'], 'Show Me', 'Your Turn', 'Pause', 'Step', 'Speed', 'End']), t)
check('... BACK is the search again', 'Show Me: Binomial Distribution' in texts(run(FIND('binomial probability') + 'DOWN OK BACK')[2]))

for lang in ('fr', 'es', 'pt', 'it', 'nl'):
    r = run(FIND('binomial probability') + 'DOWN OK', SIM_LANG=lang)[1]
    check('the page in %s: other words, as wide as it needs' % lang, r != run(FIND('binomial probability') + 'DOWN OK')[1] and len(r) > 100000)
en = [s for l in HOME for _, s in l['steps']]
for lang in ('fr', 'nl'):
    got = [bar(play_) for play_ in ex.map(lambda i: run('PLAY=3 EXE', SIM_SHOW=str(i), SIM_LANG=lang)[2], range(len(HOME)))]
    check('what is said in %s is in that language' % lang, not any(s in b for b in got for s in en if re.search('[a-z]{3}', s) and ' ' in s), got)

# 3 ------------------------------------------------------------------------------------------------------------------------------
say = [s for _, s in LESSONS[0]['steps']]
play = lambda keys, **env: run(keys, SIM_SHOW='0', **env)
pressed = lambda log: re.findall(r'^KEY show ([A-Z0-9]+)$', log, re.M)
now = lambda keys, **env: play(keys, **env)[1]
slow, fast = (len(pressed(play(k + ' PAUSE=9000')[2])) for k in ('MINUS', 'PLUS PLUS'))
mid = len(pressed(play('PAUSE=9000')[2]))
check('it presses the keys by itself, slowly', 2 <= mid <= 6, mid)
check('- slower, + faster', slow < mid < fast, (slow, mid, fast))
check('EXE: it stops', pressed(play('PAUSE=5000 EXE PAUSE=60000')[2]) == pressed(play('PAUSE=5000 EXE')[2]))
check('... and goes on', len(pressed(play('PAUSE=5000 EXE PAUSE=60000 EXE PAUSE=9000')[2])) > len(pressed(play('PAUSE=5000 EXE')[2])))
a, b, c = (now('PLAY=%d EXE' % n) for n in (4, 5, 6))
check('three keys, three screens', len({a, b, c}) == 3)
at6 = now('PLAY=6 EXE LEFT')
check('LEFT: the screen a key ago; RIGHT: on again', at6 != c and now('PLAY=6 EXE LEFT RIGHT') == c and now('PLAY=6 EXE LEFT LEFT RIGHT') == at6)
check('LEFT to the start and further: the first screen, no crash', now('PLAY=6 EXE' + ' LEFT' * 30) == now('PLAY=6 EXE' + ' LEFT' * 31) and len(now('PLAY=6 EXE' + ' LEFT' * 30)) > 100000)
check('RIGHT past the last one: one key more, and it waits', len(pressed(play('PLAY=6 EXE RIGHT PAUSE=20000')[2])) == 7, pressed(play('PLAY=6 EXE RIGHT PAUSE=20000')[2]))
for k in ('AC', 'BACK', 'HOME'):
    log = play('PLAY=5 ' + k)[2]
    check('%s ends it: its page' % k, 'KEY show-leave' in log and LESSONS[0]['title'] in texts(log) and 'Your Turn' in texts(log), texts(log))
end = play('PLAY')[2]
check('at the end: Your Turn, End', bar(end)[-4:] == ['EXE', 'Your Turn', 'AC', 'End'], bar(end))
check('... after the answer has been said', any(t == say[-1] for t in texts(end)), texts(end))
log = play('PLAY=17 PAUSE=30000 EXE PAUSE=3000')[2]
check('... EXE there: the same lesson, the student\'s keys', log.count('KEY show-leave') == 1 and not pressed(log[log.index('KEY show-leave'):]), log[-200:])

# 4 ------------------------------------------------------------------------------------------------------------------------------
turn = lambda keys: run(keys, SIM_SHOW='0,turn')
KEYS = pressed(end)
check('without a key pressed: no key shown', say[0] in bar(turn('PAUSE=3000')[2]) and KEYS[0] not in bar(turn('PAUSE=3000')[2]), bar(turn('PAUSE=3000')[2]))
check('... after 9 s: which one', KEYS[0] in bar(turn('PAUSE=10000')[2]), bar(turn('PAUSE=10000')[2]))
check('another key: nothing but which one', KEYS[0] in bar(turn('SIN')[2]) and not pressed(turn('SIN COS')[2]), bar(turn('SIN')[2]))
check('... then the right one', pressed(turn('SIN COS ' + KEYS[0])[2]) == KEYS[:1])
check('... and the next is not shown', KEYS[1] not in bar(turn('SIN COS ' + KEYS[0])[2]))
check('OK and EXE are one key', len(pressed(turn(KEYS[0] + ' EXE')[2])) == 2)
for i, l in enumerate(HOME):
    ks = pressed(LC.play(SIM, i)[2])
    r = LC.play(SIM, i, ' '.join(ks) + ' PAUSE=9000', True)
    s = LC.screen(r[2])
    check('%s, Your Turn: every key taken, the answer there' % l['name'], pressed(r[2]) == ks and all(LC.flat(x) in LC.flat(s) for x in l['see']), (len(ks), len(pressed(r[2])), s))
log = turn(' '.join(KEYS) + ' PAUSE=9000 EXE')[2]
check('at the end a key: the page', 'KEY show-leave' in log and LESSONS[0]['title'] in texts(log), texts(log))
check('AC ends it', 'KEY show-leave' in turn(KEYS[0] + ' AC')[2])

# 5 ------------------------------------------------------------------------------------------------------------------------------
enum = re.sub(r'/\*.*?\*/', '', open('../src/x_solve.h').read(), flags=re.S)
types = re.findall(r'XS_[A-Z0-9]+', enum[enum.index('enum { XS_STAT'):enum.index('XS_DISCR')])
FORMS = {l['form']: l for l in LESSONS if l['form']}
check('every question type has an example (Discrete has its own)', len(types) > 160 and set(types) == set(FORMS), set(types) ^ set(FORMS))
FORM = FIND('stationary points') + 'OK XTT SQUARE EXE '
SP = FORMS['XS_STAT']
t = texts(run(FORM + 'TOOLS')[2])
check('TOOLS in a form: Show Me after the form\'s own rows, then Practise', t[-3:] == ['Input Descriptions', 'Show Me', 'Practise'], t)
t = texts(run(FORM + 'TOOLS DOWN OK')[2])
check('... its page: the question, Show Me, Your Turn', t[0] == 'Stationary Points' and all(x in t for x in [*SP['ask'], 'Show Me', 'Your Turn']), t)
check('... BACK is the form as it was', run(FORM + 'TOOLS DOWN OK BACK')[1] == run(FORM + 'TOOLS BACK')[1])
r = run(FORM + 'TOOLS DOWN OK OK PLAY=4 EXE')
check('it types in the form, the row says what it takes', 'Curve: its equation as printed' in bar(r[2]) and pressed(r[2]) == ['XTT', 'POW', '3', 'RIGHT'], (bar(r[2]), pressed(r[2])))
r = run(FORM + 'TOOLS DOWN OK OK PLAY=6 AC')
check('... AC: its page', all(x in texts(r[2]) for x in [*SP['ask'], 'Your Turn']), texts(r[2]))
check('... BACK: the form with what was typed', run(FORM + 'TOOLS DOWN OK OK PLAY=6 AC BACK')[1] == run(FORM + 'TOOLS BACK')[1] and 'Curve y=' in texts(run(FORM + 'TOOLS DOWN OK OK PLAY=6 AC BACK')[2]))
r = run(FORM + 'TOOLS DOWN OK DOWN OK SIN')
check('... Your Turn there: a wrong key does nothing', not pressed(r[2]) and 'Curve: its equation as printed' in bar(r[2]), bar(r[2]))
def cut(i):
    p = np.asarray(Image.open(io.BytesIO(run('PLAY=1 EXE', SIM_SHOW=str(i))[1])).convert('RGB'))
    return p[2:22, 360:]                 # from just before the sign for "it stands still" on
ends = list(ex.map(cut, range(len(HOME), len(LESSONS))))
check('what a row takes: said in full words, and it stops before the sign beside it', all((e == ends[0]).all() for e in ends), [LESSONS[len(HOME) + i]['name'] for i, e in enumerate(ends) if (e != ends[0]).any()])
for n, env in (('its part not there', dict(SIM_NOPART='show')), ('Edexcel\'s own form', dict(SIM_BOARD='1'))):
    t = texts(run((FORM if n[0] == 'i' else FIND('ladder') + 'OK ') + 'TOOLS', **env)[2])
    check('%s: no row of it' % n, 'Input Descriptions' in t and 'Show Me' not in t, t)

# 6 ------------------------------------------------------------------------------------------------------------------------------
def store(name, keys):
    s = scratch.path(name)
    os.makedirs(s)
    run('1 1 2 MUL 3 EXE 5 HOME 5 XTT SQUARE EXE HOME 1 7 PLUS HOME SHIFT AC', SIM_STORE=s)
    r = run(keys, SIM_STORE=s)
    return {os.path.relpath(os.path.join(p, f), s): open(os.path.join(p, f), 'rb').read() for p, _, fs in os.walk(s) for f in fs}, r, s


SEARCH = FIND('binomial probability') + 'DOWN OK '
(a, _, s0), (b, r, s) = store('without', SEARCH + 'BACK BACK BACK HOME SHIFT AC'), store('with', SEARCH + 'OK PLAY=%d PAUSE=60000 AC BACK HOME SHIFT AC' % len(KEYS))
check('a lesson was played', len(pressed(r[2])) == len(KEYS), pressed(r[2]))
check('the files are the same, byte for byte', a and {n for n in set(a) | set(b) if a.get(n) != b.get(n)} <= {'CG100P.CFG'}, {n for n in set(a) | set(b) if a.get(n) != b.get(n)})
check('... the settings too, but for where the search was', sum(x != y for x, y in zip(a.get('CG100P.CFG', b''), b.get('CG100P.CFG', b''))) <= 16)
t = texts(run('HOME 1', SIM_STORE=s)[2])
check('Calculate has its history and what was being typed', any('36' in x for x in t) and t == texts(run('HOME 1', SIM_STORE=s0)[2]), t)
check('after the page: HOME', run(SEARCH + 'OK PLAY=3 AC BACK HOME')[1] == run('HOME')[1])
print('v210showtest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
