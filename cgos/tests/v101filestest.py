#!/usr/bin/env python3
"""V101FILES: My files without the installer (REPORT-v101files.md).

  1. The folder itself: "My files" listed as it is (no index), titles from
     the file names, natural order, hidden files and folders left out, long
     and odd names, an INDEX.TXT's titles, the CUDB folder from the 1.0.0 installer
     still listed beside it, 200 files.
  2. Each kind opened from the list: pictures, notes, tables, and the
     messages (PDF, other kinds, progressive JPEG, interlaced PNG, HEIC,
     names too long or with letters the calculator lacks); delete.
  3. The picture decoders (sim --cimg) against PIL: PNG, JPEG, BMP in their
     variants, phone-size photos and screenshots, EXIF orientation, files
     that do not open; the fuzz (sim --cudb-fuzz SEED N FILE...).
  4. Add files: the empty screen, TOOLS, waiting for the cable, the OS's
     USB Flash (the simulator: SIM_USB, SIM_USB_FILE), an OS not known.
  5. CG100+'s own frames of these screens (tests/v101files_ref/; --update).
    python3 tests/v101filestest.py [-v] [--update] [name-prefix]"""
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
REF = os.path.join(HERE, 'v101files_ref')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import cudb                                      # noqa: E402
VERB = '-v' in sys.argv
UPDATE = '--update' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
passed = total = 0
MY = ['CATALOG', '7', 'MINUS', 'OK']            # HOME's search > My files (with EACT.g3a installed they are a row of eActivity's list)
HINT = 'Type a word to search'                  # V200NOTEFIND


def want(name):
    return not ONLY or any(name.startswith(o) for o in ONLY)


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:500]))


def ppm(b):
    m = re.match(rb'P6\n(\d+) (\d+)\n255\n', b)
    return (int(m.group(1)), int(m.group(2)), b[m.end():]) if m else (0, 0, b'')


def far(out, png):
    """pixels far from CG100+'s own frame"""
    from PIL import Image
    w, h, data = ppm(out)
    if not os.path.exists(png):
        return 10 ** 6
    im = Image.open(png).convert('RGB')
    if im.size != (w, h):
        return 10 ** 6
    ref = im.tobytes()
    return sum(1 for i in range(0, len(data), 3)
               if abs(data[i] - ref[i]) + abs(data[i + 1] - ref[i + 1]) + abs(data[i + 2] - ref[i + 2]) > 48)


def sim(keys, store, **env):
    e = dict(os.environ, SIM_APP='os', SIM_RAD='1', SIM_LOWER='0', SIM_TEXTLOG='1', SIM_STORE=store)
    e.pop('SIM_VANILLA', None)                  # My files is CG100+'s own (+ on)
    e.update({k: str(v) for k, v in env.items()})
    r = subprocess.run([SIM] + keys, env=e, capture_output=True, timeout=300)
    return r.returncode, r.stdout, r.stderr.decode('latin-1')


def last_screen(log):
    """the text drawn after the last key"""
    lines = log.splitlines()
    i = max([k for k, l in enumerate(lines) if l.startswith('KEY')] or [0])
    t = [l.split(' ', 3)[3] for l in lines[i:] if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    return [x for x in t if x != HINT]          # (what the list says on its title's line: v200notefindtest looks at it)


def frame(name, out):
    png = os.path.join(REF, name + '.png')
    if UPDATE:
        from PIL import Image
        w, h, data = ppm(out)
        os.makedirs(REF, exist_ok=True)
        Image.frombytes('RGB', (w, h), data).save(png, optimize=True)
    return far(out, png)


# --- 1. The folder -----------------------------------------------------------------------

def interlaced(im, path):
    """a PNG marked interlaced (Adam7): PIL writes only plain ones"""
    import struct
    import zlib
    im.save(path)
    b = bytearray(open(path, 'rb').read())
    b[28] = 1
    struct.pack_into('>I', b, 29, zlib.crc32(bytes(b[12:29])))
    open(path, 'wb').write(bytes(b))


def folder(d):
    """the files a person drags in, as a computer names them"""
    s = os.path.join(d, 'list')
    m = os.path.join(s, 'My files')
    os.makedirs(os.path.join(m, 'Old'))
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (480, 360), (250, 250, 245))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 460, 120], fill=(30, 60, 160))
    dr.ellipse([60, 160, 260, 340], fill=(200, 40, 40))
    dr.polygon([(300, 340), (380, 160), (460, 340)], fill=(30, 150, 60))
    im.save(os.path.join(m, 'Board photo.jpg'), quality=90)
    files = {
        'data 10.csv': b'a,b\n1,2\n', 'data 9.csv': b'Height,Mass\n3,4\n',
        'Café notes.txt': 'Café au lait\n'.encode(),
        'A very long file name that goes on and on beyond forty characters.md': b'# Long\nx\n',
        '._Board photo.jpg': b'\x00\x05\x16\x07', '.DS_Store': b'x', 'Thumbs.db': b'x', 'desktop.ini': b'x',
        'essay.docx': b'PK\x03\x04', 'book.pdf': b'%PDF-1.4\n', 'photo.heic': b'\x00\x00\x00\x18ftypheic\x00\x00\x00\x00',
        '日本.txt': b'x\n', 'Old/inner.txt': b'y',
    }
    for n, b in files.items():
        open(os.path.join(m, n), 'wb').write(b)
    im.save(os.path.join(m, 'progressive.jpg'), progressive=True)
    interlaced(im, os.path.join(m, 'interlaced.png'))
    return s


LIST = [r'A very long file name that goes on and\xe5\x94', 'Board photo', 'book', r'Caf\xe6\x0a notes', 'data 9', 'data 10',
        'essay', 'interlaced', 'photo', 'progressive', r'\xd8\xd8']


def list_cases(d):
    if not want('list'):
        return
    s = folder(d)
    code, out, log = sim(MY, s)
    top = last_screen(log)
    case('list: the folder, in order', code == 0 and top[1:] == LIST[:7], top)
    case('list: a name in other letters last', last_screen(sim(MY + ['UP'], s)[2])[-1:] == [r'\xd8\xd8'], '')
    case('list frame', frame('list', out) == 0, 'differs')
    code, out, log = sim(MY + ['UP'], s)
    case('list: UP wraps to the last', last_screen(log)[1:] == LIST[4:], last_screen(log))
    hidden = [t for t in last_screen(log) + top if t.startswith('.') or t in ('Thumbs', 'desktop', 'Old', 'inner')]
    case('list: hidden files and folders left out', not hidden, hidden)

    # an INDEX.TXT in the folder: its titles; the index itself not listed
    s2 = os.path.join(d, 'index')
    m = os.path.join(s2, 'My files')
    os.makedirs(m)
    open(os.path.join(m, 'INDEX.TXT'), 'w').write('CUDB 1\nnote\tN1.TXT\tMy own title\n')
    open(os.path.join(m, 'N1.TXT'), 'w').write('one\n')
    open(os.path.join(m, 'Other.txt'), 'w').write('two\n')
    code, out, log = sim(MY, s2)
    case('list: INDEX.TXT titles used, the index not listed', last_screen(log)[1:] == ['My own title', 'Other'], last_screen(log))

    # the 1.0.0 installer's \CUDB\ beside the folder
    s3 = os.path.join(d, 'both')
    os.makedirs(os.path.join(s3, 'My files'))
    src = os.path.join(d, 'src.md')
    open(src, 'w').write('# Trig\nsin\n')
    cudb.add(os.path.join(s3, 'CUDB'), 'note', src, 'Trig identities')
    open(os.path.join(s3, 'My files', 'Vectors.txt'), 'w').write('v\n')
    code, out, log = sim(MY, s3)
    case('list: CUDB and My files together', last_screen(log)[1:] == ['Trig identities', 'Vectors'], last_screen(log))

    # 200 files: listed, in natural order, quickly
    s4 = os.path.join(d, 'many')
    m = os.path.join(s4, 'My files')
    os.makedirs(m)
    for i in range(1, 201):
        open(os.path.join(m, 'Note %d.txt' % i), 'w').write('n %d\n' % i)
    t = time.time()
    code, out, log = sim(MY + ['UP'], s4)
    secs = time.time() - t
    sc = last_screen(log)
    case('list: 200 files, the last is Note 200', code == 0 and sc[-1:] == ['Note 200'] and sc[1] == 'Note 194', sc)
    case('list: 200 files in under 3 s (simulator)', secs < 3, '%.1f s' % secs)
    code, out, log = sim(MY, s4)
    case('list: 200 files, the first', last_screen(log)[1:4] == ['Note 1', 'Note 2', 'Note 3'], last_screen(log))


# --- 2. Opening each kind ----------------------------------------------------------------

OPEN = {
    # list position: (what the screen must show, what it must not)
    0: (["Can't open: its name is too", '(40 characters at most).'], []),
    1: (['Board photo'], ["Can't open", 'damaged']),
    2: (['PDFs need converting:', 'add them with Casio Unlocked', 'on a PC.'], []),
    3: ([r'Caf\xe6\x0a '], []),
    4: (['Height', 'Mass'], []),
    6: (["Can't open this kind of file.", 'These open: .txt .md .csv', '.png .jpg .bmp'], []),
    7: (["Can't open this picture:", 'convert it with Casio Unlocked', '(interlaced PNG)'], []),
    8: (["Can't open this picture:", '(HEIC photo)'], []),
    9: (["Can't open this picture:", '(progressive JPEG)'], []),
    10: (["Can't open: its name has", 'letters the calculator lacks.'], []),
}
FRAMES = {1: 'open_photo', 2: 'open_pdf', 6: 'open_other', 9: 'open_progressive'}


def open_cases(d):
    if not want('open'):
        return
    s = folder(d)

    def one(i):
        keys = MY + (['UP'] * (len(LIST) - i) if i > 6 else ['DOWN'] * i) + ['OK']
        return i, sim(keys, s)
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, sorted(OPEN)))
    for i, (code, out, log) in res:
        sc = last_screen(log)
        yes, no = OPEN[i]
        joined = ''.join(sc)                    # a note draws word by word
        miss = [w for w in yes if w not in sc and w not in joined]
        bad = [w for w in no if any(w in t for t in sc)]
        case('open %d %s' % (i, LIST[i]), code == 0 and not miss and not bad, 'missing %s, unwanted %s: %s' % (miss, bad, sc))
        if i in FRAMES:
            case('open frame ' + FRAMES[i], frame(FRAMES[i], out) == 0, 'differs')
    # BACK from a picture, then OK again: the same picture, from memory
    code, out, log = sim(MY + ['DOWN', 'OK', 'BACK', 'OK'], s)
    case('open: the picture again after BACK', code == 0 and frame('open_photo', out) == 0, last_screen(log))
    # delete a folder file: it goes from the folder
    s2 = os.path.join(d, 'del')
    os.makedirs(os.path.join(s2, 'My files'))
    for n in ('Alpha.txt', 'Beta.txt'):
        open(os.path.join(s2, 'My files', n), 'w').write(n)
    code, out, log = sim(MY + ['TOOLS', '2', 'OK'], s2)
    left = sorted(os.listdir(os.path.join(s2, 'My files')))
    case('delete: the file goes from the folder', code == 0 and left == ['Beta.txt'] and last_screen(log)[1:] == ['Beta'],
         '%s %s' % (left, last_screen(log)))


# --- 3. The decoders ---------------------------------------------------------------------

def cimg(path, w, h):
    r = subprocess.run([SIM, '--cimg', path, str(w), str(h)], capture_output=True, timeout=300)
    m = re.search(r'cimg (\d+) \((.*?)\) (\d+)x(\d+) file (\d+)x(\d+) ([\d.]+)s', r.stderr.decode())
    return r.returncode, r.stdout, m


def mean_err(out, ref):
    from PIL import ImageChops, ImageStat
    w, h, data = ppm(out)
    from PIL import Image
    a = Image.frombytes('RGB', (w, h), data)
    b = ref.convert('RGB').resize((w, h), Image.BOX)
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def pictures(d):
    """each format's variants, as cameras, phones and PCs write them"""
    from PIL import Image, ImageDraw, ImageOps
    import random
    random.seed(5)
    p = os.path.join(d, 'pic')
    os.makedirs(p)
    im = Image.new('RGB', (300, 200), 'white')
    dr = ImageDraw.Draw(im)
    for i in range(0, 300, 6):
        dr.rectangle([i, 0, i + 5, 200], fill=(i * 255 // 300, 120, 255 - i * 255 // 300))
    dr.ellipse([40, 40, 160, 160], fill=(240, 200, 20))
    dr.rectangle([180, 30, 280, 170], fill=(20, 20, 20))
    pics = {}

    def put(name, img, ref=None, **kw):
        img.save(os.path.join(p, name), **kw)
        pics[name] = ref if ref is not None else img
    put('rgb.png', im)
    rgba = im.convert('RGBA')
    rgba.putalpha(Image.linear_gradient('L').resize(im.size))
    white = Image.new('RGBA', im.size, 'white')
    put('rgba.png', rgba, Image.alpha_composite(white, rgba))
    put('palette.png', im.convert('P', palette=Image.ADAPTIVE), im.convert('P', palette=Image.ADAPTIVE))
    put('gray.png', im.convert('L'))
    put('gray16.png', im.convert('L').convert('I').point(lambda v: v * 257).convert('I;16'), im.convert('L'))
    art = im.convert('L').point(lambda v: 255 if v > 128 else 0).convert('1', dither=Image.NONE)
    put('bw.png', art)
    put('q444.jpg', im, quality=92, subsampling=0)
    put('q422.jpg', im, quality=92, subsampling=1)
    put('q420.jpg', im, quality=92, subsampling=2)
    put('gray.jpg', im.convert('L'), quality=92)
    for o in (3, 6, 8):
        ex = Image.Exif()
        ex[0x0112] = o
        im.save(os.path.join(p, 'rot%d.jpg' % o), quality=92, exif=ex.tobytes())
        pics['rot%d.jpg' % o] = ImageOps.exif_transpose(Image.open(os.path.join(p, 'rot%d.jpg' % o)))
    put('b24.bmp', im)
    put('b8.bmp', im.convert('P', palette=Image.ADAPTIVE), im.convert('P', palette=Image.ADAPTIVE))
    put('b1.bmp', art)
    put('b32.bmp', rgba.convert('RGBA'), Image.alpha_composite(white, rgba) if False else rgba.convert('RGB'))
    return p, pics


def phone(d):
    """phone-size: a 12 MP photo (EXIF portrait, 4:2:0), a screenshot, a 12 MP PNG"""
    from PIL import Image, ImageDraw, ImageOps
    import random
    random.seed(7)
    p = os.path.join(d, 'phone')
    os.makedirs(p)
    W, H = 4032, 3024
    rgb = Image.merge('RGB', (Image.linear_gradient('L').resize((W, H)), Image.radial_gradient('L').resize((W, H)),
                              Image.effect_noise((W, H), 60)))
    dr = ImageDraw.Draw(rgb)
    for i in range(300):
        x, y, s = random.randrange(W), random.randrange(H), random.randrange(20, 400)
        dr.ellipse([x, y, x + s, y + s], fill=(random.randrange(256), random.randrange(256), random.randrange(256)))
    rgb = Image.blend(rgb, Image.effect_noise((W, H), 90).convert('RGB'), 0.15)
    ex = Image.Exif()
    ex[0x0112] = 6
    rgb.save(os.path.join(p, 'photo.jpg'), quality=80, subsampling=2, exif=ex.tobytes())
    rgb.save(os.path.join(p, 'photo.png'), compress_level=1)
    s = Image.new('RGB', (1170, 2532), (245, 245, 250))
    dr = ImageDraw.Draw(s)
    for i in range(30):
        dr.rectangle([40, 80 + i * 80, 1130, 140 + i * 80], fill=(random.randrange(256), 200, 220))
    s.save(os.path.join(p, 'screenshot.png'))
    return p, {'photo.jpg': ImageOps.exif_transpose(Image.open(os.path.join(p, 'photo.jpg'))), 'photo.png': rgb,
               'screenshot.png': s}


def decoder_cases(d):
    if not want('dec'):
        return
    p, pics = pictures(d)

    def one(nw):
        n, (w, h) = nw
        return n, w, h, cimg(os.path.join(p, n), w, h)
    todo = [(n, s) for n in sorted(pics) for s in ((768, 432), (384, 193), (300, 200))]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, todo))
    for n, w, h, (code, out, m) in res:
        ref = pics[n]
        rw, rh = ref.size
        k = min(w / rw, h / rh, 1)
        ew, eh = max(1, round(rw * k)), max(1, round(rh * k))
        size_ok = m and abs(int(m.group(3)) - ew) <= 1 and abs(int(m.group(4)) - eh) <= 1
        err = mean_err(out, ref) if code == 0 and m else 999
        # 1:1 is close (RGB565, JPEG rounding); a downscale is a box filter sampled, so
        # thin lines alias a little; 1-bit art most of all
        lim = 4 if k == 1 else 22 if n in ('bw.png', 'b1.bmp') else 12
        case('dec %s at %dx%d' % (n, w, h), code == 0 and size_ok and err <= lim,
             'exit %d, %s, error %.1f (at most %d)' % (code, m.group(0) if m else '?', err, lim))

    pp, ph = phone(d)
    for n, lim_s in (('photo.jpg', 2.0), ('photo.png', 3.0), ('screenshot.png', 1.0)):
        code, out, m = cimg(os.path.join(pp, n), 768, 432)
        err = mean_err(out, ph[n]) if code == 0 else 999
        case('dec phone %s' % n, code == 0 and err <= 10, '%s error %.1f' % (m.group(0) if m else '?', err))
        case('dec phone %s in under %.0f s (simulator, host)' % (n, lim_s), m and float(m.group(7)) < lim_s, m.group(0) if m else '?')
        if n == 'photo.jpg':
            case('dec phone photo.jpg upright (EXIF 6): 324x432', m and m.group(3) == '324' and m.group(4) == '432', m.group(0) if m else '?')

    # files that do not open: the reason the viewer shows
    from PIL import Image
    im = pics['rgb.png']
    bad = os.path.join(d, 'bad')
    os.makedirs(bad)
    im.save(os.path.join(bad, 'prog.jpg'), progressive=True)
    interlaced(im, os.path.join(bad, 'inter.png'))
    im.convert('CMYK').save(os.path.join(bad, 'cmyk.jpg'))
    im.save(os.path.join(bad, 'pic.gif'))
    im.save(os.path.join(bad, 'pic.tif'))
    open(os.path.join(bad, 'pic.heic'), 'wb').write(b'\x00\x00\x00\x18ftypheic' + bytes(16))
    whole = open(os.path.join(p, 'q420.jpg'), 'rb').read()
    open(os.path.join(bad, 'head.jpg'), 'wb').write(whole[:120])
    open(os.path.join(bad, 'half.jpg'), 'wb').write(whole[:len(whole) // 2])
    png = open(os.path.join(p, 'rgb.png'), 'rb').read()
    open(os.path.join(bad, 'half.png'), 'wb').write(png[:len(png) // 2])
    open(os.path.join(bad, 'empty.png'), 'wb').write(b'')
    open(os.path.join(bad, 'text.jpg'), 'wb').write(b'hello, not a picture\n')
    rle = bytearray(open(os.path.join(p, 'b8.bmp'), 'rb').read())
    rle[30] = 1                                 # BI_RLE8
    open(os.path.join(bad, 'rle.bmp'), 'wb').write(bytes(rle))
    expect = {
        'prog.jpg': (1, 'progressive JPEG'), 'inter.png': (1, 'interlaced PNG'), 'cmyk.jpg': (1, 'CMYK JPEG'),
        'pic.gif': (1, 'GIF picture'), 'pic.tif': (1, 'TIFF picture'), 'pic.heic': (1, 'HEIC photo'),
        'head.jpg': (2, None), 'empty.png': (2, 'empty file'), 'text.jpg': (2, 'not a picture'),
        'rle.bmp': (1, 'compressed BMP'), 'half.jpg': (0, None), 'half.png': (0, None),
    }
    for n, (rc, why) in sorted(expect.items()):
        code, out, m = cimg(os.path.join(bad, n), 768, 432)
        got = m.group(2) if m else None
        case('dec bad %s' % n, code == rc and (why is None or got == why) and (rc == 0 or got),
             'exit %d (%s), wanted %d (%s)' % (code, got, rc, why))

    # the fuzz: every broken picture gives one of the answers, with a reason
    seeds = [os.path.join(p, n) for n in sorted(pics)] + [os.path.join(bad, n) for n in ('prog.jpg', 'inter.png', 'rle.bmp')]
    r = subprocess.run([SIM, '--cudb-fuzz', '1', '3000'] + seeds, capture_output=True, timeout=900)
    m = re.search(r'cudb-fuzz-img 1 3000: opened (\d+).*failures (\d+)', r.stdout.decode())
    case('fuzz: 3000 broken pictures, each opened or with a reason', r.returncode == 0 and m and m.group(2) == '0'
         and int(m.group(1)) > 0, r.stdout.decode()[-400:] + r.stderr.decode()[-400:])


# --- 4. Add files ------------------------------------------------------------------------

def add_cases(d):
    if not want('add'):
        return
    s = os.path.join(d, 'empty')
    os.makedirs(s)
    code, out, log = sim(MY, s)
    sc = last_screen(log)
    case('add: the empty screen names the folder and USB Flash', code == 0 and 'No files yet.' in sc
         and 'the "My files" folder: open Link, plug in' in sc and 'a cable, choose USB Flash, drag them in.' in sc
         and '[OK]: Add files' in sc, sc)
    case('add frame empty', frame('empty', out) == 0, 'differs')
    case('add: My files makes its folder', os.path.isdir(os.path.join(s, 'My files')), os.listdir(s))
    code, out, log = sim(MY + ['OK'], s)
    sc = last_screen(log)
    case('add: OK, waiting for the cable', sc[:1] == ['Add files'] and 'Waiting for the cable...' in sc
         and '1. Plug the USB cable into this' in sc and '3. Eject. The files are listed here.' in sc and 'Choose USB Flash' not in ' '.join(sc), sc)
    case('add frame waiting', frame('add_waiting', out) == 0, 'differs')
    code, out, log = sim(MY + ['OK', 'BACK'], s)
    case('add: BACK, the list again', last_screen(log)[:2] == ['My Files', 'No files yet.'], last_screen(log))
    code, out, log = sim(MY + ['TOOLS'], s)
    case('add: TOOLS has Add files', last_screen(log)[-3:] == ['Search', 'Delete', 'Add files'], last_screen(log))
    case('add frame tools', frame('tools', out) == 0, 'differs')
    code, out, log = sim(MY + ['TOOLS', '3'], s)
    case('add: TOOLS 3 opens it', 'Add files' in last_screen(log)[:1] and 'Waiting for the cable...' in last_screen(log), last_screen(log))
    # the cable in: the OS's USB Flash, then straight back with the new file listed
    s2 = os.path.join(d, 'cable')
    os.makedirs(s2)
    jpg = os.path.join(d, 'cam.jpg')
    from PIL import Image
    Image.new('RGB', (64, 48), (10, 120, 200)).save(jpg)
    code, out, log = sim(MY + ['OK'], s2, SIM_USB=1)
    case('add: cable in already: what to do can be read, EXE starts it', 'USBFLASH' not in log and 'Plugged in. Press EXE to start' in last_screen(log), log[-600:])
    code, out, log = sim(MY + ['OK', 'EXE'], s2, SIM_USB=1, SIM_USB_FILE=jpg + ':Holiday photo.jpg')
    case('add: ... EXE: Casio\'s USB Flash, no other question', log.count('USBFLASH') == 1 and 'Select Connection' not in log, log[-600:])
    sc = last_screen(log)
    after = sc[len(sc) - sc[::-1].index('My Files'):] if 'My Files' in sc else sc
    case('add: back in My files with the new file', after == ['Holiday photo']
         and os.path.exists(os.path.join(s2, 'My files', 'Holiday photo.jpg')), last_screen(log))
    s3 = os.path.join(d, 'cable3')
    os.makedirs(s3)
    code, out, log = sim(MY + ['OK', 'PAUSE=9000'], s3, SIM_USB_AT=5000)
    case('add: the cable goes in while it waits: starts by itself, once', log.count('USBFLASH') == 1, log[-600:])
    # an OS whose bytes are not known: the steps from HOME
    code, out, log = sim(MY + ['OK'], s, SIM_USB=-1)
    sc = last_screen(log)
    case('add: unknown OS, the steps from HOME', '1. Exit CG100+ (TOOLS on HOME), then' in sc and 'USBFLASH' not in log
         and not any('Waiting' in t for t in sc), sc)
    case('add frame unknown', frame('add_home', out) == 0, 'differs')


with tempfile.TemporaryDirectory(prefix='v101f') as d:
    for f in (list_cases, open_cases, decoder_cases, add_cases):
        sub = os.path.join(d, f.__name__)
        os.makedirs(sub)
        f(sub)
print('passed %d of %d' % (passed, total))
