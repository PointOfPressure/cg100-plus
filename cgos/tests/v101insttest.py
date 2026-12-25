#!/usr/bin/env python3
r"""V101INST: Add files in the Casio Unlocked installer puts people's files in CG100+'s My files
(REPORT-v101inst.md; installer branch v101inst, src/myfiles.rs).

CG100+ 1.0.3 reads its own "My files" folder (v101files), so the installer copies files there as they
are and converts only what the calculator can't read: PDFs (to .cui), pictures far bigger than the
screen (made 768 x 432 at most), pictures it can't decode (progressive JPEG, GIF), Windows text (to
UTF-8). For a CG100+ from before 1.0.3 it still writes \CUDB\ with INDEX.TXT. It tells them apart by
the marker "CU-MYFILES 1" (cgos/src/cudb.c cudb_caps), which every build must keep.
  1. the marker is in cudb.c and in both calculator builds (CGOS.g3a, CGOS-cmtest.g3a);
  2. the installer's command line (casio-unlocked myfiles DIR FILE..., what Add files does) on a drive
     with no CG100+, with this CG100+ (both builds) and with an older one;
  3. what it wrote: names, bytes kept, pictures made smaller and stood up, nothing twice;
  4. the sim lists and opens every file from HOME > Database > My files, against CG100+'s own frames
     (tests/v101inst_ref/; --update rewrites them), and the old form too.
The installer binary (one with the myfiles command): $CU_INSTALLER, else the v1 or v101inst trees'
target/{linux-z/,}release/casio-unlocked, else /dev/shm/v101inst-target/release/casio-unlocked.
    python3 tests/v101insttest.py [-v] [--update]"""
import os
import scratch
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CGOS = os.path.join(HERE, '..')
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
OWN = os.path.join(HERE, 'v101inst_ref')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import cudb                                      # noqa: E402
VERB = '-v' in sys.argv
UPDATE = '--update' in sys.argv
passed = total = 0
MY = ['SQRT', 'DOWN', 'DOWN', 'OK']             # HOME > Database > My files
MARK = b'CU-MYFILES 1'


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:500]))


def installer():
    home = os.path.expanduser('~')
    for p in [os.environ.get('CU_INSTALLER', ''),
              home + '/dev/cg100-installer-v1/target/linux-z/release/casio-unlocked',
              home + '/dev/cg100-installer-v1/target/release/casio-unlocked',
              home + '/dev/cg100-installer-v101inst/target/linux-z/release/casio-unlocked',
              home + '/dev/cg100-installer-v101inst/target/release/casio-unlocked',
              '/dev/shm/v101inst-target/release/casio-unlocked']:
        if p and os.access(p, os.X_OK):
            r = subprocess.run([p, 'myfiles'], capture_output=True, text=True)
            if 'myfiles DIR FILE' in r.stdout + r.stderr:
                return p
    return None


def ppm(b):
    m = re.match(rb'P6\n(\d+) (\d+)\n255\n', b)
    return (int(m.group(1)), int(m.group(2)), b[m.end():]) if m else (0, 0, b'')


def far(out, png):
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


def frame(name, out):
    png = os.path.join(OWN, name + '.png')
    if UPDATE:
        from PIL import Image
        w, h, data = ppm(out)
        os.makedirs(OWN, exist_ok=True)
        Image.frombytes('RGB', (w, h), data).save(png, optimize=True)
    return far(out, png)


def sim(keys, store):
    e = dict(os.environ, SIM_APP='os', SIM_RAD='1', SIM_LOWER='0', SIM_TEXTLOG='1', SIM_STORE=store)
    e.pop('SIM_VANILLA', None)                  # My files is CG100+'s own (+ on)
    r = subprocess.run([SIM] + keys, env=e, capture_output=True, timeout=300)
    return r.returncode, r.stdout, r.stderr.decode('latin-1')


def last_screen(log):
    lines = log.splitlines()
    i = max([k for k, l in enumerate(lines) if l.startswith('KEY')] or [0])
    t = [l.split(' ', 3)[3] for l in lines[i:] if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    return [x for x in t if x != 'Type a word to search']           # (V200NOTEFIND: on the title's line)


def tiny_pdf():
    """two pages: a blue bar and Helvetica text, then a green box"""
    s1 = (b'0.1 0.3 0.8 rg 36 700 540 40 re f\nBT /F1 28 Tf 0 0 0 rg 50 640 Td (Mechanics formulae) Tj ET\n'
          b'BT /F1 20 Tf 50 590 Td (v = u + at) Tj 0 -40 Td (s = ut + at^2/2) Tj ET\n')
    s2 = b'0 0.6 0 rg 100 300 400 300 re f\nBT /F1 36 Tf 0 0 0 rg 120 200 Td (Page two) Tj ET\n'
    objs = [b'<< /Type /Catalog /Pages 2 0 R >>',
            b'<< /Type /Pages /Kids [3 0 R 5 0 R] /Count 2 >>',
            b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 7 0 R >> >> >>',
            b'<< /Length %d >>\nstream\n' % len(s1) + s1 + b'\nendstream',
            b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 6 0 R /Resources << /Font << /F1 7 0 R >> >> >>',
            b'<< /Length %d >>\nstream\n' % len(s2) + s2 + b'\nendstream',
            b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    out = bytearray(b'%PDF-1.4\n')
    at = []
    for i, o in enumerate(objs):
        at.append(len(out))
        out += b'%d 0 obj\n' % (i + 1) + o + b'\nendobj\n'
    x = len(out)
    out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1)
    for a in at:
        out += b'%010d 00000 n \n' % a
    out += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, x)
    return bytes(out)


def sources(src):
    """what a student drops on the window: as their computer and phone name and save them"""
    from PIL import Image, ImageDraw
    os.makedirs(src, exist_ok=True)
    open(src + '/Revision notes.txt', 'wb').write(b'# Trig\r\nsin^2 x + cos^2 x = 1\r\nLearn it first.\r\n')
    # Notepad on a UK PC: Windows-1252
    open(src + '/Windows notes.txt', 'wb').write('Costs \xa35 \x96 caf\xe9.\r\n'.encode('latin-1'))
    open(src + '/Kinematics.md', 'w').write('# Kinematics\nConstant acceleration:\n$$v=u+a*t$$\nMomentum $p=m*v$.\n')
    open(src + '/Results 2025.csv', 'w').write('Name,Mark\nAmy,54\nBen,61\n"Cole, J",47\n')
    im = Image.new('RGB', (480, 270), (250, 250, 245))
    dr = ImageDraw.Draw(im)
    dr.ellipse([40, 20, 270, 250], outline=(30, 60, 160), width=6)
    dr.line([(155, 20), (40, 135), (270, 135)], fill=(200, 40, 40), width=5)
    im.save(src + '/Circle theorems.png')
    im.save(src + '/Graph: y=x^2.png')          # a name Windows wouldn't take: the calculator gets "Graph- y=x^2"
    # a phone photo: 4032 x 3024 stored on its side, EXIF says turn 90 (red was the top)
    ph = Image.new('RGB', (4032, 3024), (220, 30, 30))
    ImageDraw.Draw(ph).rectangle([2016, 0, 4032, 3024], fill=(30, 30, 220))
    ex = Image.Exif()
    ex[0x0112] = 6
    ph.save(src + '/IMG_2041.jpg', quality=80, exif=ex.tobytes())
    sc = Image.new('RGB', (600, 400), (240, 240, 230))
    ImageDraw.Draw(sc).rectangle([50, 50, 550, 120], fill=(20, 120, 60))
    sc.save(src + '/Old scan.jpg', quality=85, progressive=True)
    g = Image.new('P', (120, 80))
    g.putpalette([255, 255, 255, 200, 0, 0] + [0] * 762)
    ImageDraw.Draw(g).rectangle([20, 20, 100, 60], fill=1)
    g.save(src + '/Sketch.gif')
    open(src + '/Mechanics.pdf', 'wb').write(tiny_pdf())
    open(src + '/song.mp3', 'wb').write(b'ID3\x03')


ORDER = ['Revision notes.txt', 'Windows notes.txt', 'Kinematics.md', 'Results 2025.csv', 'Circle theorems.png',
         'Graph: y=x^2.png', 'IMG_2041.jpg', 'Old scan.jpg', 'Sketch.gif', 'Mechanics.pdf', 'song.mp3']
NAMES = ['Circle theorems.png', 'Graph- y=x^2.png', 'IMG_2041.jpg', 'Kinematics.md', 'Mechanics.cui', 'Old scan.jpg',
         'Results 2025.csv', 'Revision notes.txt', 'Sketch.png', 'Windows notes.txt']
# the list on the calculator: titles from the names, A to Z
TITLES = [n.rsplit('.', 1)[0] for n in NAMES]
# opened from the list: (words on screen, frame to compare or None)
OPEN = {
    0: (['Circle theorems'], 'open_png'),
    2: (['IMG_2041'], 'open_photo'),
    3: (['Kinematics', 'Constant acceleration:'], 'open_sheet'),
    4: (['Mechanics'], 'open_pdf'),
    5: (['Old scan'], 'open_progressive'),
    6: (['Results 2025', 'Name', 'Mark', 'Amy'], None),
    7: (['Revision notes', 'Trig', 'Learn it first.'], None),
    8: (['Sketch'], None),
    9: (['Windows notes', 'Costs'], 'open_windows_note'),
}
BAD = ["Can't open", 'damaged', 'PDFs need', 'rename', 'convert it', 'File missing', 'newer CG100+']


def run(exe, drive, files):
    r = subprocess.run([exe, 'myfiles', drive] + files, capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout.splitlines()


def main():
    from PIL import Image
    src_c = open(os.path.join(CGOS, 'src', 'cudb.c')).read()
    case('marker: cudb.c keeps "CU-MYFILES 1" and a use of it', '"CU-MYFILES 1"' in src_c and 'cudb_caps))' in src_c)
    builds = {}
    for b in ('CGOS.g3a', 'CGOS-cmtest.g3a'):
        p = os.path.join(CGOS, b)
        builds[b] = open(p, 'rb').read() if os.path.exists(p) else b''
        case('marker: in the %s build' % b, MARK in builds[b], 'missing (build it: ./build.sh cgos, tools/build-codemap-test.sh)')
    exe = installer()
    case('installer binary with the myfiles command found', exe is not None, 'set CU_INSTALLER or build cg100-installer v101inst')
    if not exe:
        return
    d = tempfile.mkdtemp(prefix='v101inst')
    try:
        src, drive = d + '/src', d + '/drive'
        sources(src)
        code, lines = run(exe, drive, [src + '/' + f for f in ORDER])
        case('myfiles: no CG100+ on the drive -> the folder, exit 1 (song.mp3 refused, with why)',
             code == 1 and lines[:1] == ['format: folder'] and any(l.endswith('song.mp3: not added: not a file My files takes: '
                                                                              'notes (.txt, .md), tables (.csv), pictures (.png, .jpg, .bmp) and PDFs')
                                                                   for l in lines), lines)
        case('myfiles: copied 10 to "My files"', any(l.startswith('copied 10 to ') and l.endswith('/My files') for l in lines), lines[-1:])
        m = drive + '/My files'
        got = sorted(os.listdir(m)) if os.path.isdir(m) else []
        case('folder: 10 files under the names a computer gave them (":" to "-", .gif to .png, .pdf to .cui), nothing else',
             got == NAMES and sorted(os.listdir(drive)) == ['My files'], got)
        same = [n for n in ('Revision notes.txt', 'Kinematics.md', 'Results 2025.csv', 'Circle theorems.png')
                if open(m + '/' + n, 'rb').read() == open(src + '/' + n, 'rb').read()]
        case('folder: a note, a sheet, a table and a picture it reads: byte for byte', len(same) == 4, same)
        case('folder: the Windows note made UTF-8', open(m + '/Windows notes.txt', 'rb').read() == 'Costs £5 – café.\r\n'.encode())
        ph = Image.open(m + '/IMG_2041.jpg')
        top, bottom = ph.convert('RGB').getpixel((160, 40)), ph.convert('RGB').getpixel((160, 400))
        case('folder: the 12 MP phone photo made 324 x 432, stood up (red at the top), no EXIF turn left',
             ph.size == (324, 432) and top[0] > 150 and bottom[2] > 150 and ph.getexif().get(0x0112) in (None, 1)
             and os.path.getsize(m + '/IMG_2041.jpg') < 80000, (ph.size, top, bottom, os.path.getsize(m + '/IMG_2041.jpg')))
        sc = Image.open(m + '/Old scan.jpg')
        case('folder: the progressive JPEG made a baseline one, same size', sc.size == (600, 400) and not sc.info.get('progressive')
             and not sc.info.get('progression'), sc.info)
        sk = Image.open(m + '/Sketch.png')
        case('folder: the GIF made a PNG, same size', sk.format == 'PNG' and sk.size == (120, 80), (sk.format, sk.size))
        pdf = open(m + '/Mechanics.cui', 'rb').read()
        p1, n = cudb.decode_page(pdf, 0)
        case('folder: the PDF made Mechanics.cui, 2 pages, 768 wide', n == 2 and p1.size[0] == 768, (n, p1.size))
        snap = {f: open(m + '/' + f, 'rb').read() for f in os.listdir(m)}
        code, lines = run(exe, drive, [src + '/' + f for f in ORDER[:10]])
        case('the same files again: copied 0, nothing changed', code == 0 and 'copied 0 to ' + m in lines
             and snap == {f: open(m + '/' + f, 'rb').read() for f in os.listdir(m)}, lines[-1:])
        open(src + '/changed', 'w')
        os.makedirs(d + '/src2')
        open(d + '/src2/Revision notes.txt', 'w').write('Other notes\n')
        code, lines = run(exe, drive, [d + '/src2/Revision notes.txt'])
        case('a different file of the same name: "Revision notes 2.txt", the first one kept',
             code == 0 and open(m + '/Revision notes 2.txt').read() == 'Other notes\n'
             and open(m + '/Revision notes.txt', 'rb').read() == open(src + '/Revision notes.txt', 'rb').read(), lines)
        os.remove(m + '/Revision notes 2.txt')

        # which CG100+ is on the drive
        for b in builds:
            dr = d + '/with-' + b
            os.makedirs(dr)
            open(dr + '/CGOS.g3a', 'wb').write(builds[b])
            code, lines = run(exe, dr, [src + '/Kinematics.md'])
            case('this CG100+ (%s) on the drive -> the folder' % b, lines[:1] == ['format: folder']
                 and os.path.exists(dr + '/My files/Kinematics.md') and not os.path.exists(dr + '/CUDB'), lines)
        old = d + '/old'
        os.makedirs(old)
        open(old + '/CGOS.g3a', 'wb').write(b'\xaa\xac\xbd\xaf\x90\x88\x9a\x8d a CG100+ from 1.0.2, no marker')
        code, lines = run(exe, old, [src + '/' + f for f in ORDER[:10]])
        case('a CG100+ from before 1.0.3 -> \\CUDB\\ with INDEX.TXT, no "My files" folder', lines[:1] == ['format: cudb']
             and os.path.exists(old + '/CUDB/INDEX.TXT') and not os.path.exists(old + '/My files'), lines)
        case('old form: tools/cudb.py check passes', cudb.check(old + '/CUDB') == [], cudb.check(old + '/CUDB'))
        idx = open(old + '/CUDB/INDEX.TXT', encoding='utf-8').read().splitlines()
        case('old form: 10 entries, titles from the names', len(idx) == 11 and idx[1].split('\t')[2] == 'Revision notes'
             and idx[10].split('\t')[2] == 'Mechanics', idx)

        # the calculator: HOME > Database > My files
        code, out, log = sim(MY, drive)
        sc = last_screen(log)
        case('sim: My files lists them A to Z by their titles', code == 0 and sc[:1] == ['My files']
             and sc[1:] == TITLES[:len(sc) - 1] and len(sc) >= 8, sc)
        case('sim frame list', frame('list', out) == 0, 'differs')
        code, out, log = sim(MY + ['UP'], drive)
        case('sim: the last one, Windows notes (UP wraps)', code == 0 and 'Windows notes' in last_screen(log), last_screen(log))

        def one(i):
            keys = MY + (['UP'] * (len(NAMES) - i) if i > 6 else ['DOWN'] * i) + ['OK']
            s = '%s/sim%d' % (d, i)
            shutil.copytree(drive, s)
            return i, sim(keys, s)
        with ThreadPoolExecutor(8) as ex:
            res = list(ex.map(one, sorted(OPEN)))
        for i, (code, out, log) in res:
            sc = last_screen(log)
            joined = ' '.join(sc)
            want, fr = OPEN[i]
            # a note is drawn word by word
            miss = [w for w in want if w not in sc and w not in ''.join(sc)]
            bad = [w for w in BAD if w in joined]
            case('sim: open %s' % NAMES[i], code == 0 and not miss and not bad, 'missing %s, unwanted %s: %s' % (miss, bad, sc))
            if fr:
                case('sim frame ' + fr, frame(fr, out) == 0, 'differs')
        s = d + '/sim-old'
        shutil.copytree(old, s)
        code, out, log = sim(MY, s)
        sc = last_screen(log)
        case('sim: the old form listed too (the index order)', code == 0 and sc[1:3] == ['Revision notes', 'Windows notes'], sc)
        code, out, log = sim(MY + ['DOWN'] * 6 + ['OK'], s)
        sc = last_screen(log)
        case('sim: the old form opens (the photo, converted for 1.0.2)', code == 0 and 'IMG_2041' in sc
             and not [w for w in BAD if w in ' '.join(sc)], sc)
    finally:
        shutil.rmtree(d)


main()
print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
