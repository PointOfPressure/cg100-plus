#!/usr/bin/env python3
"""V200NOTEFIND: words looked for in My files (REPORT-v200notefind.md).

  * the list says that a letter searches; titles first, then the files with the words in them, each with the line they
    stand in; capitals, accents and - _ don't matter; several words in any order; PDFs and pictures by their title only;
  * a file opened from there is at the word, marked; TOOLS > Find, next and previous, "2 of 7", "Not found"; in notes,
    formula sheets and tables; Send to List stays the first row of a table's Tools;
  * AC stops a long search; a file that is locked, damaged, empty or gone meanwhile does no harm; 250 files are listed,
    also with the two entries the OS adds to a folder;
  * HOME's search: "Search my files for ..." is its last row, only with a file that has text, and what it found before
    is above it, the same rows in the same order; + off: none;
  * the list and the viewer agree in 6000 broken files (sim --cudb-fuzz).
    python3 tests/v200notefindtest.py"""
import os, re, shutil, subprocess, sys, tempfile
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
LETTER[' '] = 'DOT'
MY = 'SQRT DOWN DOWN OK'                                # HOME > Database > My files
HINT = 'Type a word to search'
passed = failed = 0


def check(name, ok, what=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(what)[:500]))


def word(w): return ' '.join(LETTER[c] for c in w)


def run(keys, d, **env):
    """keys with the store d: (exit code, the frame, [the text drawn after each key])"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_STORE=d, SIM_TEXTLOG='1', **{k: str(v) for k, v in env.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    screens = [[]]
    for l in p.stderr.decode('latin-1').splitlines():
        if l.startswith('KEY '): screens.append([])
        elif l.startswith('TEXT ') and len(l.split(' ', 3)) == 4:
            x, y, t = l.split(' ', 3)[1:]
            screens[-1].append((int(x), int(y), t))
    return p.returncode, p.stdout, screens


def rows(screen):
    """the text of a screen, one string a row"""
    r = {}
    for x, y, t in screen: r.setdefault(y, []).append((x, t))
    out = []
    for y in sorted(r):
        row = sorted(r[y])
        out.append(''.join(t for i, (x, t) in enumerate(row) if not i or t != row[i - 1][1] or x - row[i - 1][0] > 1))   # (bold is drawn twice)
    return out


def titles(d, w, more='', **env):
    """My files searched for w: its rows"""
    c, _, s = run(MY + ' ' + word(w) + ' OK ' + more, d, **env)
    return rows(s[-1])[1:] if c == 0 else ['exit %d' % c]


def px(ppm):
    """the frame's rows of pixels"""
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', ppm)
    w, h, b = int(m[1]), int(m[2]), ppm[m.end():]
    return [[tuple(b[3 * (y * w + x):3 * (y * w + x) + 3]) for x in range(w)] for y in range(h)]


def store(files):
    d = tempfile.mkdtemp(prefix='notefind')
    os.makedirs(d + '/My files')
    for n, t in files.items(): open(d + '/My files/' + n, 'wb').write(t if isinstance(t, bytes) else t.encode())
    return d


FILES = {
    'Chain rule.md': '# Chain rule\nIf $y=f(u)$ and $u=g(x)$ then **dy/dx** = dy/du x du/dx.\n',
    'Differentiation.md': '# Differentiation\n## Rules\n- The **chain rule** is for a function of a function\n- The product rule\n\n'
        '## Worked example\nThe chain rule gives $$2x*cos(x^2)$$\nA zeppelin.\n' + 'More about it.\n' * 30 + 'The last chain rule.\n',
    'Mechanics.txt': 'Newton\u2019s second law: F = ma\nCaf\u00e9 visit.\nUse the rule that friction is at most mu R in a long chain of steps.\n',
    'Vocabulary.csv': 'Word,Meaning,Topic\nderivative,the gradient function,Calculus\nchain,"links, one after the other; a chain rule",Calculus\n'
        'sample,part of a population,Statistics\n',
    'Semi.csv': '1;2,5\r\n3;4,25\r\n',
    'Unit circle.png': b'\x89PNG broken', 'Chain drive.pdf': b'%PDF-1.4 zeppelin',
}
d = store(FILES)

# the list
c, _, s = run(MY, d)
check('list: says that a letter searches', c == 0 and HINT in [t for _, _, t in s[-1]], rows(s[-1]))
e = store({})
c, _, s = run(MY, e)
check('list: not when there are no files', c == 0 and HINT not in [t for _, _, t in s[-1]], rows(s[-1]))
shutil.rmtree(e)

# titles first, then the words inside, with their line
r = titles(d, 'CHAIN RULE')
check('found: the title first, no second line', r[:1] == ['Chain rule'], r)
check('found: then the files with the words in them, each with its line',
      r[1] == 'Differentiation' and 'The chain rule is for a function' in r[2] and r[3] == 'Mechanics' and 'the rule that friction' in r[4], r)
r = titles(d, 'CHAIN')
check('found: a PDF by its title, among the titles', r[:2] == ['Chain drive', 'Chain rule'], r)
r = titles(d, 'RULE CHAIN')
check('several words: any order', 'Chain rule' in r and 'Differentiation' in r and 'Mechanics' in r, r)
check('several words: all of them', titles(d, 'CHAIN CAFE')[0] == 'Mechanics' and 'Chain rule' not in titles(d, 'CHAIN CAFE'), titles(d, 'CHAIN CAFE'))
check('accents and capitals do not matter', titles(d, 'CAFE')[:1] == ['Mechanics'], titles(d, 'CAFE'))
check('an apostrophe does not matter', titles(d, 'NEWTONS')[:1] == ['Mechanics'], titles(d, 'NEWTONS'))
r = titles(d, 'ZEPPELIN')
check('PDFs: only by their title', r[:1] == ['Differentiation'] and 'Chain drive' not in r, r)
r = titles(d, 'HARMONIC')
check('nothing found: said, and that PDFs and pictures go by their title', 'No file has this.' in r and any('PDFs and pictures' in t for t in r), r)
c, out, s = run(MY + ' ' + word('CHAIN') + ' OK DOWN DOWN', d)
check('found: the words of the line in blue', sum(p[2] > 200 and p[0] < 40 and p[1] < 40 for l in px(out)[60:] for p in l) > 60, 'none')

# opened at the word, marked; next and previous
OPEN = MY + ' ' + word('CHAIN RULE') + ' OK DOWN OK'
c, out, s = run(OPEN, d)
r = rows(s[-1])
check('opened: at the place, with which of how many', c == 0 and any(re.search(r'CHAIN RULE  1 of 3', t) for t in r), r)
def dark(out):
    """the black boxes on the page (a marked word): is there one"""
    p = px(out)
    return any(all(max(c) < 40 for c in l[x:x + 24]) for l in p[30:-6] for x in range(2, len(l) - 40, 4))
check('opened: the word is marked', dark(out), 'no mark')
c, out, s = run(OPEN + ' OK OK', d)
check('OK OK: the last one, far down the note', any('3 of 3' in t for t in rows(s[-1])) and dark(out) and any('last ' in t for t in rows(s[-1])), rows(s[-1]))
check('OK once more: the first', any('1 of 3' in t for t in rows(run(OPEN + ' OK OK OK', d)[2][-1])))
check('previous from the first: the last', any('3 of 3' in t for t in rows(run(OPEN + ' TOOLS 3', d)[2][-1])), rows(run(OPEN + ' TOOLS 3', d)[2][-1]))
check('TOOLS: Find, Find Next, Find Previous', [t for t in rows(run(OPEN + ' TOOLS', d)[2][-1]) if 'Find' in t] == ['Find', 'Find Next', 'Find Previous'], rows(run(OPEN + ' TOOLS', d)[2][-1]))
NOTE = MY + ' DOWN DOWN OK'                             # (Chain drive, Chain rule, Differentiation)
r = rows(run(NOTE + ' TOOLS OK ' + word('PRODUCT') + ' OK', d)[2][-1])
check('Find in a note opened from the list', any('PRODUCT  1 of 1' in t for t in r), r)
r = rows(run(NOTE + ' TOOLS OK ' + word('BANANA') + ' OK', d)[2][-1])
check('Find: Not found, and the word', any('Not found' in t for t in r) and 'BANANA' in r, r)      # (over the note: a row of it may be level with the message)
r = rows(run(NOTE, d)[2][-1])
check('a note opened from the list: nothing marked, no count', not any(' of ' in t and 'OK' in t for t in r), r)

# tables
TAB = MY + ' ' + word('LINKS') + ' OK OK'
c, out, s = run(TAB, d)
check('table: opened at the cell', c == 0 and any('LINKS  1 of 1' in t for t in rows(s[-1])), rows(s[-1]))
r = [t for t in rows(run(TAB + ' TOOLS', d)[2][-1])]
check('table: Send to List is the first of Tools, as before', [t for t in r if t in ('Send to List', 'Find')] == ['Send to List', 'Find'], r)
r = rows(run(MY + ' ' + word('VOCAB') + ' OK OK TOOLS 2 ' + word('CALCULUS') + ' OK OK', d)[2][-1])
check('table: Find, next', any('CALCULUS  2 of 2' in t for t in r), r)

# odd files
for n, b in {'Zero.txt': bytes(5000) + b' chain rule', 'Empty.md': b'', 'Wide.txt': 'chain rule'.encode('utf-16'), 'Binary.txt': bytes(range(256)) * 60,
             'Long line.txt': b'x' * 40000 + b' chain ' + b'y ' * 8000 + b' rule', 'Locked.md': b'chain rule', 'Quotes.csv': b'"chain\n""rule,\n' * 900}.items():
    open(d + '/My files/' + n, 'wb').write(b)
os.chmod(d + '/My files/Locked.md', 0)
c, _, s = run(MY + ' ' + word('CHAIN RULE') + ' OK' + ' DOWN' * 12, d)
seen = {t for z in s for t in rows(z)}
check('odd files: none stops the search', c == 0 and {'Differentiation', 'Zero', 'Long line', 'Mechanics'} <= seen, sorted(seen))
for i in range(4, 9):
    c, _, s = run(MY + ' ' + word('CHAIN RULE') + ' OK' + ' DOWN' * i + ' OK OK DOWN BACK', d)
    check('odd files: found file %d opens' % i, c == 0, c)
os.chmod(d + '/My files/Locked.md', 0o600)

# many files; stopped with AC
e = store({'File %03d.txt' % i: 'word %d\n' % i * 300 + ('zeppelin\n' if i == 250 else '') for i in range(1, 251)})
os.makedirs(e + '/My files/.a'); os.makedirs(e + '/My files/.b')           # (as the OS's "." and "..")
r = titles(e, 'ZEPPELIN')
check('250 files: the last one is found', r[:2] == ['File 250', 'zeppelin'], r)
for look in (1, 20, 240):
    c, _, s = run(MY + ' ' + word('ZEPPELIN') + ' OK BACK', e, SIM_STOPAT='%d:1' % look)
    check('AC at look %d: Break, then the list as it was' % look, c == 0 and 'Break' in rows(s[-2]) and 'No file has this.' not in rows(s[-2]) and HINT in rows(s[-1]) and 'File 001' in rows(s[-1]),
          (rows(s[-2]), rows(s[-1])))
shutil.rmtree(e)

# HOME's search
last = lambda w, d, **k: rows(run('CATALOG ' + word(w), d, **k)[2][-1])
c, _, s = run('CATALOG ' + word('CHAIN RULE') + ' UP', d)
r = rows(s[-1])
check('HOME: the last row searches My files', any('Search my files for' in t and 'CHAIN RULE' in t for t in r) and 'Search my files' in r[-1], r)
c, _, s = run('CATALOG ' + word('CHAIN RULE') + ' UP OK', d)
check('HOME: it goes to what is found', 'Chain rule' in rows(s[-1]) and 'Differentiation' in rows(s[-1]), rows(s[-1]))
c, _, s = run('CATALOG ' + word('CHAIN RULE') + ' UP OK DOWN OK', d)
check('HOME: ... and from there into the file, at the word', any('CHAIN RULE  1 of 3' in t for t in rows(s[-1])), rows(s[-1]))
e = store({'Unit circle.png': b'x', 'Book.pdf': b'x'})
for w in ('CHAIN RULE', 'INTEGRATE', 'NORMAL', 'QQ'):
    with_, without = last(w, d), last(w, e)
    old = lambda r: [t for t in r if 'my files' not in t.lower() and t != 'No Match']
    n = min(len(old(with_)), len(old(without)))
    check('HOME: %s: what it found before, first and in the same order' % w, n and old(with_)[:n] == old(without)[:n]
          and (len(with_) > 5 or 'Search my files' in with_[-1]), (with_, without))
    r = rows(run('CATALOG ' + word(w) + ' UP', e)[2][-1])
    check('HOME: %s: no such row without a file that has text' % w, not any('Search my files' in t for t in r), r)
shutil.rmtree(e)
r = rows(run('CATALOG ' + word('CHAIN RULE') + ' UP', d, SIM_VANILLA='1')[2][-1])
check('+ off: no such row', not any('my files' in t.lower() for t in r), r)

# the list and the viewer agree, whatever is in the file
e = tempfile.mkdtemp(prefix='notefind')
for seed in (7, 8):
    p = subprocess.run([SIM, '--cudb-fuzz', str(seed), '3000'], env=dict(os.environ, SIM_STORE=e), capture_output=True, timeout=600)
    m = re.search(r'cudb-find: marked (\d+) notes, (\d+) tables; failures (\d+)', p.stdout.decode('latin-1'))
    check('3000 broken files, seed %d: list and viewer agree' % seed, p.returncode == 0 and m and int(m[1]) > 300 and int(m[2]) > 150 and m[3] == '0', p.stdout[-300:])
shutil.rmtree(e)
shutil.rmtree(d)
print('v200notefindtest: passed %d of %d' % (passed, passed + failed))
sys.exit(failed != 0)
