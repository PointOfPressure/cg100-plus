#!/usr/bin/env python3
"""v1mergetest: the v1merge branch (REPORT-v1merge.md): v1small and v1pwr merged into main after v1imp.

  base   baseline.txt keeps every suite main (52fb370c), v1small (0813118c) and v1pwr (d583ad25) had,
         each at the highest of their numbers, except the removed suite (examtest) and main's counts:
         ez3test 24, v1smalltest 47.
  tree   the three tips are in this branch's history; no conflict marker in any tracked file.
  src    each conflict kept one copy of what both sides wrote: popup_message / popup_message3 call
         a non-NULL behind() once; x_formula.c's First terms row guarded once in name_w and in
         draw_form_with; calc.c's marker() has both guards (v1small's row clamp, nb1's screen
         bounds); boot.c is boot3's (no boot_frame) with v1pwr's row hooks.
  both   one build has both sides' screens, from HOME: Equation > Polynomial says the repeated
         root in words (v1small), System > CG100+ shows Power-off Effect = CG100+ and opens its
         three-choice list (v1pwr).

    tests/v1mergetest.py [word ...]       only the checks whose name has a word
    tests/v1mergetest.py --previews        also PNGs of the daily screens and both sides' screens in docs/shots/v1merge/
"""
import os, re, subprocess, sys
import scratch
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('V1MERGE_SIM', '../sim/build/sim')
words = [a for a in sys.argv[1:] if not a.startswith('-')]
passed = total = 0

def check(name, ok, what):
    global passed, total
    if words and not any(w in name for w in words): return
    total += 1
    passed += bool(ok)
    print('%s %-34s %s' % ('ok  ' if ok else 'FAIL', name, what))

def git(*a):
    p = subprocess.run(['git'] + list(a), capture_output=True, text=True)
    return p.returncode, p.stdout

def baseline(text):
    out = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) == 3: out[p[0]] = (int(p[1]), int(p[2]))
    return out

# --- base / tree -------------------------------------------------------------------------------
TIPS = {'main': '52fb370c', 'v1small': '0813118c', 'v1pwr': 'd583ad25'}
REMOVED = {'examtest': None, 'ez3test': 24, 'v1smalltest': 47}
here = baseline(open('baseline.txt').read())
theirs = {}
# (by the time they were written: the published history has the same commits under other names)
AT = {'main': '1797467928', 'v1small': '1797459957', 'v1pwr': '1797466361'}
by_time = {t: h for h, t in (l.split() for l in git('log', '--format=%H %at', 'HEAD')[1].splitlines())}
for name, sha in TIPS.items():
    tip = by_time.get(AT[name])
    check('tree-has-' + name, tip is not None, '%s (%s) is in this branch' % (name, sha))
    rc, txt = git('show', (tip or sha) + ':cgos/tests/baseline.txt')
    for k, v in baseline(txt).items():
        theirs.setdefault(k, []).append((name, v))
for k in sorted(theirs):
    best = max(v for _, v in theirs[k])
    if k in REMOVED:
        want = REMOVED[k]
        ok = (k not in here) if want is None else (k in here and here[k][0] >= want and here[k][1] >= want)
        check('base-' + k, ok, 'removed suite / main count: %s' % ('gone' if want is None else 'at least %d (now %s)' % (want, here.get(k))))
    else:
        check('base-' + k, k in here and here[k][0] >= best[0] and here[k][1] >= best[1],
              'at least %d of %d (%s), now %s' % (best[0], best[1], ', '.join(n for n, v in theirs[k] if v == best), here.get(k)))
check('base-v1mergetest', 'v1mergetest' in here, 'this suite is in baseline.txt (run.sh runs it)')
rc, out = git('grep', '-nE', '^(<<<<<<< |>>>>>>> |=======$)', 'HEAD', '--', '../..', ':!*.png', ':!*.bin', ':!*.md')
check('tree-no-conflict-markers', out.strip() == '', out.strip()[:200] or 'none')

# --- src ---------------------------------------------------------------------------------------
def body(src, head):
    i = src.find(head)
    if i < 0: return ''
    j = src.find('\n}\n', i)
    return src[i:j]
popup = open('../src/popup.c').read()
b = body(popup, 'static void message(char')         # (both are one line round it)
for fn in ('void popup_message(', 'void popup_message3('):
    check('src-' + fn[5:-1], b.count('behind();') == b.count('if(behind) behind();') == 2     # (the second: V200ANIM's green disc)
          and re.search(re.escape(fn) + r'[^\n]*\{ message\(', popup) is not None,
          '%s: each behind() guarded (NULL: over the screen as it is)' % fn[5:-1])
xf = open('../src/x_formula.c').read()
b = body(xf, 'static int name_w(int i)')
check('src-name_w', b.count('if(i < 0)') == 1, 'name_w: the First terms row (i -1) once')
check('src-draw_form_with', xf.count('if(i >= 0 && (form->f == ap_f || form->f == gp_f)') == 1, 'draw_form_with: cs[i] not read at i -1, once')
calc = open('../src/calc.c').read()
b = body(calc, 'static void marker(int x')
check('src-marker', 'if(lo < 0) lo = 0;' in b and 'FR_Y + yy >= 0 && FR_Y + yy < DHEIGHT' in b,
      "marker(): v1small's row clamp and nb1's screen bounds")
boot = open('../src/boot.c').read()
check('src-boot', 'int boot_frame(' not in boot and 'BOOT_ROW' in boot and 'void boot_still(' in boot,
      "boot.c: boot3's renderer (no boot_frame) with v1pwr's row hooks")

# --- both: the two sides' screens in one build ---------------------------------------------------
def sim(keys, **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_LOWER', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL',
              'SIM_OSHOOK', 'SIM_ADVANCED', 'SIM_BATT'):
        e.pop(k, None)
    e.update({'SIM_APP': 'os', 'SIM_TEXTLOG': '1', 'SIM_MATHLOG': '1'})
    e.update({k: str(v) for k, v in env.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    err = p.stderr.decode('latin-1')
    return p.returncode, err[err.rfind('\nKEY '):] if '\nKEY ' in err else err

def texts(s):
    return [(int(x), int(y), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', s, re.M)]

if not words or any(w in 'both-poly both-power-off both-vanilla' for w in words):
    rc, s = sim('HOME 2 DOWN OK OK 1 EXE MINUS 4 EXE 4 EXE EXE')       # x^2-4x+4
    m = re.findall(r'^MATH -?\d+ -?\d+ (\\x90=.*)$', s, re.M)
    t = re.findall(r'^TEXT -?\d+ -?\d+ \(repeated, \\xa9(\d)\)$', s, re.M)
    check('both-poly', rc == 0 and m and m[-1] == '\\x90=2' and t and t[-1] == '2',
          'Equation > Polynomial x^2-4x+4: "x=2 (repeated, x2)" (v1small) [%s %s]' % (m[-1:] , t[-1:]))
    rc, s = sim('HOME 2 DOWN OK OK 1 EXE MINUS 4 EXE 4 EXE EXE', SIM_VANILLA=1)
    check('both-vanilla', rc == 0 and '(repeated' not in s, "the same with the extras off: Casio's screen, no line")
    rc, s = sim('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN')
    tx = texts(s)
    row = [y for x, y, w in tx if w == 'Power-off']
    val = [(x, w) for x, y, w in tx if row and row[-1] <= y < row[-1] + 24 and x > 200]     # (the value's font sits lower)
    rc2, s2 = sim('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK OK')
    names = [w for x, y, w in texts(s2)]
    i = names.index('Power-off Style:') if 'Power-off Style:' in names else -1
    check('both-power-off', rc == 0 and val and val[-1][1] == 'CG100+' and i >= 0 and names[i + 1:i + 4] == ['CG100+', 'Your Screen', 'Your Own File'],
          'System > CG100+ > Power-off = CG100+, its Style lists CG100+ / Your Screen / Your Own File ... (v1pwr, V200ANIM) [%s %s]' % (val[-1:], names[i + 1:i + 4] if i >= 0 else None))

# --- previews: python3 tests/v1mergetest.py --previews -> docs/shots/v1merge/ ---------------------------
if '--previews' in sys.argv:
    import tempfile, shutil
    from PIL import Image
    dst = os.path.join('..', '..', 'docs', 'shots', 'v1merge')
    os.makedirs(dst, exist_ok=True)
    def ppm(b):
        parts = b.split(b'\n', 3)
        w, h = map(int, parts[1].split())
        return Image.frombytes('RGB', (w, h), parts[3][:w * h * 3])
    def shot(keys, **env):
        e = dict(os.environ)
        for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_LOWER', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_TEXTLOG', 'SIM_MATHLOG'):
            e.pop(k, None)
        e.update({'SIM_APP': 'os'}); e.update({k: str(v) for k, v in env.items()})
        p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
        return ppm(p.stdout)
    def frames(keys, **env):
        d = tempfile.mkdtemp(prefix='v1merge')
        e = dict(os.environ)
        for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_LOWER', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_TEXTLOG', 'SIM_MATHLOG'):
            e.pop(k, None)
        e.update({'SIM_APP': 'os', 'SIM_FRAMEDIR': d}); e.update({k: str(v) for k, v in env.items()})
        p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
        ims = [Image.open(os.path.join(d, f)).convert('RGB') for f in sorted(os.listdir(d)) if f.endswith('.ppm')]
        shutil.rmtree(d)
        return ims, ppm(p.stdout)
    def sheet(ims, cols, name):
        W1, H1 = max(i.width for i in ims), max(i.height for i in ims)
        S = Image.new('RGB', (cols * (W1 + 8) - 8, ((len(ims) + cols - 1) // cols) * (H1 + 8) - 8), (128, 128, 128))
        for k, i in enumerate(ims): S.paste(i, ((k % cols) * (W1 + 8), (k // cols) * (H1 + 8)))
        S.save(os.path.join(dst, name))
    big = lambda im: im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    big(shot('')).save(os.path.join(dst, 'home.png'))
    ims, last = frames('', SIM_POWERON='1')
    sheet(ims + [last], len(ims) + 1, 'startup-poweron.png')
    for name, env in (('poweroff-sequence.png', {}), ('poweroff-sequence-fullscreen.png', {'SIM_FULL': '1', 'SIM_APP': 'db'})):
        ims, last = frames('SHIFT AC ON', **env)
        sheet([ims[k] for k in sorted({0, 18, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 59, 60}) if k < len(ims)] + [last], 5, name)
    big(shot('HOME 2 DOWN OK OK 1 EXE MINUS 4 EXE 4 EXE EXE')).save(os.path.join(dst, 'poly-repeated-root.png'))
    big(shot('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN')).save(os.path.join(dst, 'power-off-effect-row.png'))
    big(shot('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK')).save(os.path.join(dst, 'power-off-effect-list.png'))
    print('v1mergetest: previews in docs/shots/v1merge/')

print('v1mergetest passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
