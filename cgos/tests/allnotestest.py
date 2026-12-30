#!/usr/bin/env python3
"""EACT5: every page there is to read as an eActivity page (tools/allnotes.py), and eActivity's folders: nothing of the sources is lost, every
formula is read and fits the page at the three text sizes, no folder is too full for the list; into a folder and out, a new page, a copy,
another title and Delete in one. Run it after sim/build.sh, with CG100_OS set."""
import scratch
import glob, os, re, shutil, subprocess, sys, tempfile, unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
for v in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER'):
    os.environ.pop(v, None)
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import allnotes, cpp_pages, g4e, mkvn, notes
ok = bad = 0


def check(name, good, what=''):
    global ok, bad
    ok, bad = ok + bool(good), bad + (not good)
    if not good:
        print('FAIL %s: %s' % (name, str(what)[:1500]))


def run(st, keys, **env):
    return subprocess.run([SIM] + keys.split(), env=dict(os.environ, SIM_STORE=st, SIM_APP='eact', SIM_FULL='1', **env), capture_output=True, timeout=110)


def letters(s):
    """the letters and digits of a text, without LaTeX's names"""
    s = re.sub(r'\\(?!sin|cos|tan|cot|ln|log)[a-z]+', '', s.replace('ε', 'eps'))
    return Counter(re.findall(r'[^\W_]', unicodedata.normalize('NFKC', s)))


def t_nothing_lost():
    src = {f: dict(mkvn.read(f)) for f in ('maths.txt', 'science.txt')}
    n = 0
    for folder, titles, pages in allnotes.vietnam():
        subs = src['maths.txt' if folder[0] == 'VNMATH' else 'science.txt'][titles[1]]
        want = [p for s, pp in subs if s in (None, titles[0]) for p in pp]
        check('/'.join(folder), len(want) == len(pages), (len(want), len(pages)))
        for (name, title, lines), (w, sentences) in zip(pages, want):
            a, b = letters('\n'.join(sentences)), letters('\n'.join(lines))
            check('%s: every letter of it' % title, title == w and a == b, (a - b, b - a))
            n += 1
    check('all the Vietnamese pages', n == sum(len(pp) for f in src.values() for subs in f.values() for _, pp in subs), n)
    chapters = cpp_pages.parse()
    for folder, _, pages in allnotes.cpp():
        lang = 'en' if folder[0] == 'CPPEN' else 'vi'
        for (name, title, lines), p in zip(pages, chapters[int(folder[1][:2]) - 1]['pages']):
            text = '\n'.join(l for l in lines if not l.startswith('## ')).replace('```code', '')
            a, b = letters('\n'.join(p['@' + lang] + p['@code'] + p['@in'] + p['@out'])), letters(text)
            check('%s: every letter of it' % title, a == b, (a - b, b - a))
    # the ones from C: every word is on a page of that subject
    all_ = allnotes.everything()
    text = {}
    for folder, _, pages in all_:
        text[folder[0]] = text.get(folder[0], '') + '\n'.join('\n'.join(l) for _, _, l in pages)
    where = {b'Physics': 'PHYSICS', b'Chemistry': 'CHEM', b'Biology': 'BIOLOGY', b'GCSE Maths': 'GCSE'}
    for r in allnotes.reading():
        t = b' '.join(r[2:] if r[0] == b'C' else r[4:])
        words = set(re.findall(rb'[A-Za-z]{4,}', re.sub(rb'[\x01-\x07]|[\xe5\xe6].', b' ', t)))
        lost = [w for w in words if w.decode() not in text['COMPSCI' if r[0] == b'C' else where[r[1]]]]
        check(repr(r[-2][:30]), not lost, lost)
    import mksheets
    words = set(re.findall(rb'[A-Za-z]{4,}|\d\.\d{3,}', re.sub(rb'\0.|\t|[\x01-\x07]|[\xe5\xe6].', b' ', b'\0' + mksheets.raw(), flags=re.S)))
    lost = [w for w in words if w.decode() not in text['FORMULAE']]
    check('the formula sheets', not lost, lost)
    check('letters the calculator has', not notes.strange(''.join(text.values())), notes.strange(''.join(text.values())))


def t_shown():
    out = tempfile.mkdtemp(prefix='allnotes')
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'tools', 'allnotes.py'), out], capture_output=True, text=True)
    check('it runs', r.returncode == 0, r.stderr[-800:])
    files = sorted(glob.glob(out + '/**/*.G4E', recursive=True))
    check('1,790 pages or more', len(files) >= 1790, len(files))
    for d, dirs, names in os.walk(out):
        if d != out:
            check('%s fits the list' % d, len(dirs) + len(names) <= 400 and 'TITLE.TXT' in names and len(d) - len(out) <= 20, len(names))

    def one(f):
        with tempfile.TemporaryDirectory() as st:
            os.mkdir(st + '/EACT')
            shutil.copy(f, st + '/EACT/A.G4E')
            return [run(st, 'EXE', SIM_EACTSHOT='check', SIM_TEXTSIZE=z) for z in '012']
    with ThreadPoolExecutor(4) as ex:
        for f, rs in zip(files, ex.map(one, files)):
            for z, r in zip('012', rs):
                t = r.stdout.decode()
                check('%s, letters %s' % (f[len(out):], z), 'HIGH' in t and 'WRONG' not in t and 'WIDE' not in t and b'NFIG' not in r.stderr, t + r.stderr.decode('latin-1')[-300:])
    return out


def t_folders(out):
    st = tempfile.mkdtemp(prefix='eactf')
    shutil.copytree(out, st + '/EACT')
    open(st + '/EACT/ZZ.G4E', 'wb').write(g4e.page('AA', [(g4e.RICH, b'x')]))
    os.mkdir(st + '/EACT/MINE')
    said = lambda keys, **e: run(st, keys, SIM_TEXTLOG='1', **e).stderr.decode('latin-1')
    tops = sorted((open(d + '/TITLE.TXT', encoding='utf-8').read().strip() for d in glob.glob(out + '/*')), key=lambda t: t)
    t = said('')
    check('folders first', all(x in t for x in ('Biology', 'C++ Engl', 'Folder')) and '|AA' not in t, t[-600:])
    names = [n for n in tops] + ['MINE']
    def go(title):
        """RIGHT until a folder's card: they stand by title"""
        for k in range(1, len(names) + 2):
            s = run(st, 'RIGHT ' * (k - 1) + 'EXE', SIM_TEXTLOG='1').stderr.decode('latin-1')
            if title in s.split('New Page')[-2 if s.count('New Page') > 1 else 0][-200:] and 'Basics' in s:
                return 'RIGHT ' * (k - 1) + 'EXE'
        return None
    into = go('C++ English')
    check('a folder opens', into, names)
    if not into:
        return
    a, b, c = said(into), said(into + ' EXE'), said(into + ' EXE EXE')
    check('its chapters', 'Branches, loops' in a, a[-500:])
    check('a chapter\'s pages in their order', 0 < b.rfind('What a program is') < b.rfind('Program structure') < b.rfind('Variables, types'), b[-600:])
    check('a page of it', 'algorithm' in c, c[-600:])
    here, back = run(st, into).stdout, run(st, into + ' EXE BACK').stdout
    check('BACK: out of a folder, on its row', here == back)
    check('BACK twice: the cards', run(st, into[:-4]).stdout == run(st, into + ' EXE EXE BACK BACK BACK').stdout)
    ch = st + '/EACT/CPPEN/01CPPBAS/'
    had = set(os.listdir(ch))
    run(st, into + ' EXE UP EXE XTT SQRT EXE')
    new = set(os.listdir(ch)) - had
    check('a new page is in the folder', len(new) == 1 and next(iter(new)).endswith('.G4E'), new)
    check('and not outside it', len(glob.glob(st + '/EACT/*.G4E')) == 1, glob.glob(st + '/EACT/*.G4E'))
    r = run(st, into + ' DEL')
    check('DEL leaves a folder alone', os.path.exists(ch + 'TITLE.TXT') and r.stdout == here)
    if new:
        n = len(os.listdir(ch))
        run(st, into + ' EXE LEFT LEFT DEL EXE')
        check('Delete in a folder', len(os.listdir(ch)) == n - 1, sorted(os.listdir(ch)))
    open(ch + '05X.G4T', 'wb').write(g4e.page('Left over', [(g4e.RICH, b'x')]))
    run(st, into + ' EXE')
    check('a save cut off in a folder is put right', os.path.exists(ch + '05X.G4E') and not os.path.exists(ch + '05X.G4T'))
    # a link goes to the page of its own folder
    d = st + '/EACT/MINE/'
    open(d + 'A.G4E', 'wb').write(g4e.page('A page', [(g4e.RICH, b'[Over there](page:B)')]))
    open(d + 'B.G4E', 'wb').write(g4e.page('B page', [(g4e.RICH, b'words of B')]))
    k = next((k for k in range(20) if 'A page' in said('RIGHT ' * k + 'EXE')), None)
    check('a folder of one\'s own', k is not None)
    if k is not None:
        t = said('RIGHT ' * k + 'EXE EXE OK')
        check('a link in a folder', 'KEY OK' in t and 'words' in t.split('KEY OK')[-1], t[-400:])
    shutil.rmtree(st)


t_nothing_lost()
out = t_shown()
t_folders(out)
shutil.rmtree(out)
print('allnotestest: passed %d of %d' % (ok, ok + bad))
sys.exit(bad != 0)
