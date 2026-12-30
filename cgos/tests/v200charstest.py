#!/usr/bin/env python3
"""V200CHARS: the characters people have in their own files (REPORT-v200chars.md, docs/cudb.md "Text").

1. safe     the text editor: a text with every character we know, emoji, Chinese and broken bytes is opened, a line typed, saved: every
            byte there; DEL takes one character as people see it; the Python editor's file too
2. glyphs   every character of tools/mkchars.py is sent through: something is drawn, no "?" and no empty box; the lists in src/ are its
3. joined   a letter and an accent after it (a Mac's) is the letter with the accent, nothing where there is no such letter is lost
4. unknown  one empty box for each character seen (a family of emoji is one), broken bytes are Windows's letters, ASCII is itself
5. find     plain letters find the ones with accents, O2 finds the small two
6. screens  notes, tables, titles, sheets' maths, My files' search, HOME's, Python's print, from HOME with keys
    python3 tests/v200charstest.py [-v] [part ...]"""
import contextlib, io, os, random, re, subprocess, sys, tempfile, unicodedata as ud
from concurrent.futures import ThreadPoolExecutor
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('SIM_BIN') or HERE + '/../sim/build/sim'
sys.path.insert(0, HERE + '/../../tools')
import mkchars
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['safe', 'glyphs', 'joined', 'unknown', 'find', 'screens']
KNOWN = [chr(u) for u in sorted(mkchars.M) if u > 0x9f]
BOX = 'd8'
passed = total = 0
KEY = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(why)[:400]))


def shown(texts):
    """[(its Casio bytes in hex, its width, its 18 rows, its plain letters)] of each text (str or bytes, no line's end in it)"""
    b = b'\n'.join(t if isinstance(t, bytes) else t.encode() for t in texts) + b'\n'
    p = subprocess.run([SIM, '--cudb-chars'], input=b, capture_output=True, timeout=120)
    out = []
    for l in p.stdout.split(b'\n')[:-1]:
        h, w, r, q = l.split(b'|', 3)
        out.append((h.decode(), int(w), [int(x, 16) for x in r.split()], q))
    assert len(out) == len(texts), (len(out), len(texts), p.returncode)
    return out


def cells(h):
    """hex of a text -> its characters"""
    b, out = bytes.fromhex(h), []
    while b:
        n = 2 if b[0] in (0x7f, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9) else 1
        out.append(b[:n].hex()); b = b[n:]
    return out


def run(keys, files, app='os', **env):
    """(exit code, the text drawn after the last key, the files afterwards, the screen)"""
    with tempfile.TemporaryDirectory(prefix='v200chars') as d:
        for n, b in files.items():
            os.makedirs(os.path.dirname(d + '/' + n), exist_ok=True)
            open(d + '/' + n, 'wb').write(b)
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update(SIM_APP=app, SIM_STORE=d, SIM_TEXTLOG='1', SIM_LOWER='0', SIM_RAD='1', **env)
        r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
        log = r.stderr.decode('latin-1')
        return r.returncode, log[log.rfind('\nKEY '):], {n: open(d + '/' + n, 'rb').read() for n in files}, r.stdout


def logged(text):
    """a text as the log has it: Casio's bytes past ASCII as \\x.."""
    return ''.join(chr(b) if 0x20 <= b < 0x7f else '\\x%02x' % b for b in bytes.fromhex(shown([text])[0][0]))


def seen(text, log):
    """every word of the text is in the log's TEXT lines (they are drawn in pieces)"""
    all_ = re.sub(r'\s', '', ''.join(re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log, re.M)))
    return logged(text).replace(' ', '') in all_


# --- 1. nobody's text is lost -------------------------------------------------------------------------------------
FAMILY, FLAG, SKIN = '👨‍👩‍👧', '🇵🇱', '👍🏽'
MIX = ['a', 'b ', 'é', 'é', 'ẓ̇', '漢', '😀', FAMILY, FLAG, SKIN, '❤️', '⇌', '½', 'O₂', 'ℝ', 'λ', '한', 'א', '\u200b', '\n', '. ', 'word ', '€', '…']


def editor(text, keys):
    rc, log, f, _ = run('NEXTTAB OK ' + keys, {'N.TXT': text}, 'memory')
    return f['N.TXT'] if rc == 0 else b'exit %d' % rc


def units(s):
    """a text of MIX's pieces -> what one press of an arrow key passes"""
    out = []
    for p in s: out += list(p) if p in ('b ', '. ', 'word ', 'O₂') else [p]
    return out


def safe():
    all_ = (''.join(c + ('\n' if i % 29 == 0 else ' ') for i, c in enumerate(KNOWN)) + ' '.join(MIX)).encode()
    nfd = ud.normalize('NFD', all_.decode()).encode()
    bad = bytes(random.Random(3).choice([0xff, 0xe9, 0xc3, 0xa3, 0x41, 0x20, 0xf0, 0x9f, 0x0a, 0x80, 0xe2]) for _ in range(900))
    jobs = [('every character', all_, 'XTT EXE BACK 1', b'A\n' + all_), ('every character, accents apart', nfd, 'XTT EXE BACK 1', b'A\n' + nfd),
            ('broken bytes', bad, 'XTT EXE BACK 1', b'A\n' + bad), ('at the end', all_, 'TOOLS 9 EXE XTT BACK 1', all_ + b'\nA'),
            ('in the middle', all_, 'DOWN DOWN DOWN DOWN DOWN SHIFT LEFT XTT DEL BACK 1', all_), ('a page down', all_, 'PGDOWN PGDOWN XTT DEL FRAC DEL BACK 1', all_),
            ('Windows letters', 'Coûts £5 – été'.encode('cp1252'), 'XTT BACK 1', b'A' + 'Coûts £5 – été'.encode('cp1252')),
            ('marked, cut, pasted', all_, 'SHIFT 0 DOWN DOWN RIGHT DEL SHIFT DOT BACK 1', all_)]
    with ThreadPoolExecutor(8) as ex:
        for (name, _, _, want), got in zip(jobs, ex.map(lambda j: editor(j[1], j[2]), jobs)):
            check('safe: ' + name, got == want, '%d bytes, not %d; first other at %d' % (len(got), len(want), next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), -1)))

        def one(seed):
            r = random.Random(seed)
            t = units([r.choice(MIX[:-6] + MIX[-5:]) for _ in range(40)])     # (without the space that has no width: it is part of what is before it)
            t = [x for x in t if x != '\u200b']
            at, n = r.randrange(5, len(t)), r.randrange(1, 5)
            return seed, editor(''.join(t).encode(), 'RIGHT ' * at + 'DEL ' * n + 'XTT BACK 1').decode(), ''.join(t[:at - n]) + 'A' + ''.join(t[at:]), t[:at]
        for seed, got, want, t in ex.map(one, range(40)):
            # (a letter typed at the start or after a full stop is a capital; its case is the editor's own)
            check('safe: DEL %d' % seed, got.lower() == want.lower(), (got, want))
    py = ('# ' + ' '.join(MIX).replace('\n', '') + '\nprint("été λ 漢 😀")\n').encode()
    rc, _, f, _ = run('POW XTT DOWN TOOLS 2 3', {'module.py': py})
    check('safe: the Python editor', rc == 0 and f['module.py'].rstrip(b'\n') == b'a' + py.rstrip(b'\n'), f['module.py'])
    rc, _, f, _ = run('POW RIGHT RIGHT RIGHT RIGHT RIGHT DEL TOOLS 2 3', {'module.py': '# été\n'.encode()})
    check('safe: the Python editor, DEL', f['module.py'].rstrip(b'\n') == '# ét'.encode(), f['module.py'])


# --- 2. every character has a picture -----------------------------------------------------------------------------
def glyphs():
    got = shown(KNOWN)
    space = [c for c in KNOWN if mkchars.M[ord(c)] in (' ', 32)]
    for name, bad in (('nothing is drawn', [c for c, g in zip(KNOWN, got) if not any(g[2]) and c not in space]),
                      ('a question mark', [c for c, g in zip(KNOWN, got) if '3f' in cells(g[0]) and c not in '⁇⁈⁉']),
                      ('an empty box', [c for c, g in zip(KNOWN, got) if BOX in cells(g[0])]),
                      ('wider than it says', [c for c, g in zip(KNOWN, got) if g[1] < 48 and any(r & ((1 << (48 - g[1])) - 1) for r in g[2])]),
                      ('no width', [c for c, g in zip(KNOWN, got) if g[1] < 2])):
        check('glyphs: none is ' + name, not bad, ' '.join('%s %04X' % (c, ord(c)) for c in bad))
    ours = {}
    for c, g in zip(KNOWN, got):
        if g[0][:2] in ('e8', 'e9') and len(g[0]) == 4: ours.setdefault(tuple(g[2]), set()).add(g[0])
    check('glyphs: %d of ours, no two the same' % len(ours), len(ours) > 195 and all(len(x) == 1 for x in ours.values()), [x for x in ours.values() if len(x) > 1])
    want = 'ÀÉÎÕÜàéîõüçßøåæœŒżółŁęąśćńřšžűőαβγδεθλμπρσφωΓΔΘΛΣΦΨΩабвгдежзиклмнАБВГДЕ²³₂₃⁻⁺₊₋→←↑↓↔⇒⇔≤≥≠≈≡±×÷√∞∈∉∅∪∩⊂⊆∀∃∂∇∫∑∏°′″⇌½⅓¼¾ℝℤℚℕℂħℓ∝⟨⟩⌊⌋⌈⌉∛✓✗‰∘€£¥«»“”‘’…–—•·ґєіїҐğşıİșțăâşķģē' \
           '\u2126\u212a\u212b◦♀♂⑩Ⅱℒ─│├' \
           'ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻ⁽⁾⁼₍₎₌≪≫'
    check('glyphs: the ones in the brief', all(ord(c) in mkchars.M for c in want), [c for c in want if ord(c) not in mkchars.M])
    with tempfile.TemporaryDirectory(prefix='v200chars') as d:
        old, mkchars.OUT = mkchars.OUT, d + '/'
        try:
            with contextlib.redirect_stdout(io.StringIO()): mkchars.main()
        finally: mkchars.OUT = old
        for n in ('chars_map.h', 'chars_own.h'):
            check('glyphs: src/%s is what tools/mkchars.py writes' % n, open(d + '/' + n).read() == open(HERE + '/../src/' + n).read(), 'run tools/mkchars.py')


def joined():
    two = [c for c in KNOWN if len(ud.normalize('NFD', c)) > 1 and ud.normalize('NFC', c) == c]
    a, b = shown(two), shown([ud.normalize('NFD', c) for c in two])
    bad = [c for c, x, y in zip(two, a, b) if x[0] != y[0]]
    check('joined: %d letters, accents apart' % len(two), len(two) > 300 and not bad, ' '.join(bad))
    for t, w in (('q̃', 'q'), ('M̌', 'M'), ('ê̌', 'ê')):     # (no such letters: what there is of them is kept)
        g = shown([t, w])
        check('joined: %s has at least its letter' % t, g[0][0][:len(g[1][0])] == g[1][0] or g[0][0] == g[1][0], g[0][0])


def unknown():
    for name, t, n in (('emoji', '😀🚀', 2), ('a family', FAMILY, 1), ('a flag', FLAG, 1), ('a skin colour', SKIN, 1), ('Chinese', '漢字かな', 4),
                       ('Korean', '한국', 2), ('Hebrew', 'אב', 2), ('keycap', '😀️', 1)):
        g = cells(shown([t])[0][0])
        check('unknown: ' + name, g == [BOX] * n, g)
    w = shown([FAMILY])[0]
    check('unknown: as wide as a letter', 8 <= w[1] <= 14 and any(w[2]), w[1])
    s = ''.join(map(chr, range(32, 127)))
    check('unknown: ASCII is itself', bytes.fromhex(shown([s])[0][0]).decode('latin-1') == s, shown([s])[0][0])
    w = 'Coûts £5 – été “x” €'
    check('unknown: Windows letters', shown([w.encode('cp1252')])[0][0] == shown([w])[0][0], shown([w.encode('cp1252')])[0][0])
    r = random.Random(1)
    bad = [bytes(r.choice([r.randrange(128, 256), r.randrange(32, 127)]) for _ in range(60)) for _ in range(400)]
    check('unknown: broken bytes never a "?"', all('3f' not in cells(g[0]) or b'?' in t for t, g in zip(bad, shown(bad))))


def find():
    for t, w in (('élève', 'eleve'), ('Größe', 'grosse'), ('O₂', 'o2'), ('x²', 'x2'), ('żółw', 'zolw'), ('cœur', 'coeur'), ('½', '1/2'), ('ğış', 'gis'), ('Łódź', 'lodz'), ('Åse', 'ase')):
        g = shown([t])[0][3].decode('latin-1').lower()
        check('find: %s is %s' % (t, w), g == w, g)


# --- 6. screens ---------------------------------------------------------------------------------------------------
MY = 'CATALOG 7 MINUS OK '
NOTE = '# La santé\n**Élève, cœur** O₂ → CO₂ ⇌ ½ ℝ 😀\n'
TABLE = 'Élève;Größe\nŁukasz;2 kΩ\nŞule;½\n'
SHEET = '$λ = h/(mv)$\n$E = ½mv²$\n$x ≤ 3$\n'


def screens():
    F = {'My files/B.txt': NOTE.encode(), 'My files/C.csv': TABLE.encode(), 'My files/D.md': SHEET.encode(), 'My files/Été.txt': b'x\n'}
    CHARS = ['é', 'λ', 'µ', '₂', '⇌', '½', 'ℝ', 'ż', 'Ω', '😀', 'а', '→']
    word = lambda w: ' '.join(KEY[c] for c in w)
    o2 = 'ALPHA ALPHA 2'        # (capitals, small letters, digits)
    jobs = {
        'note': (MY + 'OK', F, {}), 'table': (MY + 'DOWN OK', F, {}), 'sheet': (MY + 'DOWN DOWN OK', F, {}), 'list': (MY, F, {}),
        'search': (MY + word('ELEVE') + ' OK', F, {}), 'search title': (MY + word('ETE') + ' OK', F, {}),
        'search O2': (MY + KEY['O'] + ' ' + o2 + ' OK', F, {}), 'home': ('CATALOG ' + word('ETE'), F, {}), 'plus off': (MY, F, {'SIM_VANILLA': '1'}),
        **{'python ' + c: ('POW TOOLS 4', {'module.py': ('print("%s")\n' % c).encode()}, {}) for c in CHARS + ['?', '漢', ' ']},
        **{'python editor ' + c: ('POW', {'module.py': ('#%s|\n' % c).encode()}, {}) for c in CHARS + ['?', '漢', ' ']},
        'name': ('NEXTTAB', {'Été.txt'.encode('utf-8').decode('utf-8'): b'x'}, {}),
    }
    with ThreadPoolExecutor(8) as ex:
        got = dict(zip(jobs, ex.map(lambda j: run(j[0], j[1], 'memory' if j[0] == 'NEXTTAB' else 'os', **j[2]), jobs.values())))

    def has(job, *texts):
        rc, log, *_ = got[job]
        for t in texts: check('screens: %s: %s' % (job, t), rc == 0 and seen(t, log), re.findall(r'^TEXT .*$', log, re.M)[:14])
    has('note', 'La santé', 'Élève,', 'cœur', 'O₂', 'CO₂', '⇌', '½', 'ℝ', '😀')
    has('table', 'Élève', 'Größe', 'Łukasz', '2 kΩ', 'Şule', '½')
    has('list', 'Été')
    has('search', 'Élève, cœur')
    has('search title', 'Été')
    has('search O2', 'O₂')
    has('home', 'Été')
    has('name', 'Été.txt')
    # (Python draws its own rows: no words in the log. Each character is a picture of its own; those we don't know are the empty box)
    for p in 'python ', 'python editor ':
        pic = lambda c: got[p + c][3]
        for c in CHARS: check('screens: %s%s' % (p, c), pic(c) != pic(' ') and pic(c) != pic('?') and (pic(c) == pic('漢')) == (c == '😀'))
        check('screens: %s: no two the same' % p, len({pic(c) for c in CHARS}) == len(CHARS))
    check('screens: a sheet\'s maths is drawn as maths', '$' not in ''.join(re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', got['sheet'][1], re.M)), got['sheet'][1][-300:])
    check('screens: + off: no My files', not seen('Été', got['plus off'][1]))


if __name__ == '__main__':
    for p in PARTS: globals()[p]()
    print('v200charstest: passed %d of %d' % (passed, total))
    sys.exit(passed != total)
