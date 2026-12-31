#!/usr/bin/env python3
"""V110MERGE: five 1.1.0 jobs brought into main together (REPORT-v110merge.md). What the merge itself changed:
1. inflate   inflate.c decodes short codes from a table and copies runs at once (the start was past v103power's
             limits once v110implicit's and v110daily's packed images were zlib): the same bytes as zlib for every
             kind of stream, every packed image, and broken streams never write past the buffer
2. source    packed images inflate without the Adler-32 pass (zinflate_packed), the OS's photos keep it;
             mkpacked's zlib images; run.sh's suite timeout; v101tlbtest's emulator runs side by side
3. together  HOME's search (v110search) with v110daily's HOME, Recent and Clipboard (sim, + on)
4. files     v110files' search rows and settings with the rest: CSV and COLOUR found from HOME, Large Text in
             v110daily's popups, Colour-blind Safe in main's implicit graphs, sliders and trace, v110daily's undo
             on an implicit row (sim, + on)
    python3 tests/v110mergetest.py [-v]"""
import os, re, subprocess, sys, tempfile, zlib, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'cgos', 'src')
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:400] if not ok else ''))
def read(*p):
    try: return open(os.path.join(ROOT, *p), errors='replace').read()
    except OSError: return ''

#--- 1. inflate (host) -------------------------------------------------------------------------------------
random.seed(110)
streams = []
def add(raw, lvl, strat=None):
    if strat is None: z = zlib.compress(raw, lvl)
    else:
        c = zlib.compressobj(lvl, zlib.DEFLATED, 15, 9, strat)
        z = c.compress(raw) + c.flush()
    streams.append((raw, z))
for n in range(300):
    k = random.choice([0, 1, 7, 100, 1000, 20000, 70000])
    kind = random.random()
    if kind < 0.3: raw = bytes(random.getrandbits(8) for _ in range(k))
    elif kind < 0.6: raw = bytes(random.choice(b'abc\x00\xff') for _ in range(k))
    else: raw = bytes((i // random.randint(1, 50)) % 7 for i in range(k))
    add(raw, random.choice([0, 1, 6, 9]), random.choice([None, zlib.Z_FIXED, zlib.Z_HUFFMAN_ONLY, zlib.Z_RLE]))
packed = []
pa = read('cgos', 'src', 'packed_assets.c')
for m in re.finditer(r'static uint8_t const (lz_\w+)\[\d*\] = \{([^}]*)\}', pa):
    b = bytes(int(x, 0) for x in m.group(2).split(',') if x.strip())
    if b and b[0] & 0x80:
        clen, rlen = int.from_bytes(b[:4], 'big') & 0x7fffffff, int.from_bytes(b[4:8], 'big')
        packed.append((m.group(1)[3:], zlib.decompress(b[8:8 + clen]), b[8:8 + clen], rlen))
ZSET = ['dist_icons', 'dist_poptail', 'dist_tail', 'eq_icons', 'eq_tabs', 'geom_icons', 'geom_kinds', 'home_sel', 'mem_icons', 'ps_icons', 'ps_tabs', 'recur_tabs', 'sheet_tabs', 'stat_tabs']   # V110MERGE2: + v110learn's three; V110GEOM: + Geometry's two
ZSET = sorted(ZSET + ['bl_a', 'dist_status_full', 'mem_tabs_main', 'mem_tabs_smem', 'sheet_status', 'sys_country_art',
                      'sys_country_art2', 'sys_lang_art'])     # V101GEOM2: + the eight unpacked when first drawn (mkpacked ONE)
# V110CONIC: + the apps' bars and buttons, unpacked after HOME's first frame (mkpacked REST), and HOME's strips
ZSET = sorted(ZSET + ['calc_status', 'calc_status_deg', 'calc_status_gra', 'calc_tabs', 'capt_box', 'dist_execute', 'dist_status', 'dist_status_res',
                      'dist_tabs_results', 'dist_tabs_select', 'dist_tabs_setup', 'bl_z', 'eq_continue', 'eq_execute', 'eq_status_abi',
                      'gt_buttons', 'gt_buttons_draw', 'gt_buttons_table', 'gt_header', 'gt_header_sel', 'gt_lin_icon2', 'gt_lin_pick1',
                      'gt_lin_pick1s', 'gt_lin_pick2', 'gt_lin_pick2s', 'gt_lin_text1', 'gt_lin_text2', 'gt_status_select',
                      'gt_status_trace', 'gt_tabs_func', 'gt_tabs_graph', 'gt_tabs_table', 'home_solve', 'home_u0', 'home_u1', 'home_u2',
                      'recur_execute', 'status_list', 'tabs_mat', 'tabs_vec'])
ZSET = sorted(ZSET + ['xq_icons'])      # V110POLISH: + the pictures of the rows added to Equation's and Distribution's lists
ZSET = sorted(ZSET + ['home_lit'])      # V110FMMECH: + Calculate's lit cell, for HOME's first frame
ZSET = sorted(ZSET + ['home_link', 'link_pics'])      # V200KINFIX: + Link's cell and its screen's pictures
ZSET = sorted(ZSET + ['home_subj'])      # V200SUBJ: + the subjects' icons
ZSET = sorted(ZSET + ['home_cas'])       # V210CAS: + its cell
ZSET = sorted(ZSET + ['home_notes'])     # V210NOTES: + its cell
ZSET = sorted(ZSET + ['home_search'])    # V210SEARCHICON: + its cell
check('inflate: the packed images kept as zlib are the ones of mkpacked.py\'s ZLIB (%s)' % sorted(p[0] for p in packed),
      sorted(p[0] for p in packed) == ZSET and all(len(p[1]) == p[3] for p in packed))
for name, raw, z, rlen in packed: streams.append((raw, z))
with tempfile.TemporaryDirectory() as td:
    bin_ = os.path.join(td, 'streams.bin')
    with open(bin_, 'wb') as f:
        f.write(len(streams).to_bytes(4, 'little'))
        for raw, z in streams:
            f.write(len(raw).to_bytes(4, 'little') + len(z).to_bytes(4, 'little') + z + raw)
    open(os.path.join(td, 'h.c'), 'w').write(r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int zinflate(uint8_t *out, int outmax, uint8_t const *in, int inlen);
int zinflate_packed(uint8_t *out, int outmax, uint8_t const *in, int inlen);
static uint32_t rd(FILE *f) { uint8_t b[4]; if(fread(b, 1, 4, f) != 4) return 0; return b[0] | b[1] << 8 | b[2] << 16 | (uint32_t)b[3] << 24; }
int main(int argc, char **argv)
{
    FILE *f = fopen(argv[1], "rb"); int n = rd(f), good = 0, packed = 0, broken = 0, over = 0, wrongb = 0;
    srand(7);
    for(int i = 0; i < n; i++) {
        int rl = rd(f), zl = rd(f);
        uint8_t *z = malloc(zl + 1), *raw = malloc(rl + 1), *a = malloc(rl + 64);
        if(fread(z, 1, zl, f) != (size_t)zl || fread(raw, 1, rl, f) != (size_t)rl) return 1;
        if(zinflate(a, rl, z, zl) == rl && !memcmp(a, raw, rl)) good++;
        if(zinflate_packed(a, rl, z, zl) == rl && !memcmp(a, raw, rl)) packed++;
        for(int t = 0; t < 8 && zl > 6; t++) {
            uint8_t *y = malloc(zl); memcpy(y, z, zl);
            int yl = zl, om = rl;
            if(t < 4) y[2 + rand() % (zl - 6)] ^= 1 << (rand() % 8);
            else if(t < 7) yl = 6 + rand() % (zl - 5);
            else om = rl ? rl - 1 : 0;
            memset(a, 0xA5, rl + 64);
            int q = zinflate(a, om, y, yl);
            for(int j = om; j < om + 64; j++) if(a[j] != 0xA5) { over++; break; }
            if(q > om) over++;
            if(q == rl && t < 4 && memcmp(a, raw, rl)) wrongb++;      /* a flipped bit the Adler-32 missed */
            broken++;
            free(y);
        }
        free(z); free(raw); free(a);
    }
    printf("streams %d good %d packed %d broken %d over %d wrongb %d\n", n, good, packed, broken, over, wrongb);
    return 0;
}''')
    exe = os.path.join(td, 'h')
    r = subprocess.run(['cc', '-O1', '-fsanitize=address', '-I', SRC, '-o', exe, os.path.join(td, 'h.c'), os.path.join(SRC, 'inflate.c')],
                       capture_output=True, text=True)
    out = subprocess.run([exe, bin_], capture_output=True, text=True, timeout=300) if r.returncode == 0 else None
    o = out.stdout + out.stderr if out else r.stderr[-400:]
m = re.search(r'streams (\d+) good (\d+) packed (\d+) broken (\d+) over (\d+) wrongb (\d+)', o)
g = [int(x) for x in m.groups()] if m else []
check('inflate: zinflate gives zlib\'s bytes for %s streams (stored, fixed, dynamic, RLE, Huffman-only; the packed images)'
      % (g[0] if g else '?'), g and g[1] == g[0] == len(streams), o)
check('inflate: zinflate_packed (no Adler-32) gives the same bytes', g and g[2] == g[0], o)
check('inflate: %s broken streams (a bit flipped, cut short, a buffer one byte short): nothing written past the buffer, '
      'ASan clean' % (g[3] if g else '?'), g and g[3] > 1000 and g[4] == 0 and 'ERROR: AddressSanitizer' not in o, o)
check('inflate: a flipped bit is never taken for the image (the Adler-32 or the code catches it)', g and g[5] == 0, o)

#--- 2. source ---------------------------------------------------------------------------------------------
inf = read('cgos', 'src', 'inflate.c')
check('source: inflate.c looks up codes of up to FASTB (10) bits in one step, longer ones bit by bit as before',
      '#define FASTB 10' in inf and 'lit[buf & ((1u << FASTB) - 1)]' in inf and 'h->fast[s->bitbuf & ((1u << FASTB) - 1)]' in inf and 'for(int l = 1; l < 16; l++)' in inf)
check('source: packed_assets.c inflates with zinflate_packed, the Periodic Table\'s photos with zinflate (Adler-32 checked)',
      'zinflate_packed(d + at' in pa and 'zinflate(photo' in read('cgos', 'src', 'dbtable.c')
      and 'if(!check) return n;' in inf)
check('source: mkpacked.py makes those zlib (and calls zinflate_packed)',
      "ZLIB = {'home_sel', 'stat_tabs', 'eq_tabs', 'ps_icons', 'dist_icons', 'mem_icons', 'ps_tabs', 'sheet_tabs', 'eq_icons',\n        'recur_tabs', 'dist_tail', 'dist_poptail'}"
      in read('cgos', 'tools', 'mkpacked.py') and 'zinflate_packed' in read('cgos', 'tools', 'mkpacked.py'))
with tempfile.TemporaryDirectory() as td:      # runsuites.py (run.sh's) itself: the limit it has, and a suite that hangs
    open(td + '/hangtest.py', 'w').write('import time\nprint("on", flush=True)\ntime.sleep(60)\n')
    env = {k: v for k, v in os.environ.items() if k not in ('SUITE_TIMEOUT', 'CG_TESTED_DIR')}
    lim = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import runsuites; print(runsuites.LIMIT)', HERE], env=env, capture_output=True, text=True).stdout
    subprocess.run([sys.executable, HERE + '/runsuites.py', 'hangtest'], cwd=td, env=dict(env, SUITE_TIMEOUT='6', SCORE_OUT=td), timeout=50)
    hung = read(td + '/hangtest.txt')
check('run.sh gives each suite 5400 s (SUITE_TIMEOUT), then ends it', 'python3 runsuites.py $PICK' in read('cgos', 'tests', 'run.sh')
      and lim.strip() == '5400.0' and hung == 'on\nexit 124\n', (lim, hung))
tl = read('cgos', 'tests', 'v101tlbtest.py')
check('source: v101tlbtest starts its independent emulator runs at once (stage 1: 13 runs; then 4; then 1)',
      "EX = concurrent.futures.ThreadPoolExecutor(16)" in tl and "fut['cm-exit-a'] = EX.submit" in tl
      and "EXIT_OS = EX.submit(emu_os" in tl and "fut['giac'] = EX.submit" in tl and 'dfut[name] = EX.submit' in tl)

#--- 3. together (sim, + on) -------------------------------------------------------------------------------
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
         M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def word(w): return ' '.join(L[c] for c in w.upper())
def run(keys, env=None):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE', 'SIM_SMOOTHTEXT'): e.pop(k, None)
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    return p.stderr.decode('latin1')
def last(log):
    """the text and maths drawn after the last key"""
    i = log.rfind('\nKEY ')
    t = [re.sub(r'^(TEXT|MATH) -?\d+ -?\d+ ?', '', l) for l in log[i:].split('\n') if l.startswith(('TEXT', 'MATH'))]
    return [x for x in t if x]
def has(lines, s): return any(s in l for l in lines)
# (V110FIXES: HOME's status bar has no text of CG100+'s any more: an empty list is HOME)
S = 'CATALOG ' + word('nor')
t = last(run(S + ' HOME'))
check('HOME in HOME\'s search list goes HOME (it did nothing on v110search; v110daily\'s forced HOME redrew the list 40 times)',
      t == [], t)
log = run(S + ' HOME')
check('... the list is drawn once after HOME, not again', log[log.rfind('KEY HOME'):].count('Search: NOR') == 0, log[-300:])
t = last(run('EXE SHIFT CATALOG ' + word('nor') + ' HOME'))
check('HOME in Calculate\'s SHIFT CATALOG list goes HOME too', t == [], t)
BIN = 'CATALOG ' + word('binomial') + ' DOWN EXE'
t = last(run(BIN))
check('HOME\'s search opens Binomial Distribution\'s setup with its facts (v110search)', has(t, 'Binomial') and has(t, 'x out of n'), t)
BD = BIN + ' AC DOWN DOWN 3 EXE 1 0 EXE 0 DOT 5 EXE NEXTTAB RIGHT'
t = last(run(BD))
check('... its result: P(X<=3) = 0.171875 (n=10, p=0.5)', has(t, '0.171875'), t)
t = last(run(BD + ' SHIFT 0'))
check('... SHIFT 0 there is v110daily\'s Clipboard (an app opened by the search)', t[:2] == ['Clipboard', 'Copy'], t)
t = last(run(BD + ' SHIFT 0 OK HOME 1 SHIFT DOT EXE'))
check('... Copy, HOME, Calculate, SHIFT . (PASTE) EXE: 0.171875', has(t, '0.171875'), t)
t = last(run(BD + ' HOME'))
check('... HOME from it goes HOME (not back to the list)', t == [], t)
t = last(run(BD + ' HOME HOME'))
check('... HOME again: Recent lists Distribution, opened by the search', t == ['Recent', 'Distribution'], t)
t = last(run(BD + ' HOME HOME EXE'))
check('... and EXE there opens it where it was left (the result)', has(t, '0.171875'), t)
t = last(run('CATALOG ' + word('normal') + ' EXE'))
check('NORMAL: the facts over Distribution\'s Normal setup', has(t, 'Normal  Distribution') and has(t, 'standard deviation'), t)
t = last(run('CATALOG ' + word('normal') + ' EXE AC'))
check('... a key closes them, the setup is ready', has(t, 'Normal') and not has(t, 'standard deviation'), t)
for w, row in (('undo', 'Undo, Redo'), ('recent', 'Recent Apps'), ('clipboard', 'Copy an Answer')):
    t = last(run('CATALOG ' + word(w)))
    check('HOME\'s search %s finds v110daily\'s %s first' % (w.upper(), row), len(t) > 1 and t[1].startswith(row), t)

#--- 4. v110files with the rest (sim, + on) -----------------------------------------------------------------
def run2(keys, env=None, app='os'):
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_RAD='1')
    for k in ('SIM_VANILLA', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE', 'SIM_GRAPHCOL', 'SIM_LARGE'): e.pop(k, None)
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    return p.stdout, p.stderr.decode('latin1')
def ys(log, s):
    i = log.rfind('\nKEY ')
    return [int(l.split(' ', 3)[2]) for l in log[i:].split('\n') if l.startswith('TEXT ') and l.split(' ', 3)[3:] == [s]]
t = last(run('CATALOG ' + word('csv')))
check('HOME\'s search CSV: v110files\' Save as CSV and Open a CSV first', t[1:3] == ['Save as CSV  My files', 'Open a CSV  My files'], t)
t = last(run('CATALOG ' + word('csv') + ' EXE'))
check('... EXE: its card says where, whole (TOOLS > CSV > Save As > My files)', has(t, 'TOOLS > CSV > Save As > My files'), t)
t = last(run('CATALOG ' + word('colour') + ' EXE DOWN'))       # (V200ANIM: one row lower, after Start-up)
check('HOME\'s search COLOUR, EXE: Display Settings with Graph Lines and the two accessibility rows together',
      'Display Settings' in t and [x for x in t if x not in ('Casio', 'Mixed', 'Smooth')][-5:] == ['Large Text', 'Fonts', 'Bold Maths', 'Colour-blind Safe', 'Graph Lines'], t)      # (V200SMOOTH: Question on HOME one below)
for name, keys in (('Clipboard (Copy)', (BD + ' SHIFT 0', 'Copy')), ('Recent (Distribution)', (BD + ' HOME HOME', 'Distribution'))):
    _, a = run2(keys[0]); _, b = run2(keys[0], {'SIM_LARGE': '1'})
    ya, yb = ys(a, keys[1]), ys(b, keys[1])
    check('Large Text: v110daily\'s %s rows 3 px higher in the larger letters' % name, ya and yb and yb[0] == ya[0] - 3, (ya, yb))
hdr = read('cgos', 'src', 'cb_cols.h')
cb0 = [int(x, 16) for x in re.findall(r'C8\(0x([0-9A-Fa-f]{6})\)', [l for l in hdr.splitlines() if 'C8(' in l][0])]
def to565(v): return (((v >> 16) & 255) >> 3) << 11 | (((v >> 8) & 255) >> 2) << 5 | ((v & 255) >> 3)
def pixels(ppm):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', ppm)
    w, h = int(m.group(1)), int(m.group(2))
    d = ppm[m.end():m.end() + 3 * w * h]
    return [((d[i] >> 3) << 11) | ((d[i + 1] >> 2) << 5) | (d[i + 2] >> 3) for i in range(0, len(d), 3)]
RED, SAFE = 0xf800, to565(cb0[0])
GX, GY, GEQ = 'XTT', 'ALPHA MINUS', 'SHIFT LPAR'
CIRC = GX + ' SQUARE PLUS ' + GY + ' SQUARE ' + GEQ + ' 9 EXE'
GA, GC, GD = 'ALPHA XTT', 'ALPHA SQRT', 'ALPHA POW'
for name, keys in (('an implicit circle and y=x', CIRC + ' ' + GY + ' ' + GEQ + ' ' + GX + ' EXE NEXTTAB OK'),
                   ('Modify\'s sliders', GA + ' LPAR XTT PLUS ' + GC + ' RPAR SQUARE PLUS ' + GD + ' EXE XTT EXE NEXTTAB OK TOOLS 4'),
                   ('Trace on y2', 'XTT EXE XTT SQUARE EXE NEXTTAB OK TOOLS 3 DOWN RIGHT RIGHT')):
    f0, l0 = run2(keys, app='gt'); f1, l1 = run2(keys, {'SIM_GRAPHCOL': '1'}, app='gt')
    p0, p1 = pixels(f0), pixels(f1)
    if name.startswith('Trace'):
        check('... Trace on y2 is Trace (its X= readout), the same with Colour-blind Safe',
              any(l.startswith('TEXT') and ' X=' in l for l in l0.split('\n')[-40:]) and last(l0) == last(l1), last(l1))
    n0, n1, s1 = sum(c == RED for c in p0), sum(c == RED for c in p1), sum(c == SAFE for c in p1)
    check('Colour-blind Safe with %s: y2 in the safe set\'s first colour, not Casio\'s red' % name, n0 > 20 and n1 == 0 and s1 == n0, (n0, n1, s1))
a, _ = run2('5 ' + CIRC)
b, _ = run2('5 ' + CIRC + ' ' + GY + ' ' + GEQ + ' ' + GX + ' SQUARE EXE SHIFT BACK')
check('v110daily\'s undo in Graph&Table: SHIFT BACK takes back an implicit row (y=x^2 under a circle)', a == b)
c, _ = run2('5 ' + CIRC + ' SHIFT BACK SHIFT OK NEXTTAB OK')
d, _ = run2('5 ' + CIRC + ' NEXTTAB OK')
check('... the circle undone and redone draws the same graph', c == d)

print('v110mergetest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
