#!/usr/bin/env python3
"""V200LANGTEXT: CG100+'s own words in French, Spanish, Portuguese, Italian, Dutch and Vietnamese (lang/*.tsv).
    tests/v200langtexttest.py [-v]          COST_SIM=path: another build      ROUTES=n: every n-th screen route (3)
                                     ONLY=vi: only that language
1. every form of Solve a Question, every row of the search and every name in a subject's lists, for both boards: nothing cut (SIM_FITALL);
   the tour's rows and buttons, Help's parts, the empty search's line and System > CG100+'s names too;
2. routes of crashhunt's through all the apps, half of them in Full Screen: no text over another one or off the screen where
   the English one is not (SIM_FITLOG), and no English sentence left (SIM_LANGMISS) but those in LEFT_OK;
3. every pattern of the tables, its holes filled with numbers: each number is in the translation, and nothing of the pattern;
4. every character of the translations is one that the font has: Casio's accents or a code that the English texts use;
5. the conclusions a student copies, word for word; the word each language uses for a few terms;
6. the words people type find what the English ones do;
7. the exam's sheets stay in English, and a line in the language says so; a language whose file is missing says so.
8. what a few common keys cost in the languages;
9. HOME's Question cell is named in the language; the tour's rows keep an e with a grave (its second byte is a tab's).
10. a word that is another one in Casio's table ("Weight" an atomic mass, "Period" a full stop) in the sciences and Graph; the words in a
   Working's symbols ("c(stock)"); no text put together from a translated half and an English one;
11. the search inside a subject, the line it finds in a page, and Contributors.
Prints 'passed N of M'."""
import collections, io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, os.path.abspath('../tools'))
import langpack as P
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
ALL = 'fr es pt it nl vi'.split()
LANGS = os.environ.get('ONLY', ' '.join(ALL)).split()
each = lambda t: [(l, t[ALL.index(l)]) for l in LANGS if ALL.index(l) < len(t)]     # each language and its item of a list in ALL's order
passed = total = 0


def check(name, bad, info=''):
    """bad: what is wrong (nothing: passed)"""
    global passed, total
    total += 1
    passed += not bad
    if bad or VERB:
        print('%-4s %s %s' % ('FAIL' if bad else 'ok', name, str(bad or info)[:int(os.environ.get('CUT', '1200'))]))


def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({'SIM_APP': 'os', **env})
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=600, env=e, cwd='../sim')
    return p.stdout, p.stderr.decode('latin-1'), p.returncode


def tr(lang, texts):
    f = scratch.path('t_' + lang)
    open(f, 'wb').write(b''.join(t + b'\0' for t in texts))
    return run('EXE', SIM_LANG=lang, SIM_TRFILE=f)[0].split(b'\0')[:-1]


# 1. every form and every row of the search
def forms(a):
    out, log, rc = run('EXE', SIM_LANG=a[0], SIM_BOARD=a[1], SIM_FITALL='1')
    return ['stopped: %d' % rc] * (rc != 0) + sorted({l for l in log.split('\n') if l.startswith('FIT')})


jobs = [(l, b) for l in LANGS for b in '01']
with ThreadPoolExecutor(10) as ex:
    for (l, b), bad in zip(jobs, ex.map(forms, jobs)):
        check('%s, board %s: every form, search row and list name fits' % (l, b), bad)

# 2. screens
FIT_OK = {                          # looked at: they touch what they may (the form's grey hint, a tab, a drawing), and can be read
    'Circle', '(none)', '(x-axis)', 'From=', 'Backlight:', 'Next', 'Start', 'Param', 'cos \\xe6G', 'CROSS X', '(not needed)', '.', 'Equation'}
LEFT_OK = re.compile(r'^Great Sage by ')     # (a theme's name and who drew it)
VI_OK = {'Method:', 'Sum S\\xe5\\xde', 'To=', 'r from', '42', '=', '\\x9c'}      # Vietnamese, looked at: a form's top row, cut off under its title
GRAPH_OWN = re.compile(r'^(PT|\\xe5\\x0aq|Ec|Vgl|Eq)\d:')     # (a graph's own label, over its graph as English's "Eq1:" is)
ENGLISH = set('the and for with from not are that which there than so by more its to each because both they has have or cannot must between '
              'without most least only if when where how at then into out you your one two first second below above no yes'.split())
THEIRS = {'fr': {'or', 'if', 'a', 'plus', 'second', 'est'}, 'es': {'no', 'a', 'me'}, 'pt': {'no', 'a', 'as', 'se', 'for'}, 'it': {'no', 'a', 'me'},
          'nl': {'of', 'is', 'in', 'at', 'over', 'more', 'two', 'one', 'if'}, 'vi': {'the', 'to', 'so', 'no', 'a', 'more', 'than', 'for', 'at'}}
routes = [l.rstrip('\n').split(' | ') for l in open('crashhunt_routes.txt') if ' | ' in l]
routes = [r for r in routes if 'SIM_APP=' in r[0] and 'SIM_VANILLA=1' not in r[0]][::int(os.environ.get('ROUTES', '3'))]


def walk(a):
    i, lang = a
    st, keys = routes[i]
    env = dict(kv.split('=', 1) for kv in re.findall(r'SIM_\w+=\S*', st))
    fit, miss = scratch.path('f%s%d' % a[::-1]), scratch.path('m%s%d' % a[::-1])
    env.update(SIM_FITLOG=fit, SIM_LANGMISS=miss)
    if i & 1: env['SIM_FULL'] = '1'
    if lang != 'en': env['SIM_LANG'] = lang
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(env)
    rc = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=600, env=e, cwd='../sim').returncode
    read = lambda f: open(f, encoding='latin-1').read().split('\n') if os.path.exists(f) else []
    f, m = [x.split('|') for x in read(fit) if x.count('|') >= 2], [x.split('\t', 1)[1] for x in read(miss) if '\t' in x]
    return rc, f, m


jobs = [(i, l) for i in range(len(routes)) for l in ['en'] + LANGS]
with ThreadPoolExecutor(int(os.environ.get('CG_JOBS', '14'))) as ex: walks = dict(zip(jobs, ex.map(walk, jobs)))
for l in LANGS:
    fit, left = set(), collections.Counter()
    for i in range(len(routes)):
        rc, f, m = walks[i, l]
        eng = {(x[0].split()[0], x[1]) for x in walks[i, 'en'][1]}
        for x in f:
            kind, _, y = x[0].split()[:3]
            if (kind, x[1]) not in eng and x[1] not in (FIT_OK | VI_OK if l == 'vi' else FIT_OK) and int(y) < 196 and not GRAPH_OWN.match(x[1]): fit.add('%s (%s) %s' % (x[2], kind, routes[i][1][-60:]))
        for t in m:
            w = re.findall(r"[A-Za-z']+", re.sub(r'\\xe[567](\\x..|.)', 'a', t))
            if len(w) > 1 and any((x.islower() or x.istitle()) and x.lower() in ENGLISH - THEIRS[l] for x in w) and not LEFT_OK.search(t): left[t] += 1
        if rc: fit.add('stopped (%d): %s' % (rc, routes[i][1][-80:]))
    check('%s, %d routes: no text over another or off the screen' % (l, len(routes)), sorted(fit))
    check('%s: no English sentence left on them' % l, sorted(left))

# 3. and 4. the tables
rows = {l: [r.rstrip('\n').split('\t') for r in open('../lang/%s.tsv' % l, encoding='utf-8') if '\t' in r] for l in LANGS}
code = lambda b: set(re.findall(rb'[\xe5-\xe9\x7f].', b, re.S))
known = {bytes((p, i)) for p in (0xE5, 0xE6) for i in range(1, 0x20)} | {b'\xe5\x90', b'\xe5\x91', b'\xe5\x25', b'\xe6\x25'}   # what the OS's own words use: accents, ¡ ¿ Œ œ
known |= {b'\xe9' + bytes((i,)) for i in range(0x80, 0x100)}       # Vietnamese's letters (osfont.c)
for l in LANGS: known |= {c for en, *_ in rows[l] for c in code(P.casio(en))}


def patterns(l):
    pats = [(P.casio(en), P.casio(t)) for en, t, *_ in rows[l]]
    pats = [p for p in pats if P.HOLE.search(p[0]) and not re.search(rb'%[1-8]|%[ds]%[ds]', p[0])]
    hole = re.compile(rb'%[1-8dsr]')
    src, want = [], []
    for en, t in pats:
        n, k = [], [0]
        def fill(m): n.append(str(701 + 10 * len(n)).encode()); return n[-1]
        src.append(P.HOLE.sub(fill, en))
        def place(m):
            c = m.group()[1:2]
            if c.isdigit(): return n[int(c) - 1]
            k[0] += 1
            return n[k[0] - 1]
        want.append(hole.sub(place, t))
    got = tr(l, src)
    num = lambda b: sorted(re.findall(rb'7\d1', b))
    return len(src), ['%s: %s' % (P.readable(s), P.readable(g)) for s, w, g in zip(src, want, got) if num(w) != num(g) or re.search(rb'%([dsr](?![a-z])|[1-8](?!\d))', g)]


with ThreadPoolExecutor(5) as ex:
    for l, (n, bad) in zip(LANGS, ex.map(patterns, LANGS)): check('%s: the numbers in %d patterns' % (l, n), bad)
for l in LANGS:
    check('%s: every character is in the font' % l, sorted({P.readable(c) + ' in ' + t for _, t, *_ in rows[l] for c in code(P.casio(t)) - known}))

# 5. sentences
SAY = {
    'There is sufficient evidence at the 5% level to suggest that the median ___ is less than 5': (
        'Preuves suffisantes au seuil de 5% pour affirmer que la médiane ___ est inférieure à 5',
        'Evidencia suficiente al nivel del 5% para afirmar que la mediana ___ es menor que 5',
        'Evidência suficiente ao nível de 5% para afirmar que a mediana ___ é menor do que 5',
        'Prove sufficienti al livello del 5% per affermare che la mediana ___ è minore di 5',
        'Voldoende bewijs op niveau 5% voor: de mediaan ___ is kleiner dan 5',
        'Có đủ bằng chứng ở mức ý nghĩa 5% để cho rằng trung vị ___ nhỏ hơn 5'),
    'There is insufficient evidence at the 1% level to suggest that there is positive correlation between ___ and ___': (
        "Preuves insuffisantes au seuil de 1% pour affirmer qu'il y a une corrélation positive entre ___ et ___",
        'Evidencia insuficiente al nivel del 1% para afirmar que hay correlación positiva entre ___ y ___',
        'Evidência insuficiente ao nível de 1% para afirmar que há correlação positiva entre ___ e ___',
        "Prove insufficienti al livello del 1% per affermare che c'è correlazione positiva tra ___ e ___",
        'Onvoldoende bewijs op niveau 1% voor: er is een positieve correlatie tussen ___ en ___',
        'Không đủ bằng chứng ở mức ý nghĩa 1% để cho rằng có tương quan dương giữa ___ và ___'),
    'Distance from A to the closest point:': ('Distance de A au point le plus proche :', 'Distancia de A al punto más cercano:',
        'Distância de A ao ponto mais próximo:', 'Distanza da A al punto più vicino:', 'Afstand van A tot het dichtstbijzijnde punt:',
        'Khoảng cách từ A đến điểm gần nhất:'),
    'Critical region: X≤0 or X≥10': ('Région critique : X≤0 ou X≥10', 'Región crítica: X≤0 o X≥10', 'Região crítica: X≤0 ou X≥10',
        'Regione critica: X≤0 o X≥10', 'Kritiek gebied: X≤0 of X≥10',
        'Miền bác bỏ: X≤0 hoặc X≥10'),
    'To find b and c:': ('Pour trouver b et c :', 'Para hallar b y c:', 'Para achar b e c:', 'Per trovare b e c:', 'Om b en c te vinden:',
        'Để tìm b và c:'),
    '7 is not odd, so the statement is false': ("7 n'est pas impair, donc l'énoncé est faux", '7 no es impar, así que la afirmación es falsa',
        '7 não é ímpar, logo a afirmação é falsa', "7 non è dispari, quindi l'enunciato è falso", '7 is niet oneven, dus de bewering is onjuist',
        '7 không lẻ nên mệnh đề sai'),
    'Perimeter=11.2 (one sector)': ('Périmètre=11.2 (un secteur)', 'Perímetro=11.2 (un sector)', 'Perímetro=11.2 (um setor)',
        'Perimetro=11.2 (un settore)', 'Omtrek=11.2 (één sector)',
        'Chu vi=11.2 (một hình quạt)'),
    'Show Working': ('Voir les étapes', 'Ver los pasos', 'Ver os passos', 'Mostra passaggi', 'Toon uitwerking',
        'Xem lời giải'),
    'Solve a Question': ('Résoudre un exercice', 'Resolver un ejercicio', 'Resolver um exercício', 'Risolvi un esercizio', 'Opgave oplossen',
        'Giải bài tập'),
    'Distance': ('Distance', 'Distancia', 'Distância', 'Distanza', 'Afstand',
        'Khoảng cách'),
}
for l in LANGS:
    i = ALL.index(l)
    got = [P.readable(x) for x in tr(l, [P.casio(x) for x in SAY])]
    for en, g in zip(SAY, got): check('%s: %s' % (l, en), g != SAY[en][i] and g)

# 6. search
KEY = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
FIND = [('fr', 'DERIVEE', 'DERIVATIVE'), ('fr', 'PENTE', 'GRADIENT'), ('fr', 'ECART TYPE', 'STANDARD DEVIATION'), ('fr', 'TANGENTE', 'TANGENT'),
        ('es', 'DERIVADA', 'DERIVATIVE'), ('es', 'PENDIENTE', 'GRADIENT'), ('es', 'MUESTRA', 'SAMPLE'), ('es', 'VARIANZA', 'VARIANCE'),
        ('pt', 'DERIVADA', 'DERIVATIVE'), ('pt', 'DECLIVE', 'GRADIENT'), ('pt', 'AMOSTRA', 'SAMPLE'), ('pt', 'VARIANCIA', 'VARIANCE'),
        ('it', 'DERIVATA', 'DERIVATIVE'), ('it', 'PENDENZA', 'GRADIENT'), ('it', 'CAMPIONE', 'SAMPLE'), ('it', 'VARIANZA', 'VARIANCE'),
        ('nl', 'AFGELEIDE', 'DERIVATIVE'), ('nl', 'RAAKLIJN', 'TANGENT'), ('nl', 'STEEKPROEF', 'SAMPLE'), ('nl', 'VARIANTIE', 'VARIANCE'),
        ('vi', 'DAO HAM', 'DERIVATIVE'), ('vi', 'HE SO GOC', 'GRADIENT'), ('vi', 'MAU', 'SAMPLE'), ('vi', 'PHUONG SAI', 'VARIANCE')]
FIND = [x for x in FIND if x[0] in LANGS]


def found(a):
    log = run('HOME CATALOG ' + ' '.join(KEY[c] for c in a[1]), SIM_LANG=a[0], SIM_SEARCHLOG='1')[1]
    s = [x for x in log.split('\n') if x.startswith('SEARCH ')]
    return [int(x) for x in s[-1].rsplit(':', 1)[1].split()] if s else []


with ThreadPoolExecutor(10) as ex:
    a, b = list(ex.map(found, [(l, w) for l, w, _ in FIND])), list(ex.map(found, [(l, e) for l, _, e in FIND]))
for (l, w, e), x, y in zip(FIND, a, b): check('search, %s: %s as %s' % (l, w, e), not set(x[:6]) & set(y) and (x[:8], y[:8], 'nothing in common'))

# 7. the exam's sheets; no file
NOTE = {'fr': "En anglais, comme à l'examen britannique", 'es': 'En inglés, como en el examen británico', 'pt': 'Em inglês, como no exame britânico',
        'it': "In inglese, come all'esame britannico", 'nl': 'In het Engels, zoals op het Britse examen', 'vi': 'Trang bằng tiếng Anh, như đề thi Anh'}
TEXT = lambda log: re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log[log.rfind('KEY '):], re.M)
for l in LANGS:
    log = run('HOME OK CATALOG FRAC EXE', SIM_LANG=l, SIM_TEXTLOG='1')[1]
    want = ''.join(chr(c) if 0x20 <= c < 0x7f else '\\x%02x' % c for c in P.casio(NOTE[l]))
    check('%s: the booklet is the exam\'s, and a line says it is in English' % l, not (want in log and 'Binomial expansion' in log) and TEXT(log))
none = tempfile.mkdtemp()
log = run('TAN DOWN DOWN OK OK DOWN DOWN OK', SIM_LANGDIR=none, SIM_TEXTLOG='1')[1]
check('a language without its file: says which one is missing', 'CGLANG' not in log and TEXT(log))

# 8. speed: a language may not cost much more than English (Help took ten seconds, a letter in the search eight times English's:
#    each text unpacked a hundred blocks of the file). This PC's instructions, as in costtest.py
for what, keys, at, most in (('Help', '1 SHIFT TOOLS OK', 'OK', 20e6), ('a letter in the search', 'CATALOG XTT SQUARE', 'SQUARE', 15e6),
                             ('Solve a Question', '1 TOOLS 8', '8', 15e6), ('a key in its form', '1 TOOLS 8 OK XTT', 'XTT', 8e6)):
    c = {l: [int(x) for x in re.findall(r'^COST %s (\d+)' % at, run(keys, SIM_COST='1', SIM_HELP='1', **({'SIM_LANG': l} if l != 'en' else {}))[1], re.M)][-1:] for l in ['en'] + LANGS}
    check('%s: not slow in any language' % what, {l: v for l, v in c.items() if not v or v[0] > most}, c)

# 9. HOME's cell, the tour
for l, name in each(('Exercice', 'Ejercicio', 'Exerc\\xe6\\x0ecio', 'Esercizio', 'Opgave')):
    got = TEXT(run('HOME LEFT', SIM_LANG=l, SIM_HOMEQ='1', SIM_TEXTLOG='1')[1])
    check("%s: HOME's Question cell" % l, name not in got and got)
got = TEXT(run('OK OK OK', SIM_LANG='fr', SIM_ONBOARD='1', SIM_TEXTLOG='1')[1])
check('fr: the tour keeps its accents', not any(t.endswith('th\\xe6\\x09mes, animations') for t in got) and got)

# 10. Casio's word in another sense; symbols; halves
show = lambda t: ''.join(chr(c) if 0x20 <= c < 0x7f else '\\x%02x' % c for c in P.casio(t))
def words(what, keys, want, **env):
    for l, w in each(want):
        got = TEXT(run(keys, SIM_LANG=l, SIM_TEXTLOG='1', SIM_SLOW='1', **env)[1])
        for t in w: check('%s, %s: %s' % (what, l, t), show(t) not in got and got)


words('Physics, waves', 'DOWN DOWN OK TOOLS OK', (('Fréquence', 'Période'), ('Frecuencia', 'Período'), ('Frequência', 'Período'), ('Frequenza', 'Periodo'), ('Frequentie', 'Periode'), ('Tần số', 'Chu kì')), SIM_APP='physics')
words("Graph, a function's range", 'XTT SQUARE EXE NEXTTAB OK TOOLS 2 UP UP', (('Image de f',), ('Recorrido de f',), ('Contradomínio de f',), ('Insieme immagine di f',), ('Bereik van f',), ('Tập giá trị của f',)), SIM_APP='gt')
for l, w in each(('mère', 'madre', 'mãe', 'madre', 'stam', 'gốc')):
    log = run('OK OK DOWN 4 EXE 1 EXE 2 EXE NEXTTAB DOWN DOWN', SIM_APP='biology', SIM_LANG=l, SIM_TEXTLOG='1', SIM_SLOW='1')[1]
    log = log[log.rfind('KEY '):]
    check("%s: a Working's symbols" % l, not (show('V(%s)' % w) in log and 'stock)' not in log and 'wanted)' not in log) and log[-600:])
same = [x.rstrip('\n') for x in open('../lang/same.txt', encoding='utf-8')]
same = [x for x in same if ('%' not in x or '% ' in x and x.count('%') == 1) and '⑥' not in x and '\\' not in x and '|' not in x
        and not re.fullmatch('[a-z ]{60,}', x)]     # (that one: words a search knows)
ENG = set('the of from by with and number numbers whole more up to at out before after each least Mean From Flow Exponent Mantissa'.split())
for l in LANGS:
    bad = []
    for en, x in zip(same, tr(l, [P.casio(x) for x in same])):
        t = P.readable(x)
        if t != en and set(re.findall('[A-Za-z]+', t)) & ENG & set(re.findall('[A-Za-z]+', en)) - {'nl': {'of'}, 'vi': {'to'}}.get(l, set()): bad.append((en, t))
    check('%s: nothing half in English' % l, bad)

# 11. the search inside a subject, a line found in its pages, Contributors
kt = lambda w: ' '.join(KEY[c] for c in w)
words("a subject's own search, nothing found", 'CATALOG ' + kt('ZZZ'), (('Chercher partout',), ('Buscar en todo',), ('Pesquisar em tudo',), ('Cerca ovunque',), ('Overal zoeken',), ('Tìm mọi nơi',)), SIM_APP='biology')
words("a line of a subject's page", 'CATALOG ' + kt('POLYMORPHISM'), (('Programmation, objets',), ('Polimorfismo',), ('Polimorfismo',), ('Polimorfismo',), ('Polymorfie',), ('Đa hình',)), SIM_APP='computing')
for l in LANGS:
    got = TEXT(run('CATALOG ' + kt('CACHE'), SIM_APP='computing', SIM_LANG=l, SIM_TEXTLOG='1')[1])
    check('%s: the line found is not in English' % l, any('recent data' in t or 'more ' in t for t in got) and got)
    png = [Image.open(io.BytesIO(run('TAN DOWN OK TOOLS DOWN DOWN EXE', SIM_LANG=l)[0])).convert('L').crop((380, 48, 384, 216)).getextrema()]
    check('%s: Contributors ends inside the screen' % l, png[0][0] < 200 and png)
print('passed %d of %d' % (passed, total))
