#!/usr/bin/env python3
"""V1INST: My files made by the Casio Unlocked installer (REPORT-v1inst.md).

The installer (cg100-installer branch v1, src/cudb.rs) converts people's own files on the PC into the
CUDB form docs/cudb.md describes, with no Python and no pdftoppm. This suite runs its command line
(casio-unlocked cudb DIR FILE...) on notes, a formula sheet, a table, pictures, a PDF and bad files,
then:
  1. tools/cudb.py check (the reference) passes, and the bytes match the reference writer where they
     must (an unscaled picture byte for byte; text as UTF-8 with LF);
  2. a second run merges into the same folder, a third (the same files) copies nothing, and the
     reference writer can add to the folder the installer made;
  3. the sim opens each file in Database > My files, against CG100+'s own frames
     (tests/v1inst_ref/; --update rewrites them). The note's dash, curly quotes and ellipsis
     (Notepad's Windows-1252, as UTF-8 from the installer) are drawn as - " ... ' (cudb_parse.c), not ?.

The installer binary (1.0.0 or later, which has the cudb command): $CU_INSTALLER, else
~/dev/cg100-installer-v1/target/{linux-z/,}release/casio-unlocked, else ~/dev/cg100-installer/target/linux-z/release/
(tools/make-dist.sh and refresh-installer.sh build there).
    python3 tests/v1insttest.py [-v] [--update]"""
import os
import scratch
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
OWN = os.path.join(HERE, 'v1inst_ref')
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import cudb                                      # noqa: E402
VERB = '-v' in sys.argv
UPDATE = '--update' in sys.argv
passed = total = 0


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:400]))


def installer():
    home = os.path.expanduser('~')
    for p in [os.environ.get('CU_INSTALLER', ''),
              home + '/dev/cg100-installer-v1/target/linux-z/release/casio-unlocked',
              home + '/dev/cg100-installer-v1/target/release/casio-unlocked',
              home + '/dev/cg100-installer/target/linux-z/release/casio-unlocked']:
        if p and os.access(p, os.X_OK):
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


def save_png(out, path):
    from PIL import Image
    w, h, data = ppm(out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.frombytes('RGB', (w, h), data).save(path)


def sim(keys, store):
    env = dict(os.environ, SIM_APP='os', SIM_RAD='1', SIM_LOWER='0', SIM_STORE=store)
    env.pop('SIM_VANILLA', None)
    r = subprocess.run([SIM] + keys, env=env, capture_output=True, timeout=300)
    return r.returncode, r.stdout


def tiny_pdf():
    """two pages drawn with vector shapes and Helvetica (one of PDF's 14 standard fonts)"""
    s1 = (b'0.1 0.3 0.8 rg 36 700 540 40 re f\nBT /F1 28 Tf 0 0 0 rg 50 640 Td (Mechanics formulae) Tj ET\n'
          b'BT /F1 20 Tf 50 590 Td (v = u + at) Tj 0 -40 Td (s = ut + at^2/2) Tj 0 -40 Td (v^2 = u^2 + 2as) Tj ET\n'
          b'1 0 0 RG 4 w 50 400 m 560 400 l S\n')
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
    from PIL import Image, ImageDraw
    os.makedirs(src, exist_ok=True)
    # Notepad on a UK PC: Windows-1252, CRLF
    open(src + '/Revision notes.txt', 'wb').write(
        'Revision notes\r\nCosts \xa35 \x96 caf\xe9.\r\nLearn the \x93trig identities\x94 first\x85 it\x92s worth it.\r\n'.encode('latin-1'))
    open(src + '/Formulae.md', 'w').write('# Kinematics\nConstant acceleration:\n$$v=u+a*t$$\n$$s=u*t+1/2*a*t^2$$\n'
                                          'Momentum $p=m*v$.\n')
    open(src + '/Results.csv', 'w').write('Name,Mark\nAmy,54\nBen,61\n"Cole, J",47\n')
    im = Image.new('RGBA', (320, 180), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse([20, 10, 180, 170], fill=(200, 30, 30, 255))
    dr.rectangle([200, 40, 300, 140], fill=(30, 90, 200, 160))
    im.save(src + '/Logo.png')
    big = Image.new('RGB', (2400, 1800), (250, 250, 240))
    db = ImageDraw.Draw(big)
    for i in range(0, 2400, 60):
        db.line([(i, 0), (2400 - i, 1800)], fill=(i % 255, 120, 255 - i % 255), width=6)
    big.save(src + '/Photo.jpg', quality=85)
    open(src + '/Mechanics.pdf', 'wb').write(tiny_pdf())
    open(src + '/song.mp3', 'wb').write(b'ID3\x03')
    open(src + '/broken.pdf', 'wb').write(b'%PDF-1.4\nnot a pdf at all')
    open(src + '/empty.txt', 'wb').write(b'')
    open(src + '/Later.md', 'w').write('# Added later\nA second run adds to the same folder.\n')


MY = ['CATALOG', '7', 'MINUS', 'OK']             # HOME: "my" in the search
OWN_CASES = {                                   # order in the list: the order given to the installer
    'inst_list': MY,
    'inst_note': MY + ['OK'],
    'inst_sheet': MY + ['DOWN', 'OK'],
    'inst_table': MY + ['DOWN', 'DOWN', 'OK'],
    'inst_logo': MY + ['DOWN', 'DOWN', 'DOWN', 'OK'],
    'inst_photo': MY + ['DOWN', 'DOWN', 'DOWN', 'DOWN', 'OK'],
    'inst_pdf': MY + ['DOWN', 'DOWN', 'DOWN', 'DOWN', 'DOWN', 'OK'],
    'inst_pdf_zoom': MY + ['DOWN', 'DOWN', 'DOWN', 'DOWN', 'DOWN', 'OK', 'PLUS'],
    'inst_pdf_page2': MY + ['DOWN', 'DOWN', 'DOWN', 'DOWN', 'DOWN', 'OK', 'NEXTTAB'],
    'inst_merged_list': MY + ['UP'],
}


def main():
    exe = installer()
    case('installer binary found', exe is not None, 'set CU_INSTALLER or build cg100-installer-v1')
    if not exe:
        return
    v = subprocess.run([exe, 'version'], capture_output=True, text=True).stdout.strip()
    case('installer is 1.0.0 or later', re.match(r'casio-unlocked ([1-9]\d*)\.', v) is not None, v)
    d = tempfile.mkdtemp(prefix='v1inst')
    try:
        src, drive = d + '/src', d + '/drive'
        sources(src)
        order = ['Revision notes.txt', 'Formulae.md', 'Results.csv', 'Logo.png', 'Photo.jpg', 'Mechanics.pdf',
                 'song.mp3', 'broken.pdf', 'empty.txt']
        r = subprocess.run([exe, 'cudb', drive] + [src + '/' + f for f in order], capture_output=True, text=True,
                           timeout=300)
        lines = r.stdout.splitlines()
        case('cudb: exit 1 (some files not added)', r.returncode == 1, r.returncode)
        refused = [l for l in lines if ': not added: ' in l]
        case('cudb: the 3 bad files refused, each with a reason',
             len(refused) == 3 and all(l.split(': not added: ')[1] for l in refused), refused)
        case('cudb: copied 6', any(l.startswith('copied 6 to ') for l in lines), lines[-1:])
        c = drive + '/CUDB'
        bad = cudb.check(c)
        case('tools/cudb.py check: no problem', bad == [], bad)
        idx = open(c + '/INDEX.TXT', encoding='utf-8').read()
        want = ('CUDB 1\nnote\tREVISION.TXT\tRevision notes\nsheet\tFORMULAE.MD\tFormulae\ntable\tRESULTS.CSV\tResults\n'
                'image\tLOGO.CUI\tLogo\nimage\tPHOTO.CUI\tPhoto\npdf\tMECHANIC.CUI\tMechanics\n')
        case('index: 6 entries, the order given, 8.3 names, titles from the names', idx == want, idx)
        note = open(c + '/REVISION.TXT', 'rb').read()
        case('note: Windows-1252 to UTF-8, CRLF to LF',
             note == 'Revision notes\nCosts £5 – café.\nLearn the “trig identities” first… it’s worth it.\n'.encode(), note)
        case('sheet and table: the text as it was',
             open(c + '/FORMULAE.MD', 'rb').read() == open(src + '/Formulae.md', 'rb').read()
             and open(c + '/RESULTS.CSV', 'rb').read() == open(src + '/Results.csv', 'rb').read())
        # the picture is small, so not scaled: the same bytes as the reference writer (alpha on white first)
        from PIL import Image
        logo = Image.open(src + '/Logo.png').convert('RGBA')
        flat = Image.new('RGB', logo.size, 'white')
        flat.paste(logo, mask=logo.split()[3])
        ref = cudb.make_cui([flat])
        got = open(c + '/LOGO.CUI', 'rb').read()
        # rounding of half-transparent pixels may differ by one level before RGB565: compare decoded pixels
        im, _ = cudb.decode_page(got, 0)
        im2, _ = cudb.decode_page(ref, 0)
        diff = sum(1 for a, b in zip(im.tobytes(), im2.tobytes()) if abs(a - b) > 8)
        case('picture, not scaled: 320 x 180, the same pixels as the reference writer (RGB565)',
             im.size == (320, 180) and diff == 0, '%s, %d values differ' % (im.size, diff))
        opaque = Image.new('RGB', (100, 60), (12, 200, 99))
        opaque.save(src + '/Opaque.png')
        r2 = subprocess.run([exe, 'cudb', d + '/drive2', src + '/Opaque.png'], capture_output=True, text=True)
        case('opaque picture: byte for byte what tools/cudb.py writes',
             open(d + '/drive2/CUDB/OPAQUE.CUI', 'rb').read() == cudb.make_cui([opaque]), r2.stdout)
        ph, n = cudb.decode_page(open(c + '/PHOTO.CUI', 'rb').read(), 0)
        case('photo 2400 x 1800: fitted to 864 x 648', ph.size == (864, 648) and n == 1, ph.size)
        pdf = open(c + '/MECHANIC.CUI', 'rb').read()
        p1, n = cudb.decode_page(pdf, 0)
        p2, _ = cudb.decode_page(pdf, 1)
        dark = sum(1 for px in p1.crop((60, 140, 500, 300)).getdata() if sum(px) < 150)
        case('PDF: 2 pages, 768 x 993, text drawn (Helvetica)', n == 2 and p1.size == (768, 993) and p2.size == (768, 993)
             and dark > 500, '%d pages %s, %d dark pixels' % (n, p1.size, dark))
        blue = p1.getpixel((300, 80))
        case('PDF: the blue bar where the page puts it', blue[2] > 150 and blue[0] < 60, blue)

        # 2. merge
        r = subprocess.run([exe, 'cudb', drive, src + '/Later.md'], capture_output=True, text=True)
        idx2 = open(c + '/INDEX.TXT', encoding='utf-8').read()
        case('second run: one more entry, the rest line for line', r.returncode == 0
             and idx2 == want + 'note\tLATER.MD\tLater\n', idx2)
        snap = {f: open(c + '/' + f, 'rb').read() for f in os.listdir(c)}
        r = subprocess.run([exe, 'cudb', drive] + [src + '/' + f for f in order[:6]], capture_output=True, text=True)
        case('the same files again: copied 0, nothing changed', 'copied 0 to' in r.stdout
             and snap == {f: open(c + '/' + f, 'rb').read() for f in os.listdir(c)}, r.stdout[-200:])
        cudb.add(c, 'note', src + '/Later.md', 'From the reference writer')
        case('reference writer adds to the installer\'s folder (LATER1.MD), check passes',
             'note\tLATER1.MD\tFrom the reference writer' in open(c + '/INDEX.TXT', encoding='utf-8').read()
             and cudb.check(c) == [], open(c + '/INDEX.TXT').read())
        r = subprocess.run([exe, 'cudb', drive, src + '/Results.csv'], capture_output=True, text=True)
        case('the installer reads that index back: Results is already there', 'copied 0 to' in r.stdout, r.stdout)

        # 3. the calculator side
        names = sorted(OWN_CASES)

        def one(n):
            s = os.path.join(d, 'sim-' + n)
            shutil.copytree(drive, s)
            code, out = sim(OWN_CASES[n], s)
            png = os.path.join(OWN, n + '.png')
            if UPDATE and code == 0:
                save_png(out, png)
            return n, code, far(out, png)
        with ThreadPoolExecutor(8) as ex:
            for n, code, dd in ex.map(one, names):
                case('sim ' + n, code == 0 and dd == 0, 'exit %d, %d pixels differ' % (code, dd))
    finally:
        shutil.rmtree(d)


main()
print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
