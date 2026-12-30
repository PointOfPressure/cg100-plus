#!/usr/bin/env python3
"""V103PERF: what makes the screens quick stays quick, and gives what it gave (REPORT-v103perf.md).

blit   the status bars' and icons' drawing (blit.c, only in the calculator's build) puts the pixels a plain loop puts
picture  My files' pictures (cudb.c draw_page) are the ones a loop over their pixels draws
num    a number's text (eval.c ev_num_text) is the text the plain way gives, for millions of numbers
double  the calculator's own x, /, +, - and comparisons of doubles (softdf.S) give libgcc's bits, on the toolchain's simulator of the
       processor (DOUBLES=5000000: that many pairs, eight times over; needs the toolchain)
value  a formula at a point (eval.c ec_quick, plain doubles) is the evaluator's own value to the last bit, or its own error
emu    the main screens in the emulated calculator: ms from a key to the finished picture, ms of work after it, and the pace of a
       held key, against v103perftest.txt: over a tenth worse fails (needs the private emulator)

    tests/v103perftest.py [part ...] [-v]        tests/v103perftest.py --update   (the times from this build)"""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.join(HERE, '../sim/build/sim')
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['blit', 'picture', 'num', 'double', 'value', 'emu']
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok and not V else ': %s' % (why,)))


def compiled(src, *more):
    """the C program, built and run: (exit code, what it said)"""
    with tempfile.TemporaryDirectory() as t:
        if 'num' in src:
            s = open('../src/eval.c', encoding='latin1').read()
            a, b = s.index('#define P10 '), s.index('/* GT4: a value worked out inside the line')
            open(t + '/num_new.inc', 'w', encoding='latin1').write(s[a:b])
        if 'pic' in src:
            s = open('../src/cudb.c', encoding='latin1').read()
            a, b = s.index('static uint16_t *pic_row;'), s.index('static void pic_loop(')
            open(t + '/pic_new.inc', 'w', encoding='latin1').write(s[a:b])
        p = subprocess.run(['gcc', '-O1', '-w', '-fsanitize=undefined', '-fno-sanitize=object-size', '-DM2_HOST', '-I', t, '-o', t + '/a', src, *more, '-lm'], capture_output=True, text=True)
        if p.returncode: return p.returncode, p.stderr[-600:]
        p = subprocess.run([t + '/a'], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr


if 'blit' in PARTS:
    r, o = compiled('v103perf_blit.c', '../src/blit.c')
    check('blit: 60,000 pictures as pixel by pixel', r == 0 and ' 0 wrong' in o and 'runtime' not in o, o)
if 'picture' in PARTS:
    r, o = compiled('v103perf_pic.c')
    check('picture: 6,000 pictures at any scale, as pixel by pixel', r == 0 and ' 0 wrong' in o and 'runtime' not in o, o)
if 'num' in PARTS:
    r, o = compiled('v103perf_num.c')
    check('num: 3,000,000 numbers as the plain way writes them', r == 0 and ' 0 wrong' in o and 'runtime' not in o, o)
B = os.environ.get('CG_TOOLCHAIN') or os.environ.get('CG100_TOOLCHAIN') or os.path.expanduser('~/.local/share/cg100-toolchain')
if 'double' in PARTS and not os.path.exists(B + '/bin/sh-elf-gcc'): print('double: needs the toolchain (tools/get-toolchain.sh), not run')
elif 'double' in PARTS:
    WRAP = ','.join('--wrap=__' + f for f in 'muldf3 divdf3 adddf3 subdf3 eqdf2 nedf2 ltdf2 ledf2 gtdf2 gedf2'.split())
    each = int(os.environ.get('DOUBLES', '100000'))
    with tempfile.TemporaryDirectory() as t:
        run = []
        for s in range(8):
            c = subprocess.run([B + '/bin/sh-elf-gcc', '-m4-nofpu', '-mb', '-O2', '-fno-lto', '-nostdlib', '-DROUNDS=%d' % each, '-DSEED=%d' % (s + 1),
                                '-Wl,-e,_start,-Ttext=0x10000,' + WRAP, '-o', '%s/%d' % (t, s), 'v103perf_softdf.c', '../src/softdf.S', '-lgcc'], capture_output=True, text=True)
            run.append(c if c.returncode else subprocess.Popen(['nice', B + '/bin/sh-elf-run', '%s/%d' % (t, s)], stdout=subprocess.PIPE, text=True))
        for s, p in enumerate(run):
            o = p.stderr if isinstance(p, subprocess.CompletedProcess) else p.communicate()[0]
            check('double: %d pairs, seed %d, as libgcc to the last bit' % (each, s + 1), ' 0 wrong' in o and p.returncode == 0, o[-900:])
if 'value' in PARTS:
    EXTRA = '''x^2-3 sin(x) 2x+1 x^3-4x (x)^2/4 e^x ln(x) log10(x) abs(x-1) root(3,x) x^(1/3) x^(-1) x^A A^x A/x x/A 2^x (-8)^x x^x sqrt(x)
sqrt(A)+pi pi/3+x 1/3+1/6 sin(pi/6)+x tan(x) cos(2x) asin(x) sinh(x) logab(2,x) (x)-(x) -x^2 x*0 0*x 0/x x/0 1/(x-1) 1/(pi-pi) x^0 0^x
(1/3)^x sqrt(2)*sqrt(8) sqrt(2)x (1+sqrt(2))/(x) 10^(x) 10^(10^x) Int(x) Frac(x) Intg(x) Rnd(x) RndFix(x,2) GCD(x,3) sec(x) cot(x)
mixed(1,2,x) cube(x) 3.5x .5x+A theta+x ln(A) sqrt(A)*x A-A A^2+x^2 sin(A)*x tan(A) abs(A)*x'''.split()
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env['SIM_APP'] = 'os'
    lines = [l for l in open('opt1_exprs.txt', encoding='latin1').read().split('\n') if l] + EXTRA
    text = ('\n'.join(lines) + '\n').encode('latin1')
    a, b = [subprocess.run([SIM, '--value', 'all'], input=text, env=dict(env, **e), capture_output=True).stdout.split(b'\n') for e in ({}, {'SIM_NOEVCACHE': '1'})]
    bad = [(lines[i // 320], a[i], b[i]) for i in range(min(len(a), len(b))) if a[i] != b[i]]
    check('value: %d lines at 40 points in 8 settings, to the last bit' % len(lines), len(a) == len(b) > 320 * len(lines) and not bad, (len(a), len(b), len(bad), bad[:3]))
if 'emu' in PARTS:
    import v103perfemu
    if not v103perfemu.A.missing():
        v103perfemu.build()
        there, gone = v103perfemu.bar_gone()
        check('emu: Trace to a curve whose key points take long: a loading bar', there, 'none seen')
        check('emu: ... that goes when they are there, with nothing drawn after it', gone, 'it stayed')
    for name, ok, why in v103perfemu.compare('--update' in sys.argv): check(name, ok, why)
print('v103perftest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
