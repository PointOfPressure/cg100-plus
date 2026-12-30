#!/usr/bin/env python3
"""V1DB: the Database app (REPORT-v1db.md).

  1. Every Casio screen of Database, replayed from HOME with a novice's keys
     (SQRT opens Database in UK order), against the real OS 02.20's frame
     (tests/v1db_ref/cases.json: "os_keys" are the keys cgemu got, US HOME
     order). The details screens' photos are compared too (V101PHOTO: CG100+
     reads them from the OS; nothing is masked), with 17 more elements across
     the table (d2_*) and the weight as the details show it (dw_*, dwe*).
  2. My files (CG100+'s own, + on): people's files made with tools/cudb.py, the
     list, each viewer, search, delete, Send to List, broken and missing files,
     against CG100+'s own frames (tests/v1db_ref/own/; --update rewrites them).
  3. What is saved: an edited weight and its brackets, a constant's value, the
     Store CSV; and the readers fuzzed (sim --cudb-fuzz).
    python3 tests/v1dbtest.py [-v] [--update] [name-prefix]"""
import json
import scratch
from conform import strip_keep          # V101FIX
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
REF = os.path.join(HERE, 'v1db_ref')
OWN = os.path.join(REF, 'own')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import cudb                                      # noqa: E402
VERB = '-v' in sys.argv
UPDATE = '--update' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
passed = total = 0


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:400]))


def ppm(b):
    m = re.match(rb'P6\n(\d+) (\d+)\n255\n', b)
    return (int(m.group(1)), int(m.group(2)), b[m.end():]) if m else (0, 0, b'')


def far(out, png, strip=False):
    """pixels far from the frame (magenta in the frame: not compared; strip: Casio's frames, the lists'
    right-hand strips not compared either, V101FIX conform.py)"""
    from PIL import Image
    w, h, data = ppm(out)
    if not os.path.exists(png):
        return 10 ** 6
    im = Image.open(png).convert('RGB')
    if im.size != (w, h):
        return 10 ** 6
    ref = im.tobytes()
    n = 0
    for i in (strip_keep(len(data)) if strip else range(0, len(data), 3)):
        if ref[i] == 255 and ref[i + 1] == 0 and ref[i + 2] == 255:
            continue
        if abs(data[i] - ref[i]) + abs(data[i + 1] - ref[i + 1]) + abs(data[i + 2] - ref[i + 2]) > 48:
            n += 1
    return n


def sim(keys, store=None, plus=False, args=None):
    env = dict(os.environ, SIM_APP='os', SIM_RAD='1', SIM_LOWER='0')
    env.pop('SIM_VANILLA', None)
    if not plus:
        env['SIM_VANILLA'] = '1'
    if store:
        env['SIM_STORE'] = store
    r = subprocess.run([SIM] + (args or keys), env=env, capture_output=True, timeout=300)
    return r.returncode, r.stdout, r.stderr


def save_png(out, path):
    from PIL import Image
    w, h, data = ppm(out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.frombytes('RGB', (w, h), data).save(path, optimize=True)


# --- 1. Casio's screens ----------------------------------------------------------------

def os_cases():
    cs = json.load(open(os.path.join(REF, 'cases.json')))
    todo = [(n, c) for n, c in sorted(cs.items()) if not ONLY or any(n.startswith(o) for o in ONLY)]

    def one(nc):
        n, c = nc
        code, out, err = sim(c['keys'])
        return n, code, far(out, os.path.join(REF, c['ref']), strip=True)
    with ThreadPoolExecutor(8) as ex:
        for n, code, d in ex.map(one, todo):
            case('os ' + n, code == 0 and d == 0, 'exit %d, %d pixels differ' % (code, d))


# --- 2. My files -----------------------------------------------------------------------

def content(d):
    """the sample files, as the PC side writes them"""
    from PIL import Image, ImageDraw
    src = os.path.join(d, 'src')
    os.makedirs(src, exist_ok=True)
    c = os.path.join(d, 'CUDB')
    open(src + '/trig.md', 'w').write(
        '# Trig identities\nThese come up in **every** Paper 1.\n\n## Pythagoras\n'
        '- sin squared plus cos squared is 1\n- divide by cos squared for the tan form\n'
        '1. Write the identity\n2. Substitute\n\n> Check the angle mode first.\n\n---\n'
        'A long line that keeps going so that it has to wrap onto the next line of the screen '
        'because it is longer than 384 pixels wide.\n')
    open(src + '/circles.md', 'w').write(
        '# Circles\nArea: $A=pi*r^2$ and circumference $C=2*pi*r$.\n$$x^2+y^2=r^2$$\n'
        'Quadratic formula:\n$$x=(-b+sqrt(b^2-4*a*c))/(2*a)$$\nGradient $m=(y2-y1)/(x2-x1)$\n'
        'Bad maths stays text: $3+/$\n')
    open(src + '/heights.csv', 'w').write('Name,Height (cm),Mass (kg)\nAmy,162,55.2\nBen,175,70\n'
                                          '"Cole, J",181,77.5\nDee,158,\n')
    im = Image.new('RGB', (600, 400), 'white')
    dr = ImageDraw.Draw(im)
    for i in range(0, 600, 20):
        dr.line([(i, 0), (600 - i, 400)], fill=(i % 255, 100, 200 - i % 200))
    dr.rectangle([50, 50, 250, 150], fill=(255, 0, 0))
    dr.ellipse([300, 200, 500, 380], fill=(0, 160, 0))
    im.save(src + '/pic.png')
    cudb.add(c, 'note', src + '/trig.md', 'Trig identities')
    cudb.add(c, 'sheet', src + '/circles.md', 'Circles and lines')
    cudb.add(c, 'table', src + '/heights.csv', 'Class heights')
    cudb.add(c, 'image', src + '/pic.png', 'A picture')
    pages = []
    for k in range(3):
        p = Image.new('RGB', (384, 300), 'white')
        dd = ImageDraw.Draw(p)
        dd.rectangle([10, 10, 374, 40], fill=(40, 80, 200))
        for j in range(10):
            dd.rectangle([20, 60 + 22 * j, 60 + 30 * ((j + k) % 10), 70 + 22 * j], fill=(0, 0, 0))
        pages.append(p)
    open(os.path.join(c, 'BOOKLET.CUI'), 'wb').write(cudb.make_cui(pages))
    with open(os.path.join(c, 'INDEX.TXT'), 'a', encoding='utf-8') as f:
        f.write('pdf\tBOOKLET.CUI\tFormula booklet\n')
    assert cudb.check(c) == [], cudb.check(c)
    return c


MY = ['CATALOG', '7', 'MINUS', 'DOT', 'EXP', 'COS', 'RPAR', 'SQUARE', 'MUL', 'EXE']      # HOME's search: MY FILES (no EACT.g3a in the store)

OWN_CASES = {
    'my_list': MY,
    'my_note': MY + ['OK'],
    'my_note_down': MY + ['OK'] + ['DOWN'] * 6,
    'my_sheet': MY + ['DOWN', 'OK'],
    'my_table': MY + ['DOWN', 'DOWN', 'OK'],
    'my_table_cell': MY + ['DOWN', 'DOWN', 'OK', 'RIGHT', 'DOWN'],
    'my_table_tools': MY + ['DOWN', 'DOWN', 'OK', 'RIGHT', 'TOOLS'],
    'my_table_lists': MY + ['DOWN', 'DOWN', 'OK', 'RIGHT', 'TOOLS', 'OK'],
    'my_table_sent': MY + ['DOWN', 'DOWN', 'OK', 'RIGHT', 'TOOLS', 'OK', '1'],
    'my_stats_list1': MY + ['DOWN', 'DOWN', 'OK', 'RIGHT', 'TOOLS', 'OK', '1', 'OK', 'HOME', '4'],
    'my_image': MY + ['DOWN', 'DOWN', 'DOWN', 'OK'],
    'my_image_zoom': MY + ['DOWN', 'DOWN', 'DOWN', 'OK', 'PLUS', 'RIGHT', 'DOWN'],
    'my_pdf': MY + ['UP', 'OK'],
    'my_pdf_page2': MY + ['UP', 'OK', 'NEXTTAB'],
    'my_search': MY + ['SQRT'],
    'my_search_none': MY + ['3'],
    'my_search_found': MY + ['SQRT', 'OK'],
    'my_search_nothing': MY + ['3', 'OK'],
    'my_tools': MY + ['TOOLS'],
    'my_delete_ask': MY + ['TOOLS', '2'],
    'my_deleted': MY + ['TOOLS', '2', 'OK'],
    'my_back': MY + ['BACK'],
}


def own_cases():
    d = tempfile.mkdtemp(prefix='v1db')
    try:
        base = tempfile.mkdtemp(prefix='v1dbc')
        content(base)
        todo = [(n, k) for n, k in sorted(OWN_CASES.items()) if not ONLY or any(n.startswith(o) for o in ONLY)]

        def one(nk):
            n, k = nk
            s = os.path.join(d, n)
            shutil.copytree(base, s, ignore=shutil.ignore_patterns('src'))
            code, out, err = sim(k, s, plus=True)
            png = os.path.join(OWN, n + '.png')
            if UPDATE and code == 0:
                save_png(out, png)
            return n, code, far(out, png), s
        with ThreadPoolExecutor(8) as ex:
            res = list(ex.map(one, todo))
        for n, code, dd, s in res:
            case('own ' + n, code == 0 and dd == 0, 'exit %d, %d pixels differ' % (code, dd))
            if n == 'my_deleted':
                idx = open(os.path.join(s, 'CUDB', 'INDEX.TXT'), encoding='utf-8').read()
                case('delete: the entry and its file go', 'TRIG.MD' not in idx
                     and not os.path.exists(os.path.join(s, 'CUDB', 'TRIG.MD'))
                     and 'CIRCLES.MD' in idx, idx)
        shutil.rmtree(base)
    finally:
        shutil.rmtree(d)


def broken_cases():
    """missing, damaged and odd files: a message, never a crash"""
    d = tempfile.mkdtemp(prefix='v1dbb')
    try:
        def store(name, files):
            s = os.path.join(d, name)
            os.makedirs(os.path.join(s, 'CUDB'), exist_ok=True)
            for f, b in files.items():
                open(os.path.join(s, 'CUDB', f), 'wb').write(b)
            return s
        sets = {
            'my_empty': {},
            'my_damaged': {'INDEX.TXT': b'CUDB 9\nnote\tA.TXT\tA\n'},
            'my_newer': {'INDEX.TXT': b'CUDB 1\nvideo\tV.MP4\tA film\n'},
            'my_missing_file': {'INDEX.TXT': b'CUDB 1\nnote\tGONE.TXT\tGone\n'},
            'my_bad_cui': {'INDEX.TXT': b'CUDB 1\nimage\tBAD.CUI\tBad picture\n', 'BAD.CUI': b'CUIM\x01\x00\x01' + b'\xff' * 40},
            'my_bad_csv': {'INDEX.TXT': b'CUDB 1\ntable\tBAD.CSV\tBad table\n', 'BAD.CSV': b'"a,b\n\xff\xfe,,,,\n' * 50},
            'my_bin_note': {'INDEX.TXT': b'CUDB 1\nnote\tBIN.TXT\tBinary\n', 'BIN.TXT': bytes(range(256)) * 20},
        }
        for n, files in sets.items():
            if ONLY and not any(n.startswith(o) for o in ONLY):
                continue
            s = store(n, files)
            keys = MY + (['OK'] if n not in ('my_empty', 'my_damaged', 'my_newer') else [])
            code, out, err = sim(keys, s, plus=True)
            png = os.path.join(OWN, n + '.png')
            if UPDATE and code == 0:
                save_png(out, png)
            dd = far(out, png)
            case('own ' + n, code == 0 and dd == 0, 'exit %d, %d pixels differ' % (code, dd))
        if not ONLY or any('my_no_folder'.startswith(o) or o.startswith('my_no') for o in ONLY):
            s = os.path.join(d, 'none')
            os.makedirs(s)
            code, out, err = sim(MY, s, plus=True)
            case('own my_no_folder', code == 0 and far(out, os.path.join(OWN, 'my_empty.png')) == 0, 'exit %d' % code)
    finally:
        shutil.rmtree(d)


def big_cases():
    """big files open and scroll in the simulator in reasonable time (calculator: DEVICE-TODO)"""
    if ONLY and not any(o.startswith('big') for o in ONLY):
        return
    from PIL import Image, ImageDraw
    d = tempfile.mkdtemp(prefix='v1dbg')
    try:
        c = os.path.join(d, 'CUDB')
        os.makedirs(c)
        note = ''.join('Line %d: **bold** text and $x^2+%d$ maths, more words to wrap the line.\n' % (i, i)
                       for i in range(900))[:65536]
        open(os.path.join(c, 'BIG.MD'), 'w').write(note)
        open(os.path.join(c, 'BIG.CSV'), 'w').write('n,sq,cube\n' + ''.join('%d,%d,%d\n' % (i, i * i, i ** 3)
                                                                          for i in range(1, 1000)))
        p = Image.new('RGB', (1152, 648), 'white')
        dr = ImageDraw.Draw(p)
        for i in range(0, 1152, 3):
            dr.line([(i, 0), (1152 - i, 648)], fill=(i % 256, (i * 7) % 256, (i * 13) % 256))
        open(os.path.join(c, 'BIG.CUI'), 'wb').write(cudb.make_cui([p]))
        open(os.path.join(c, 'INDEX.TXT'), 'w').write('CUDB 1\nsheet\tBIG.MD\tBig sheet\ntable\tBIG.CSV\tBig table\n'
                                                     'image\tBIG.CUI\tBig picture\n')
        for n, keys in (('big_note_end', MY + ['OK'] + ['PGDOWN'] * 40 + ['DOWN'] * 20),
                        ('big_table_end', MY + ['DOWN', 'OK'] + ['PGDOWN'] * 130 + ['RIGHT'] * 2),
                        ('big_picture_pan', MY + ['DOWN', 'DOWN', 'OK'] + ['PLUS'] * 3 + ['RIGHT'] * 20 + ['DOWN'] * 20)):
            t = time.time()
            code, out, err = sim(keys, d, plus=True)
            dt = time.time() - t
            png = os.path.join(OWN, n + '.png')
            if UPDATE and code == 0:
                save_png(out, png)
            dd = far(out, png)
            case('own ' + n, code == 0 and dd == 0 and dt < 30, 'exit %d, %d pixels differ, %.1f s' % (code, dd, dt))
    finally:
        shutil.rmtree(d)


# --- 3. What is saved, the fuzz ----------------------------------------------------------------

def saved_cases():
    if ONLY and not any(o.startswith('saved') or o.startswith('fuzz') for o in ONLY):
        return
    d = tempfile.mkdtemp(prefix='v1dbs')
    try:
        a, b = os.path.join(d, 'a'), os.path.join(d, 'b')
        os.makedirs(a)
        os.makedirs(b)
        # an edited weight (51.008 for H), He's brackets shown, Universal c edited to 5
        code, out, err = sim(['SQRT', 'OK', 'OK', 'TOOLS', '1', '5', 'OK', 'BACK', 'RIGHT', 'OK', 'TOOLS', '4',
                              'BACK', 'BACK', 'DOWN', 'OK', 'OK', '5', 'OK', 'SHIFT', 'AC'], a)    # (SHIFT AC: saved, as at power-off)
        case('saved: the run ends', code == 0, err[-300:])
        shutil.copy(os.path.join(a, 'CG100P.VAR'), b)
        code, out, err = sim(['SQRT', 'OK', 'OK'], b)
        case('saved: an edited weight comes back', far(out, os.path.join(OWN, 'saved_weight.png')) == 0 if not UPDATE
             else (save_png(out, os.path.join(OWN, 'saved_weight.png')) or True))
        code, out, err = sim(['SQRT', 'OK', 'RIGHT', 'OK'], b)
        case('saved: brackets shown come back', far(out, os.path.join(OWN, 'saved_brackets.png')) == 0 if not UPDATE
             else (save_png(out, os.path.join(OWN, 'saved_brackets.png')) or True))
        code, out, err = sim(['SQRT', 'DOWN', 'OK', 'OK'], b)
        case('saved: an edited constant comes back', far(out, os.path.join(OWN, 'saved_const.png')) == 0 if not UPDATE
             else (save_png(out, os.path.join(OWN, 'saved_const.png')) or True))
        # Store: \AB.csv, columns A-D as the OS's Spreadsheet
        c = os.path.join(d, 'c')
        os.makedirs(c)
        sim(['SQRT', 'OK', 'TOOLS', '3', 'XTT', 'FRAC', 'OK'], c)
        p = os.path.join(c, 'AB.csv')
        rows = open(p, encoding='utf-8', newline='').read().split('\r\n') if os.path.exists(p) else []
        case('saved: Store writes AB.csv', len(rows) == 119 and rows[0] == '1,H,1s,1.008'
             and rows[25] == '26,Fe,[Ar]3d⁶4s²,55.845' and rows[117] == '118,Og,,294', rows[:2])
        # the readers on broken files (also run under ASan/UBSan for the report)
        f = os.path.join(d, 'f')
        os.makedirs(os.path.join(f, 'CUDB'))
        r = subprocess.run([SIM, '--cudb-fuzz', '1', '3000'], capture_output=True, timeout=600,
                           env=dict(os.environ, SIM_STORE=f))
        m = re.search(rb'pages drawn (\d+)', r.stdout)
        case('fuzz: 3000 broken files read, pictures drawn', r.returncode == 0 and m and int(m.group(1)) > 0,
             r.stdout[-300:] + r.stderr[-300:])
    finally:
        shutil.rmtree(d)


os_cases()
own_cases()
broken_cases()
big_cases()
saved_cases()
print('passed %d of %d' % (passed, total))
